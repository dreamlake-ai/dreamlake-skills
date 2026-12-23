<!-- generated from https://viz.dreamlake.ai/dataset-viz/reference.md at 0.39.0 d8c17606; do not edit -->

<span id="reference" />

# Dataset API

Use `@dreamlake/viz/dataset-viz` to embed a configured dataset in an app.
The host provides storage access; the dataset browser reads and displays its
episodes.

## Open and render

This component opens the public PushT dataset and releases it on unmount.
`fill` gives the browser its own scroll region inside the supplied height.

```tsx

const config = validateDreamrc({
  version: 1,
  storage: { driver: 'hf', repo: 'lerobot/pusht' },
  dataset: { format: 'lerobot', episodes: { limit: 3 } },
  views: [
    { view: 'videoStack', cameras: ['observation.image'] },
    { view: 'lineChart', series: ['action'], unit: 'px' },
    { view: 'timeline' },
  ],
})

export function DatasetPage() {
  const [dataset, setDataset] = useState<DatasetHandle | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let closed = false
    let opened: DatasetHandle | undefined
    openDataset(config).then(value => {
      opened = value
      if (closed) value.release()
      else setDataset(value)
    }).catch(error => {
      if (!closed) setError(String(error))
    })
    return () => { closed = true; opened?.release() }
  }, [])

  if (error) return <p>{error}</p>
  if (!dataset) return <p>Opening dataset…</p>
  return <div style={{ height: 600 }}>
    <EpisodeBrowser ds={dataset} views={config.views} fill />
  </div>
}
```

For an authored YAML file, parse it in the host before calling `validateDreamrc`.
For private data, register an authorized storage driver and pass its identifiers,
or supply a `storage` instance to `openDataset`. An explicit config `storage`
precedes the host's injected storage or `rootStorage`.

## Choose the rendering level

| API | Use |
| --- | --- |
| `openDataset` + `EpisodeBrowser` | Browse episodes with paging and task-text search |
| `dataset.episodes(infos)` + `EpisodeList` | Choose which episode handles to render |
| `DatasetViz` | Render one episode with a `views` list |
| `resolveDataset` | Materialize a fixed list; default cap 2,000 episodes |

`openDataset` returns `infos`, `warnings`, `episodes(infos)`, and `release()`.
Inspect warnings for truncated or empty enumeration, and for `.dreamrc` keys
that validate but are ignored (`dreamrcWarnings(config)` returns those alone). Use `maxEpisodes` to cap a
session. `release()` stops dataset prefetch and disposes supported reader
resources; call it when changing datasets as well as on unmount.

<span id="kinds--the-catalogs-and-the-views" />
<span id="payload-contracts-in-full" />

<span id="inventory-kinds--what-the-catalog-states" />
<span id="payload-kinds--what-a-view-asks-for" />
<span id="which-payloads-a-field-can-serve--and-when-you-write-as" />
<span id="coordinates-and-ownership" />
<span id="windowed-and-progressive-reads" />

## Read a field

An episode exposes `fields()`, `read(ref, query?)`, and `timeline()`. The field
catalog supplies addresses and metadata. Narrow the result of a read by its
payload `kind`:

```ts

async function readAction(episode: Episode) {
  const payload = await episode.read('action', { as: 'series', maxPoints: 2000 })
  if (payload.kind !== 'series') throw new Error('Expected numeric action data')
  return { time: payload.timestamps, columns: payload.columns }
}
```

`ReadQuery` also accepts `timeRange`, `signal`, and image dimensions for
keypoints. Windowing and sampling depend on the reader; these options do not
guarantee a bounded network transfer for every format.

| Payload | Main values |
| --- | --- |
| `video`, `image`, `file` | A URL; video may include an episode window within a shared file |
| `series` | Timestamps and named numeric columns |
| `frames`, `depth`, `pointcloud` | Frame count, optional fps, and a function to load a frame |
| `segments` | Start, end, and label for each interval |
| `keypoints` | Pixel dimensions, fps, sparse detections, and optional skeleton |
| `transform3d`, `pose3d`, `vertices3d` | Rigid poses, point sets, or mesh vertices |
| `mesh3d` | Geometry URL, format, and optional base transform |

Use `Extract<Payload, { kind: 'series' }>` to obtain a specific public payload
type. The full union is defined in `dataset-viz/types.ts`. Frame URLs belong to
the payload; consumers should not revoke them. Progressive series may provide
`residency` notifications, and transform tracks may provide additional windows
through `source`; custom views must handle those when present.

<span id="storage-drivers" />

## Storage access

A `Storage` implements `resolveUrl(path)` and `list(path, options?)`. Listings
return entries with `name`, `path`, and `type`, plus an optional pagination token.
The built-in `hf` and `http` drivers serve public data. A host's driver can
resolve authorized or signed URLs using the application's access policy.

### The http `index.json` manifest

A static HTTP root needs a manifest for every directory a reader lists:

```json
{
  "entries": [
    { "name": "run_001", "path": "episodes/run_001", "type": "dir" }
  ]
}
```

This could be `episodes/index.json`; the episode directory needs its own file
listing. MCAP `episodes: auto` also lists the root. Selecting one MCAP with
`dataset.path` avoids that enumeration.

## Formats

### `lerobot`

Reads v2.0, v2.1, and v3.0 through `meta/info.json`. Feature declarations provide
camera addresses, numeric shapes, and dimension labels. Depth-video encodings
are not handled by this reader; use supported raw-depth data for `depthStack`.

### `folder`

Lists each episode root and its `annotations/` directory. Numbered images form
frame sequences. The default still-frame rate is 30; set `dataset.fps` when the
recording differs.

### `umi`

Reads a Zarr ReplayBuffer zip or the supported v3 feature-manifest layout.
Use `dataset.path` when several stores exist. ReplayBuffer fps defaults to 60;
a v3 manifest's own fps takes precedence. Unsupported codecs and numeric shapes
are omitted with warnings.

### `mcap`

Reads MCAP v1 with uncompressed, lz4, or zstd chunks. An unchunked file (bare
records with no chunk or message indexes) is read when its summary is valid
and states its channels and message statistics. Its index is built
progressively: opening reads a contiguous prefix of at least 8 MiB, until every
channel with a nonzero statistics count has appeared or 32 MiB has been read.
Further 4 MiB windows are read contiguously only on demand (playback, a seek,
a frame lookup, or buffering of an episode that has been played or sought),
and their bytes go into the shared chunk buffer. The reader checks on every
record that each channel's log times do not decrease in file order. While that
holds, a lookup before a channel's last record read is exact, and a lookup past
it waits for the index to reach it. The rest of the file is indexed by walking
record headers when a channel's log times go backwards, when a reader asks for
a channel that has not appeared yet but has a nonzero count (or the statistics
give no per-channel counts), or when a reader needs a whole channel at once.
Those header reads target header ranges and skip payloads where possible, but
a probe can overlap payload bytes. Supported
messages include Foxglove protobuf/JSON, ROS 1 `ros1` with `ros1msg`, ROS 2
`cdr` with `ros2msg`, and schema-less MessagePack. `ros2idl`, flatbuffers,
grids, calibration messages, and video codecs other than H.264 and H.265 are
unsupported. A channel that cannot be decoded is still listed in the `fields`
inventory, as a `file` entry whose `unsupported` metadata states why; it cannot
be read or bound.

- **Video.** Bind a `foxglove.CompressedVideo` topic carrying H.264 or H.265
  Annex B packets to `frameStack.cameras`. Playback requires browser WebCodecs
  support for the stream; H.265 needs a platform (hardware) decoder. Seeking
  starts at a preceding keyframe.
- **MessagePack.** A schema-less MessagePack map is read as its numeric and
  boolean fields (dot paths, at most 4 levels and 64 fields, from its first
  message); arrays, byte strings and text are not read. Vuer Unity Quest
  recordings are recognized by what their messages declare: head and
  controller poses (`transform3d`), 25-joint hands (`pose3d`) and depth maps
  in metres (`depth`). Poses are read from `/head`, `/controllers` and
  `/hands`, or multiplexed on `/vr/input`; depth is read from `/depth`.
  Their fields state `meta.questStream`.
- **Quest depth as points.** An eye such as `/depth::left` also offers
  `pointcloud` when its first depth message declares `quantity: axial_depth`,
  metres, float32 with zstd, top-first or bottom-first rows, and the Unity
  world to GL clip column-major convention with a usable per-eye
  `world_to_clip` matrix. Legacy depth without that calibration stays
  available as `depth`. Each frame uses its own projection and pixel centres.
  The reader converts Unity world coordinates to the right-handed, Y-up Vuer
  frame by reversing Z. It samples up to 160 × 160 pixels per eye and keeps
  finite depths from 0.1 to 3 metres. The colours indicate depth, independent
  of RGB video and of the depth tile's colour scale. This is the visible
  environment, including background objects. No segmentation or point file
  is required. See [Quest depth and hands](viz-dataset-viz-views.md#quest-depth-and-hands).
- **Pose sets.** `foxglove.PosesInFrame` reads as `pose3d`: each message's
  positions in its own pose order, in the frame it states (`meta.frameId`),
  with no transform applied.
- **Synchronized playback.** The playhead stays at the last ready time while
  the reader fetches chunks or a mounted camera, point cloud, or numeric track
  prepares its sample. Playback resumes when these views can advance together.
  Cameras and point clouds use indexed message timestamps, so different sample
  rates can legitimately repeat a frame. A failed required read stops playback
  and reports the error.
- **Cameras before their first frame.** A camera shows the last frame at or
  before the cursor, never a later one. Cameras in one recording can start at
  different instants, so at a given time a camera may have no frame yet: its
  tile then says when the stream starts ("First frame at +0.125 s", with a
  jump to it) once that is known from data already read, or only that no
  frame exists before a stated time. Moving the cursor backward clears a
  frame that would now be in the future. A read that fails shows as failed.
  While a drag is held on a camera tile or on the timeline, each camera
  resolves the position the pointer is on; positions the pointer has left
  are not loaded in full. Until the exact frame is ready the tile shows a
  preview, marked `~` in its counter: the closest real sample on the
  trailing side of the cursor (at or before it going forward, at or after it
  going backward) — a frame that landed during the drag, or for an H.264
  camera a keyframe decoded on its own, read toward the cursor within a
  bounded window. With nothing on that side yet the picture already on
  screen stays. The exact frame is on the trailing side too, so its arrival
  is a step in the direction of travel. Previews exist only
  while the press is held; a click, a keyboard or programmatic seek and the
  release itself never start one. On release only a frame at or before the
  cursor may stay until the exact frame lands, and the release position is
  always resolved. The playhead is a thin black line on every camera and red
  only on the tile being pressed; a timeline drag leaves all of them black.
  A channel is reported as having no frames only when the recording states
  it: the file holds no messages, or its statistics list that channel with
  a count of zero. A channel missing from the per-channel counts, or a
  camera in a chunked file without message indexes, is unknown rather than
  empty: it cannot be synchronized and reports that instead.
- **Loading before interaction.** An episode that has only been rendered
  loads a bounded amount: the data under the cursor, a short warm-up from
  the playhead, and a few chunks spread across the episode, so charts show
  real samples along their whole axis with gaps between them. The budget is
  4 MiB per episode and 16 MiB per page; episodes mounted after the page
  budget is spent load only what the cursor needs. Playing, seeking, or
  reading a chart (keeping the pointer on it and moving along it) lifts the
  limit for that episode; hovering alone does not. Loading then follows the
  playhead up to 60 seconds ahead, for buffered bytes and decoded frames
  alike, rather than continuing through the episode while paused. Timeline
  text tracks are the exception: they are read whole when mounted.
  A `lineChart` that is on screen completes its series without a click
  (its [`autoFill`](viz-dataset-viz-views.md#linechart) option). These reads never
  delay first paint. They start only after the page's MCAP reads have been
  idle for 750 ms and run one at a time in a tier that waits behind every
  other transfer. Any new read, such as a card scrolled into view or a seek,
  cancels a background read in progress; it is retried once the page is idle
  again. They stop when the chart leaves the screen.
  They are limited to 256 MiB per episode by default. Off-screen episodes stay
  at the budget above.
- **Numeric protobuf arrays.** Select the repeated field with
  `<topic>::<field>` and its zero-based dimension by name. For example,
  `field: ["/joints::positions", "positions.0"]` draws the first position
  in a `lineChart` series. Check the recording's joint identifiers before
  assigning a joint name. The first populated sample establishes the columns,
  up to 256 elements per array and 1,024 numeric columns per selected group.
  Missing elements produce gaps. Later growth does not add columns.
- **Remote reads.** The storage endpoint must honor HTTP Range with a
  partial (206) response. The file size is read from a suffix range
  (`bytes=-N`) whose `Content-Range` the endpoint must expose to the page;
  a one-byte range and then `HEAD` are tried only when suffix ranges are
  not supported. Source Files can open recordings over 50 MiB.
  An individual index or chunk read is limited to 64 MiB and a decoded
  chunk to 128 MiB. The MCAP reader cancels a whole-object (200) response.
  File size alone does not determine startup cost; index size, chunk layout
  and the distance to a keyframe affect how much data a view needs.
  All episodes in a page share two MCAP transfer slots, with at most one
  background transfer. An unchunked file's prefix and window reads use those
  slots; its small header reads run in parallel outside them.

<span id="the-default-mcap-view" />

`defaultMcapViews(fields, options?)` generates an initial layout from what the channels
declare (schemas, Quest streams) and decode to; `mcapDreamrcYaml(views, { labels? })`
serializes it. Channels stated empty or listed as unsupported get no view. Inspect or edit that layout to choose the
topics relevant to your recording.

<span id="mcappreview-options" />

#### `mcapPreview` options

A `.dreamrc` with `mcapPreview: true` renders each MCAP file with this
generated layout (`views:` stays required and is ignored there). Replace
`true` with a mapping to tune it; omitted keys keep their defaults, so `true`
and `{}` generate the same layout. `dataset.labels` still renames the
generated panes' fields.

```yaml
version: 1
dataset:
  format: mcap
  episodes: auto
  labels:
    "/head": head
mcapPreview:
  maxCharts: 4
  columns: 3
  depth: { colormap: gray, max: 3 }
  rulers: first
  tracks: ["/task"]
views: [{ view: fields }]
```

| Key             | Default                            | Meaning                                                                                                    |
| --------------- | ---------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| `maxCharts`     | `6`                                | Most chart panes, busiest (messages × dims) first; `0` draws none.                                         |
| `maxChartDims`  | `48`                               | Topics wider than this never chart.                                                                        |
| `maxMergedDims` | `12`                               | A path-prefix group (`/plan` + `/plan/oracle`) shares one chart up to this combined width; `0` never merges. |
| `maxClouds`     | `4`                                | Most point-cloud panes, busiest first.                                                                     |
| `columns`       | `2`                                | Columns of the grids the media row, clouds and charts fold into.                                           |
| `depth`         | `{ colormap: turbo, min: 0.1, max: 5 }` | Display scale of declared depth maps in metres (`turbo` or `gray`); data is untouched.                |
| `rulers`        | `each`                             | Rulers under 3D panes: `each` (only the first keeps the transport), `first`, or `none` (one transport closes the page). |
| `fields`        | `true`                             | End the page with the `fields` inventory.                                                                  |
| `tracks`        | `text`                             | Span rows on the rulers: every text field, `none`, or listed topics/refs (text fields only; missing ones are skipped). |

`validateDreamrc` rejects unknown keys and bad values by path, for example
`.dreamrc: mcapPreview.depth.colormap must be turbo or gray (got "jet")`.
`MCAP_PREVIEW_DEFAULTS` and `resolveMcapPreviewOptions` are exported for hosts.

<span id="mcappreview-with-browser" />

#### `mcapPreview` with `browser`

Use `mcapPreview` to generate panels from the channels of each visible MCAP.
Optional browser settings control paging and presentation.

```yaml
version: 1
name: Quest 3 local recordings
dataset:
  format: mcap
  episodes: auto
  labels: { "/head": head }
mcapPreview: { rulers: first, depth: { colormap: turbo, min: 0.1, max: 5 } }
browser:
  layout: row
  pageSize: 24
views: [{ view: fields }]   # required placeholder; the generated layout replaces it
```

With a mode-free browser block, `DatasetBrowser` applies the generated
layout and labels to each recording as it mounts. Hosts can arrange these
views with `arrangeGeneratedViews`. Without a browser block, the Source
host can supply its own automatic MCAP listing. Legacy explicit modes use
the authored `views` in `DatasetBrowser`. All these paths show content directly.

<span id="data-the-library-does-not-know" />
<span id="view-components" />

<span id="registry-errors" />

## Add a reader or view

`registerStorage(name, factory)` adds a backend. `registerFormat(name, factory)`
adds a reader implementing `Dataset`. `registerComponent(spec)` adds a view
with its accepted payloads in `reads` and optional config-facing `slotNames`.
Register these before validating a config that uses their names.

A custom component receives the fields, bound `read` function, timeline, cursor,
and config. Reuse the cursor to synchronize with existing views. The `mujoco`
and `urdf` registrations in this package are contracts with placeholders;
the DreamLake app supplies their playback implementations.

## Collection API

`DatasetBrowser({ ds, config, ...episodeBrowserProps })` renders episodes
directly through `EpisodeBrowser`. Pass the result of `validateDreamrc`.
Sources use `searchable={false}` because the file pane already provides search.

The following React component is available to standalone hosts. No `.dreamrc`
setting activates it.

`CollectionBrowser({ ds, views, labels?, pageSize = 50,
groupBy = 'directory', selectedPath?, onSelect?, onClose? })` renders a selectable catalog.
Without `onSelect`, `selectedPath` is a controlled value: pass `selectedPath={null}`
to show the grid, and clear the path in `onClose()` when the preview close button is pressed.
With `onSelect(info, via)`, the host owns the selection, for example in its URL:
`selectedPath={undefined}` means the default (the first episode), a pick shows at once
and yields to the host's next `selectedPath`, and a close stays closed until the host
names an entry again. `via` is `'pointer'` or `'keyboard'`, so a host can push a history
entry for clicks and replace it while arrow keys step through episodes.
While a preview is open, ArrowUp/ArrowDown (one grid row), ArrowLeft/ArrowRight,
Home and End move the selection through the shown entries. Focus stays in the index,
and the index keeps its element, scroll position, filters and loaded pages.
`selection: 'navigate'` shows no preview pane and only
reports picks to `onSelect`; without `onSelect` it previews in place.
Uncontrolled scene grids start with no selection. Uncontrolled grids using
`itemKind="episode"` select the first entry by default. Selecting a thumbnail shrinks
the grid into a narrower, multi-column grid alongside one preview; closing it unmounts the
preview and restores the full grid, filters and grid scroll position. No episode
is materialized before selection. The collection owns metadata search, task filtering, scroll-triggered incremental
list display (400px bottom margin, one page per intersection; Load more fallback) and one selected DatasetViz. Its search is local and metadata-only;
`EpisodeBrowser` search providers and semantic-search chips are list-mode APIs.
Always call `ds.release()` when the owning dataset is replaced/unmounted.

## USD resources

The portable renderer and indexed collection API require version 0.31.0 or later.
The exact tested package archive can be installed independently. Its GitHub
repository is private: use an authenticated GitHub CLI account with repository
access, then install the downloaded archive. The release URL is not an anonymous
package endpoint. npm publication of this version has not been verified.

```bash
gh release download v0.31.3 --repo dreamlake-ai/viz-workspace \
  --pattern dreamlake-viz-0.31.3.tgz --dir .vendor
pnpm add ./.vendor/dreamlake-viz-0.31.3.tgz react react-dom
```

The public [USD example](viz-dataset-viz-views.md#usd) renders without GitHub
authentication; package archive download authorization is separate from runtime
USD resource authorization.

`UsdViewer` is the same lazily loaded renderer used by Libraries and `view: usd`:

```tsx

<UsdViewer entry="pick.usda" sceneKey="pick"
  files={[{ path: 'pick.usda', url: 'https://example.com/pick.usda' },
          { path: 'robot.usda', url: 'https://example.com/robot.usda' }]} />
```

`entry` is a relative virtual path. `files` maps allowed relative paths to direct
HTTP(S) URLs. `sceneKey` identifies the mounted scene. Optional
`resolveResource(path): Promise<string>` authorizes additional relative resources
on demand, never an arbitrary authored external URL. `fallback` customizes the
error fallback. `framing`, `focusPaths`, `cameraDirection`, `maxTextureSize` and `exposure` match the view options.
Keep file arrays and callback identities stable to avoid restarting loads.

A dataset host injects authorization without replacing the USD component:

```tsx

// Define once or memoize in the host. Resolve only against the authorized root.
const resolveAsset = async ({ field, payload, signal }) => {
  signal.throwIfAborted()
  const entry = String(field.meta.path)
  return {
    entry,
    files: [{ path: entry, url: payload.url }],
    resolveResource: async (path) => {
      signal.throwIfAborted()
      return authorizedStorage.resolveUrl(path)
    },
  }
}
<UsdResourceProvider resolveAsset={resolveAsset}>
  <DatasetBrowser ds={dataset} config={config} fill />
</UsdResourceProvider>
```

The typed `UsdAssetResolver` receives `{ field, payload, signal }` and returns
`Promise`. Its signal is aborted on selection changes and unmount.
Project hosts may translate opaque node IDs into virtual paths; Source hosts
resolve paths relative to the selected storage root. No credentials enter the
package, config, worker messages or authored USD. Without a provider,
`publicUsdAsset` resolves siblings under the public entry URL's directory.
Dependencies outside that directory need an explicit manifest or scoped provider.

Importing the package is SSR-safe; WebGL and Worker start only after mounting.
The package ships worker/WASM assets with source and built distributions. Serve
those emitted assets with your application (WASM MIME `application/wasm`), allow
same-origin workers in CSP and use a bundler that supports static
`new URL('./asset', import.meta.url)` assets. No CDN, remote runtime, patch-package
step or DreamLake application code is required. The docs live example uses this
same public entry point and public HTTP storage.

For Vite development, exclude the library from dependency prebundling so asset
URLs stay relative to their package module (production Vite rewrites them):

```ts
export default defineConfig({
  optimizeDeps: {
    exclude: ['@dreamlake/viz', '@dreamlake/viz/dataset-viz'],
    include: ['@react-three/fiber', '@react-three/drei'],
  },
})
```

Include the package CSS emitted by your build; the source entry imports its CSS.
When consuming prebuilt ESM directly, import `@dreamlake/viz/dataset-viz.css`
via your bundler's asset mapping or serve the built CSS alongside it.

`DatasetHandle.resolveAssetUrl?(path)` resolves a root-relative thumbnail or
other catalog asset lazily through the dataset's storage. CollectionBrowser
uses it only after a thumbnail approaches the viewport. Manually constructed
handles may omit it; their entries then render without thumbnails. Indexed USD
catalogs populate `EpisodeInfo.meta.thumbnail`, `tasks`, `bytes` and `filename`.

### Interactive collection cards

Standalone hosts can pass `preview="interactive"` to `CollectionBrowser`.
The component materializes one activated inline episode, spanning
the collection width, and keeps every other card as a lazy poster. A shared
`TimelineClock` carries the first held poster drag into the newly mounted
`DatasetViz`; a released/canceled drag cannot seek after an asynchronous timeline
load. Native media gestures and playback controls continue on that same clock.

`DatasetViz.scrubbing` is an optional boolean for a host handing a held poster
gesture to the renderer. It enables the same held-frame policy as native camera
scrubs without changing clock ownership. Set it false on release/cancel.

See [interactive grid configuration](viz-dataset-viz-spec.md#interactive-episode-cards)
for the distinction between episode discovery, browser presentation, and custom
views, plus a downloadable `.dreamrc` example.

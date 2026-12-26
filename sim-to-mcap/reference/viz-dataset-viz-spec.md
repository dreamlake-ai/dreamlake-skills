<!-- generated from https://viz.dreamlake.ai/dataset-viz/spec.md at 0.39.3 4cb1331f; do not edit -->

<span id="write-the-dreamrc" />

<span id="the-file-at-a-glance" />
<span id="validate-a-config" />
<span id="validate-then-trust-the-errors" />
<span id="typescript-api" />

# Configuration reference

A `.dreamrc` requires `version: 1`, a `dataset` reader, and a `views` list.
Use the [first dataset example](https://viz.dreamlake.ai/dataset-viz/start) for a complete starting file.
This page covers the keys you change when adapting that example.

<span id="binding-fields-to-slots" />

<span id="views--compose-the-visualization" />

## Field bindings

| Form                                             | Meaning                                    |
| ------------------------------------------------ | ------------------------------------------ |
| `series: [action]`                               | Plot every column of a field               |
| `series: [{ field: [action, x] }]`               | Select a named dimension                   |
| `cameras: ['observation.images.*']`              | Select matching camera fields              |
| `{ field: hands, as: keypoints, on: cam_front }` | Interpret an overlay and select its camera |

Dots remain part of a field name. `*` matches within field or dimension names.
A glob filters fields compatible with the slot, but compatibility does not
confirm tensor shape. Name depth and cloud fields explicitly.

Use `as` when a slot accepts multiple interpretations, such as keypoints versus
captions on an image. A timeline's slot already requests segments. The view
examples list the appropriate binding for each modality.

<span id="series-entry-styling" />

## Series styling

A line-chart entry accepts `label`, `color`, `dash`, `width`, `opacity`,
`linecap`, `readout`, and `ghost`. For example:

```yaml
series:
  - { field: observation.state, label: Measured }
  - { field: action, label: Command, dash: "3 2", ghost: true }
```

For pose tracking, draw the command (target) dashed and the measurement
solid. Label both traces and omit `dash` on the measurement. See the
[position tracking example](https://viz.dreamlake.ai/dataset-viz/position-tracking).

`readout: false` removes a trace from the cursor readout.
`ghost` dims its readout row. Numeric values stay in their stored units.

<span id="sizing--every-view-three-keys" />
<span id="split--layout-nodes" />

<span id="view-options" />

## Layout

```yaml
views:
  - split: row
    height: 280
    children:
      - view: videoStack
        cameras: ["observation.images.*"]
      - view: lineChart
        series: [action]
        flex: 2
```

A `row` holds a fixed height, lets media use their aspect-derived width, and
shares the remaining space between other panels. It scrolls horizontally when
children cannot fit. `column` stacks children; `grid` uses `columns` (default 2).

A view can set `width`, `height`, or `aspectRatio`, such as `'16 / 9'`. Row
children may also set `flex` and `minWidth`. `tileAspect` gives camera tiles a
common ratio. Other options are passed to the registered view.

A `frameStack`, `depthStack` or `videoStack` sized by a `height` (authored,
or a reader's resize) lays its tiles side by side at that height. Outside a
`row`, `overflow` decides what happens when that strip would be wider than its
box — a narrow `split: grid` cell, or a `width:`:

| `overflow`      | Behaviour                                                                                   |
| --------------- | ------------------------------------------------------------------------------------------- |
| `fit` (default) | The height is a maximum: the tiles shrink until the strip spans the box, so every tile is seen in full |
| `scroll`        | The height is exact and the strip scrolls sideways, as in a `row`                          |

### Validated view options

`validateDreamrc` checks these keys and names the bad key in its error, so a
typo such as `colormap: jet` or `maxZoom` below `minZoom` fails instead of
silently rendering the default.

| Key | Where | Accepts | Default |
| --- | --- | --- | --- |
| `columns` | `split: grid` | integer ≥ 1 | `2` |
| `collapseMissing` | `split: row` | `true` / `false` — drop children with no data instead of reserving their width | `false` |
| `height` | `split: row` | positive pixels (strip height) | `280` |
| `columns` | `videoStack`, `frameStack`, `depthStack` | integer ≥ 1 | `3` |
| `tileAspect` | `videoStack`, `frameStack`, `depthStack` | positive number (width / height) or a ratio string like `"16 / 9"` | each stream's own ratio |
| `colormap` | `depthStack` | `turbo` or `gray` | `turbo` |
| `min`, `max` | `depthStack` | numbers in the depth field's units, `min` < `max` | each frame's valid range |
| `controls` | `timeline` | `true` / `false` — show the playback bar | `true` |
| `trackRowHeight` | `timeline` | positive pixels per track row | `22` |
| `frameHeight` | `timeline` | positive pixels for thumbnail frames | fit 12 frames to the width |
| `minZoom`, `maxZoom` | `timeline`, `lineChart` | number ≥ 1 (1 = whole episode), `maxZoom` ≥ `minZoom` | `1`, unbounded |

`columns` on a `row` or `column` split and `collapseMissing` on a `grid` or
`column` split are rejected: those layouts ignore them.

<span id="playback" />

## Playback: start, autoplay, speed and camera size

```yaml
playback:
  startAt: first-frame      # first-frame | earliest-frame | zero | <seconds>
  startTopics: ["/cameras/*"] # optional: which streams define the first frame
  rememberSize: session     # session | none
  autoplay: false           # play an opened episode once its start is shown
  loop: false               # wrap to the start at the end instead of stopping
  rate: 1                   # initial speed — one of `speeds`
  speeds: [0.25, 0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.5, 3, 4]
  step: frame               # frame | <seconds> — what ‹ / › and the arrow keys move
  stepReference: /cameras/cam_high_left # optional: the camera `step: frame` follows
  afterHold: resume         # resume | skip — after playback waited for data
```

Every key is optional; the defaults above are the behaviour without a
`playback:` block. Unknown keys and wrong values are rejected with the key's
path (`playback.rate must be one of playback.speeds (…)`).

**Where an episode opens.** The episode clock starts at the recording's first
message, but a camera's first image is usually later (a Quest MCAP: depth at
0.04 s, both RGB eyes at 0.78 s). Parked at 0, every camera tile would show
"First frame at +0.78 s" instead of a picture. When an episode is opened or
switched to, `startAt` decides where the playhead parks:

| `startAt`        | Playhead                                                              |
| ---------------- | --------------------------------------------------------------------- |
| `first-frame`    | First instant at which every start topic has a frame (the default)     |
| `earliest-frame` | Earliest first frame of any start topic                               |
| `zero`           | The recording's start                                                 |
| a number         | That many seconds into the episode                                    |

Start topics default to every camera bound by a `frameStack` or `depthStack`
view; `startTopics` (field names or globs) narrows them — for example only the
RGB cameras, when depth starts much later. A topic must be shown by one of
those views to be measured. When a stream only states a lower bound for its
start, its first frame is fetched and decoded to learn the exact time. The
park is an ordinary paused seek: frames, poses and the timeline land on it
together. A reader who seeks or presses Play first always wins. If a camera
view never reports (for example it is scrolled out of view), the decision is
made with the streams that did after `settleTimeoutMs`.

**Camera size.** A drag handle under each `frameStack`, `depthStack` and
`videoStack` view resizes its height (Arrow Up/Down step 16 px; double-click
or Escape returns to the authored size). The reader's height behaves exactly
like an authored `height:`, including `overflow`: with `fit` the handle stops
where the strip reaches its box's width (in the Quest layout, where the eyes sit
beside the depth maps in a two-column grid, that is the width of the cell).
Set `resizable: false` on a view to remove the handle. Views inside a `split: row` strip take the strip's height and have no
handle.

With `rememberSize: session` (the default) the size is kept in
`sessionStorage` — for the rest of the browser tab's session, across episode
switches and reloads — keyed by the layout (a hash of the `views:` tree, which
includes the bound topics) and the view's position in it. Every episode of a
dataset shares the layout, so the size follows the reader from episode to
episode; a different `.dreamrc` layout never inherits it. `none` keeps a
resize only while the episode stays open.

**Autoplay.** With `autoplay: true` an episode opened on its own — the
collection's selected episode, a host's episode page
(`mediaPresentation="detail"`) — starts playing once it is *presented* at its
start position: after `startAt` has parked the playhead and every synchronized
view can draw that instant. A list row, a grid card or a hover/inline preview
never autoplays. A reader who presses Play or Pause first wins, and each
episode autoplays at most once (switching to another episode autoplays that
one). Browser autoplay rules only restrict media with sound; every
clock-driven `<video>` here is muted, and if a browser still refuses to play,
the episode falls back to paused and the transport says "The browser blocked
playback — press Play to start".

**Loop, rate and speeds.** `loop: true` wraps playback to the start at the
end. `rate` is the speed the episode clock starts at; a speed the reader picks
afterwards stays when they switch episodes. `speeds` is the list the speed
menu offers (ascending, each from 0.0625 to 16 — the range a browser media
element accepts); `rate`, or the default 1 when `rate` is unset, must be in
it.

**Stepping.** The transport's ‹ / › buttons and the ←/→ keys pause and move
one frame. With `step: frame` (the default) that is the next / previous frame
of the reference stream — by default the most frequent stream of the
episode's `frameStack`, `depthStack`, `pointCloud` and `videoStack` views
(ties: the first bound), or the one `stepReference` names. Streams that pair
(see [frameStack](viz-dataset-viz-views.md#framestack)) step pair by pair: each
press lands where the next stereo pair is first shown, so a 60 fps stereo
recording of 180 pairs takes 180 presses, not the 90 a fixed 1/30 s step
reached. A `frameStack` paired by capture time (`pairBy`) steps capture by
capture, through the same pairing playback and seeking use. Streams without timestamps step on their own frame grid (frame i at
i / fps; for a video, the timeline's fps), so each press shows the next frame
rather than drifting by 1/fps from wherever the cursor stood. A slower stream
held to faster ones (`pairRates: all`, see frameStack) steps through what it
shows: with it as `stepReference`, each press lands where its next frame first
appears beside the faster streams. With no such
stream, and past the reference's first or last frame, a step is one frame at
the timeline's fps (1/30 s when it is unknown).

The transport's `· f` readout is the reference stream's frame on screen,
1-based like the tiles' `N/count` labels (`f–` before its first frame); with
no reference it is time × the timeline's fps. `step: <seconds>`
(greater than 0, at most 60) always steps by that fixed amount.

**Waiting for data (`afterHold`).** Playback of a synchronized episode (MCAP)
never draws an instant some view cannot draw yet: while a frame or chunk is
still loading the clock waits, and the transport shows it as buffering. With
`afterHold: resume` (the default) playback continues from where it waited, one
normal-speed step at a time — every frame that loads is shown, and playback
falls behind wall-clock time instead of jumping (a cold 60 fps episode played
at 1× while it is still loading shows all of its frames). `skip` is the
earlier behaviour: the clock jumps to where the stalled step was headed, which
on a busy page drops a few frames after each wait. Either way, when frames are
loaded but drawing itself is slower than real time (a high speed such as 4×,
a slow machine), frames may be dropped to keep up.

Hosts that render `` directly pass the block as the `playback`
prop; `DatasetBrowser`, `EpisodeBrowser`, `EpisodeList` and the collection
browser pass `config.playback` through. A collection host that draws the
selected episode itself (`renderSelected(info, options)`) receives the block
as `options.playback`. The generated MCAP player has no `.dreamrc` of its own:
hosts hand it the governing config's block as
`` (MCAP files only).

**Start-time override (hosts).** `` parks
the first episode the component shows at that time instead of at `startAt` —
for a shareable link such as `?t=12.5`. It is read once: later episodes, or a
change after the start is resolved, follow `startAt` again. A time past the
episode's end parks at the end (after `settleTimeoutMs`); a value that is not
a finite number ≥ 0 is ignored. With `autoplay`, playback starts from it.

The same override exists wherever an episode is opened: `` for the generated MCAP player, and `` for a collection. A
collection gives it to the **first** episode it opens on its own — the
auto-opened first episode, or the host's `selectedPath` on mount (a link's
`?episode=`) — and to `renderSelected` as `options.initialTime`. Opening
another episode or closing the preview spends it: every later episode,
including a return to the first, opens at `startAt`. Grid and hover previews
and episode list rows never use it.

<span id="dataset--which-episodes-parsed-how" />

## Select episodes

| `dataset` key                     | Use                                                        |
| --------------------------------- | ---------------------------------------------------------- |
| `format`                          | `lerobot`, `umi`, `mcap`, `folder`, or a registered reader |
| `episodes: auto`                  | Ask the reader to enumerate; the default                   |
| `episodes: 'episodes/*/'`         | Select directories with a glob                             |
| `episodes: { limit: 3 }`          | Preview three automatically enumerated episodes            |
| `episodes: { glob, sort, limit }` | Filter, order, and cap glob results                        |
| `path`                            | Select a UMI store or one MCAP file                        |
| `fps`                             | Supply the clock for folder stills or a UMI ReplayBuffer   |

`sort` accepts `name`, `name-desc`, or `none`. Path globs support `*` within a
segment, not recursive `**`. Folder datasets need a glob.

### Find MCAP files in nested folders

For files such as `2026/12/30/some-quick-test/arm.01.mcap`, put this
configuration at the root above `2026`. In a DreamLake Source, you can
use `.dashrc`. If the folder already has a `.dreamrc`, edit it there.
DreamLake reads `.dreamrc` first when both files exist.

Use one wildcard per folder level
you want to match. With `auto`, the MCAP reader lists only the root.

```yaml
version: 1
dataset:
  format: mcap
  episodes: "2026/12/30/*/*.mcap"
views:
  - view: metaPanel
  - view: fields
```

Each matching file is one episode. Within this dataset, its ID is the
entire relative path, including `.mcap`. The default `metaPanel` shows
that path for nested MCAP files. Root files keep their short headings.
A host can supply its own heading.

For two folders containing `arm.01.mcap`, both `{episode_name}` values
are `arm.01`. Use `{episode_path}.vtt` to select a different sidecar
beside each file, such as `2026/12/30/some-quick-test/arm.01.mcap.vtt`.

When saving a selection across datasets, include the workspace, Source
and dataset root. Source requests use paths relative to the Source.
If the dataset starts in a subfolder, include that subfolder once.

The [Dash experiment prefix](https://docs.dreamlake.ai/ml-dash/guides/experiments)
identifies a run. Its local `.dash/` directory has no special meaning in
a Source. Use the paths listed by the Source.

<span id="datasetlabels--names-the-container-got-wrong" />
<span id="datasetannotations--tracks-that-live-beside-the-data" />

## Labels and annotations

```yaml
dataset:
  format: lerobot
  labels:
    "observation.state[3]": Wrist flexion
  annotations:
    subtasks: annotations/episode_{episode_index:06d}.vtt
```

`labels` changes displayed names; bindings keep the original addresses.
Annotation paths are relative to the dataset root. Templates accept
`episode_index`, `episode_name`, and, for glob selection, `episode_path`.
A declaration replaces a same-named field in the viewer's inventory.

<span id="storage--where-the-dataset-lives" />

## Storage

| Driver          | Keys                                                                                  |
| --------------- | ------------------------------------------------------------------------------------- |
| `hf`            | `repo`; optional `root`, `revision` (default `main`), `repoType` (default `datasets`) |
| `http`          | `url`; directory listing uses `index.json`                                            |
| Host-registered | Identifiers expected by the application driver                                        |

A config's `storage` takes precedence over an injected storage instance or
`rootStorage`. Omit it when a host should supply the dataset's location.
Credentials belong in the host's authorized driver, not in the config.

<span id="live-example" />

## Complete example

This folder dataset combines camera overlays, object motion, and task intervals.
Scrub the timeline to compare all three at one moment:

```yaml file=".dreamrc.yaml"
version: 1
name: Hand-object 3D recon (TACO)
storage: { driver: hf, repo: live9080/dreamlake-hand-object }
dataset:
  format: folder
  episodes: "episodes/*/"
views:
  - split: row               # ONE fixed height for the pair - the video takes
    height: 170              # its aspect width, the 3D scene fills the rest
    children:
      - view: videoStack
        cameras: ["*"]
        overlays:                                    # the one slot that draws
          - { field: hand_keypoints, as: keypoints } # two different things,
          - { field: subtasks, as: segments }        # so each entry says which
      - view: recon3d
        geometry: ["scene"]
        up: [0, 0, -1]       # near-top-down ego capture: the camera looks
                             # down at the table, so up is back along -z
        tracks:                                     # …moved by these
          - { field: "*_pose", as: transform3d }    # kettle_pose -> node kettle
          - { field: "hand_verts_*", as: vertices3d }
          - { field: "hand_joints_*", as: pose3d }
  - view: timeline
    tracks: [subtasks]
```

## Custom visualization

A Source host can open a custom HTML visualization stored in the Source
instead of, or next to, the dataset views:

```yaml
visualize:
  type: custom
  entry: .dreamlake/visualization/index.html
  title: Teleop review
  sourceFiles: [runs/2026-12-20.mcap]
  defaultView: episodes
```

| Key | Accepts | Default |
| --- | --- | --- |
| `type` | `custom` (required) | — |
| `entry` | an `.html` / `.htm` path under `.dreamlake/visualization/` with no `..`, `?`, `#` or `%` (required) | — |
| `title` | non-empty string | the top-level `name`, then "Visualization" |
| `sourceFiles` | list of relative Source paths the visualization offers to open | none |
| `defaultView` | `episodes` — land on the episode list (needs a valid `dataset` and `views`) | the visualization |

Unknown keys under `visualize` are rejected. `validateVisualization(value)`
checks the block on its own, for files that carry no dataset.

## USD scene collections

Use one USD file per episode with `format: usd` and an explicit file glob.
USD, USDA, USDC and USDZ are supported. The reader lists files without
fetching scene bytes; each episode exposes one `scene` file field.

```yaml
version: 1
name: Simulation scenes
dataset:
  format: usd
  episodes:
    glob: "*/*.usdz"
    limit: 10000
views:
  - view: metaPanel
  - view: usd
    scene: [scene]
    height: 640
```

The `usd` view accepts exactly one file in its `scene` binding. It renders in any app using the package-owned USD renderer, also used by DreamLake Libraries. Each nearby episode mounts its scene as it enters view.
The renderer loads scene data in a worker and releases resources on unmount.
Static scenes render on demand.

While layers and textures download, the viewer shows received bytes and file
counts. A percentage covers the currently requested downloads when their sizes
are available; dependencies discovered later can increase the total. Unknown
sizes show bytes received without a percentage. Composition and geometry loading
remain separate from network progress, and retries start with fresh counters.

Place `.dreamrc` at the collection root without `storage`. The app supplies
the Project or Source location and resolves dependencies using its authorized
read interface. Keep relative dependencies inside that location. Absolute
external URLs are refused. USDZ packages resolve their own embedded resources.
This is a static visual preview, not a physics simulation. Unsupported USD
primitives, materials and missing dependencies appear as viewer warnings.

<span id="collection-browser" />

<span id="episode-list-and-grid" />

## Browse episodes

`DatasetBrowser` renders the configured `views` for each matching episode.
Set `dataset.episodes` to control discovery. Omit `browser` for the default
behavior. Episodes mount near the viewport and load in pages. An optional
`browser.pageSize` controls the page size (1–200), independently of the
episode limit.

DreamLake Sources keep search and navigation in the file pane. Opening
Episodes shows the content directly, including for older configurations
that specify `mode: collection` or `mode: list`. Omit the mode in new files.
Readers can switch between List and Grid in the UI without editing YAML.

### Compare episode rows and open a recording

In a DreamLake Source, use one directory configuration to compare recordings vertically.
This example starts each MCAP in List and keeps its full timeline in Grid.

```yaml
version: 1
dataset: { format: mcap, episodes: auto }
browser: { layout: row }
views:
  - view: metaPanel
  - split: row
    height: 240
    children:
      - view: lineChart
        title: Forward command
        series: [{ field: [/cmd_vel, twist.linear.x] }]
      - view: lineChart
        title: Yaw rate
        series: [{ field: [/imu, angular_velocity.z] }]
  - view: timeline
    tracks: []
    trackFiles: { "run.mcap": "timeline/run.json" }
```

| Layer | Effect in this example |
| --- | --- |
| `browser.layout: row` | The Source host starts each recording, in the episode list and in a file's own pane, in List: matching plots in authored order in one 144 px horizontal strip. Plot tiles are 320 px wide. Media stacks use their aspect ratios. List hides timelines unless the `timeline` view sets `showInList: true`. |
| `split: row` in `views` | Switching to Grid shows the authored 240 px chart row and the full timeline. Files with the corresponding track data show the events and states. List replaces the authored 240 px with its strip height. |

A recording with only a yaw signal shows one left-aligned plot. A recording with
both signals shows both plots side by side. Scroll the strip horizontally on a
narrow screen. Both examples use the same directory configuration.

### Page structure and sizing

The Source host and the detail player add structure around your `views`. Every
piece is a `browser` key; omitting a key keeps the behaviour described above.

```yaml
browser:
  layout: { mode: grid, timeline: inline }
  gridColumns: 3
  row: { height: 200, itemWidth: 280 }
  keepAuthoredSizes: true
  chrome: { metaPanel: false, fieldsDisclosure: false, transport: auto }
```

| Key | Default | Effect |
| --- | --- | --- |
| `layout` | `grid` | `grid` or `row`, or `{ mode, timeline }`. `mode` is the arrangement a recording starts in; readers can switch it. `timeline: footer` puts the timeline full width under the panels; `inline` keeps it among them in authored order. The default is `footer` in grid and `inline` in row. In List (row), `timeline` currently places only timelines whose view sets `showInList: true`; the others are not shown. |
| `gridColumns` | unset | Integer 1–12. Unset, the Source grid shows the authored views as written, and a host preview pane (CI/CT evidence) regroups them into its own responsive column count (2 when it gives none). Set, the host regroups a grid with more than one visual panel — metadata on top, panels in this many columns, timeline as footer unless `layout.timeline: inline` — and the authored count wins over the pane's. |
| `row.height` | `144` | Height in px of the one List strip each recording gets. An authored `split: row` height does not set it. |
| `row.compactHeight` | unset | Older name for the strip height, still accepted. Used only when `row.height` is unset. |
| `row.itemWidth` | `320` | Width in px of every List tile except `metaPanel` and media stacks (`frameStack`, `videoStack`, `depthStack`), which keep their aspect ratios. Opted-in inline timelines use it too. |
| `keepAuthoredSizes` | `false` | Keep the authored leaf sizes the host would otherwise remove when it regroups views: `height`, `width`, `aspectRatio` and `flex` in List; `width`, `minWidth` and `flex` in a regrouped grid. The shared sizing then fills in only what is unset. |
| `chrome.metaPanel` | `auto` | `false` stops the host from adding a name/duration header above a single file that has no authored `metaPanel`. |
| `chrome.fieldsDisclosure` | `auto` | `false` removes the closed **Fields** disclosure a detail player adds under a message log whose views omit `fields`. |
| `chrome.transport` | `auto` | `false` removes the compact play/scrub bar a detail player adds when the views have no `timeline`. |

`DatasetBrowser` passes `chrome` to each `DatasetViz`. The Source page renders
each recording directly, with no collection index; a file's own pane uses the
same List strip as the episode list. `layout`, `gridColumns`, `row`, `keepAuthoredSizes` and
`chrome.metaPanel` are read by the host that regroups the views. Unknown sub-keys and out-of-range values are rejected by `validateDreamrc`.

#### Ignored collection keys

These `browser` keys configured the collection picker that `browser.mode: collection`
used to open. Since 0.36.1 every matching episode renders directly, and neither
`DatasetBrowser` nor the Source page reads them. Older files still validate, so
nothing breaks, but each key produces a warning in the list above the episodes
(and in `check-dreamrc` output). Delete the key to clear the warning.

| Key | Warning |
| --- | --- |
| `open` | `browser.open is ignored by the Source page since 0.36.1 (every matching episode renders directly; none is pre-opened); remove it` |
| `selection` | `browser.selection is ignored by the Source page since 0.36.1 (there is no collection selection to preview or navigate); remove it` |
| `groupBy` | `browser.groupBy is ignored by the Source page since 0.36.1 (episodes are not grouped into directory sections); remove it` |
| `preview` | `browser.preview is ignored by the Source page since 0.36.1 (episodes render as players, not thumbnail or interactive cards); remove it` |

A malformed value is still an error, as before. `dreamrcWarnings(config)` returns
the same messages for a host or tool that validates without opening the dataset;
`openDataset` puts them first in its `warnings`. The standalone
`` still takes `open`, `selection`, `groupBy` and `preview` as
props — only the `.dreamrc` keys are ignored. `browser.mode` is not on this list:
the host still reads it (`list` keeps a shared MCAP config, and any mode turns
off the generated `mcapPreview` collection).

### Folder clicks and initial index layout

Set `browser.folderClick: preview` to open a folder's configured view on the right.
Keep the current Source folder visible on the left.
Use **Browse folder** in the folder menu to enter that folder.
A folder without a matching configured view keeps normal folder navigation.

The file pane starts in Grid by default. An optional `browser.indexLayout`
sets its initial layout to `grid` or `list`. Readers can change the layout
in the pane. A saved or explicit choice takes precedence.

These examples use sample metadata and schematic posters.
The Source shell illustrates host navigation. The right panel runs `DatasetBrowser`.
The YAML uses the current folder's authorized storage.

**Preview a folder. Start the file pane in Grid.**

```yaml file=".dreamrc.yaml"
version: 1
name: Task episodes
dataset:
  format: folder
  episodes: "tasks/*/*/"
browser:
  folderClick: preview
  indexLayout: grid
views:
  - view: metaPanel
```

**Browse into a folder. Start the file pane in List.**

```yaml file=".dreamrc.yaml"
version: 1
name: Task episodes
dataset:
  format: folder
  episodes: "tasks/*/*/"
browser:
  folderClick: browse
  indexLayout: list
views:
  - view: metaPanel
```

The Source host handles folder clicks and file layout. The default action
is `browse`. Use `folderPreview: stack` and `foldersFirst: true` in `browser`
to show folder stacks above files. The optional `browser.layout` sets the
initial arrangement of charts within each episode. List puts charts in a
horizontal row. Grid uses the authored layout. The toggle appears for
multiple visual charts, excluding `metaPanel` and `timeline`.

### Folder README

The Source host shows the browsed folder's README by default. It looks for
`README.md`, `README.markdown`, `README.mdown`, `README` or `README.txt` (any
case) directly in the folder, preferring Markdown. Browse renders it below the
file list. Visualize shows it in a panel beside the playback, with a show/hide
button in the view's tab row. Relative links and images resolve against the
folder, inside the Source.

```yaml
browser:
  readme: collapsed      # auto (default) | collapsed | hidden
  readmePlacement: end   # end (default): below the list, right of playback | start
  readmeWidth: 420       # side panel width in CSS px, 200–960 (default 360)
```

| Key | Values | Default | Effect |
| --- | --- | --- | --- |
| `browser.readme` | `auto`, `collapsed`, `hidden` | `auto` | `auto` opens the README. `collapsed` shows only its name and the toggle. `hidden` shows no README. The file stays in the list. |
| `browser.readmePlacement` | `end`, `start` | `end` | `end` puts the README below the list and to the right of the playback. `start` puts it above the list and to the left. |
| `browser.readmeWidth` | integer 200–960 | `360` | Width of the README panel in Visualize. The panel is never wider than half the view. |

A reader's show/hide choice applies to the current folder only and never
changes the `.dreamrc`.

### Playback and file previews

The camera and charts in an episode share a clock. Include a `timeline`
view to seek and control playback.

<a href="/examples/interactive-episodes/dreamrc.yaml" download=".dreamrc">
  Download a complete runnable PushT <code>.dreamrc</code>
</a>
. Save it as `.dreamrc`; if your browser removes the leading dot, rename the
download. In a Source, omit `storage` to use the current folder's authorized
storage. Keep the field names appropriate to the actual dataset format.

File browsers can reuse the public `InteractivePreview` without nesting another
episode grid. Feed it a discovered `EpisodeInfo` and the existing dataset
handle; keep one active identity in the host. `onOpen` preserves ordinary click
and keyboard opening, while a held horizontal drag activates the inline view.
The host must put this primitive beside its file-opening button, not inside it.
An episode without a thumbnail can use an ordinary file icon as its poster.

```tsx

<InteractivePreview
  ds={dataset}
  info={info}
  views={config.views}
  labels={config.dataset.labels}
  active={activePath === info.path}
  onActivate={() => setActivePath(info.path)}
  onOpen={() => openFile(info.path)}
>
  <EpisodePoster info={info} />
</InteractivePreview>;
```

Enumeration supplies membership; rendering supplies visualization. A host must
not invent file entries for logical episodes without file paths, redirect
Source entries to another storage authority, or materialize all episodes merely
to decorate a list. Folder counts can include descendant episodes without
opening their media.

There are three separate decisions:

| Configuration      | Meaning                                                                                           |
| ------------------ | ------------------------------------------------------------------------------------------------- |
| `dataset.episodes` | Which current files or records are episodes; the reader may enumerate automatically when omitted. |
| `browser`          | Optional folder covers, folder actions, page size and initial layout.   |
| `views`            | What to render **inside each episode**, using its current data and shared clock.                  |

A custom HTML tab is an optional host extension for content outside this model.
It does not replace episode discovery and should receive the current folder or
selection context rather than contain a copied file inventory. A custom reader
is needed only when the recorded format or its relationships cannot be read by
an existing adapter; it does not replace `views` or `browser`.

An episode can be a static environment. The current USD reader returns no
timeline, so the viewer opens an orbitable scene and dragging does **not** invent
motion. Playback needs a recorded video/trajectory, or animated USD with a reader
that exposes time samples. Adding `timeline` alone cannot make a static scene play.

Use an explicit glob and adequate episode limit to cover all task directories.
The glob syntax does not support `**`. Several visible scenes can mount at once.

## Indexed USD catalogs and thumbnails

A precomputed index avoids walking every task directory and supplies previews
without downloading USD. Store it beside the collection, then configure:

```yaml
version: 1
dataset:
  format: usd
  index: .dreamlake/usd-scenes/index.json
  episodes: { limit: 10000 }
views:
  - view: usd
    scene: [scene]
    height: 70vh
    framing: workbench
    focusPaths: [/World/robot, /World/deformables]
```

Example index (JSON):

```json
{
  "version": 1,
  "generatedAt": "2026-11-11T00:00:00Z",
  "scenes": [
    {
      "path": "task-a/episode-001.usdz",
      "task": "Task A",
      "bytes": 8521546,
      "thumbnail": ".dreamlake/usd-scenes/thumbs/episode-001.jpg"
    }
  ]
}
```

`path` is required, unique and relative to the dataset root. `title`, `task`,
`bytes` and `thumbnail` are optional metadata; `thumbnail` is also root-relative.
Only supported USD suffixes are accepted. Parent traversal, absolute paths and
external URL strings are refused. The reader caps indexes at 8 MiB and 100,000
entries. Use auto enumeration (omit `episodes` or set a limit without a glob);
a glob selects storage enumeration instead of the index.

The Source file pane resolves covers through the same authorized storage as
scene files. Missing thumbnails do not prevent the configured `usd` view
from loading scenes in Episodes.

Generate thumbnails outside the interactive page with bounded concurrency,
using the same camera/material settings as the preview. Publish images before
the index/config. Record inventory coverage and generation failures; never point
a failed scene at another scene's image. The index is a snapshot: regenerate it
when files, sizes, content or rendering settings change. It does not discover
new files automatically. Keep the glob-based config when live enumeration is
more important than a precomputed catalog.

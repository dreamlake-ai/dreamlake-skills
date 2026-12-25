# Write the `.dreamrc`: match the format, bind the views

For data already reachable through a DreamLake source or public storage.
Inspect its root and use the matching reader and field names; never invent
keys — fetch the reference page for option-level detail.

## 1. Match the dataset to a `format`

For USD files or packages, start with [Scene collections](#scene-collections)
before applying the folder recipe below.

`dataset.format` names the reader. Look at the dataset root and match:

| you find at the root | `format` | requires |
|---|---|---|
| `meta/info.json` with `features` (LeRobot v2.0/v2.1/v3.0) | `lerobot` | nothing — reads as-is; cameras must be `dtype: video`/`image` in `info.json` |
| `*.zarr.zip` or a `.zarr/` directory (UMI / ReplayBuffer) | `umi` | nothing; camera arrays need an image codec (JPEG/PNG) so one chunk = one frame |
| `*.mcap` files, one per episode | `mcap` | check the index and encoding against the [MCAP reader reference](../reference/viz-dataset-viz-reference.md#mcap) |
| `model/` + `episodes/*/frames.parquet` + `episode.json` (a DreamLake sim-playback dataset — MuJoCo teleop recording, or a URDF motion clip) | `folder` | nothing — the writer made the layout (usually the `.dreamrc` too); `episodes: "episodes/*/"`, bind the `mujoco` or `urdf` view per `episode.json.sim` ([sim-playback](sim-playback.md)) |
| anything else — videos, image folders, CSVs, parquet | `folder` | one directory per episode, enumerated by a glob (recipe below) |

For LeRobot, UMI and root-level MCAP files, start with `episodes: auto`.
HDF5 and RLDS/TFRecord have no reader — use the publisher's
LeRobot export, or extract to the folder layout.

**Folder-layout recipe** (raw recordings): arrange
`episodes/run_001/{cam_front.mp4, joints.parquet, annotations/subtasks.vtt, …}`
— one directory per episode, a file's basename is its track name, an
`annotations/` subdirectory is searched too. Numbered stills collapse into
one scrubbable track (declare `dataset.fps` or clocks drift). Full recipe
and per-payload shape rules:
[reference/viz-dataset-viz-requirements.md](../reference/viz-dataset-viz-requirements.md).

### MCAP discovery

Inspect paths from the dataset root. Check for both `.dreamrc` and
`.dashrc` before adding a config. Preserve the active file.
For nested files, follow
[Select episodes](../reference/viz-dataset-viz-spec.md#select-episodes)
and match the observed depth with a glob. If two folders share a
leaf name, verify each file opens by its full relative path including
`.mcap`. Keep the workspace, Source and dataset root with
saved selections. For paired recordings, check both paths against the
manifest before grouping them. Keep Dash run prefixes separate.

For a Source containing several MCAPs, decide whether the requested layout
belongs to the dataset or one recording. Keep episode discovery for the shared
layout. For an exception, follow the lookup order in
[Single MCAP files](../reference/docs-sources.md#single-mcap-files).
Inspect existing sibling and folder configs before editing the root.

### Check the layout

Show matching episodes directly. Omit `browser.mode` and leave List/Grid
to the reader. Use the Source file pane for navigation and search. When
repairing a legacy collection, remove the mode and obsolete picker settings.
Preserve discovery, field bindings, folder actions and per-file overrides.
Check that switching chart layouts leaves the same episodes visible.

## 2. Drop in a minimal `.dreamrc`

At the dataset root, with your `format` (copy
[assets/dreamrc/fields.dashrc](../assets/dreamrc/fields.dashrc)):

```yaml
version: 1
dataset:
  format: lerobot        # lerobot | umi | mcap — or folder, with:
  episodes: auto         # folder uses a glob instead: "episodes/*/"
views:
  - view: fields         # step 3: prints what the dataset holds
```

A `.dreamrc` at the dataset root must NOT contain a `storage:` block — the
app injects the location. Only standalone copies (drafts validated locally,
doc examples) declare `storage:` explicitly.

## 3. Read the field inventory

The `fields` view renders every field with the `dtype`, `shape` and `names`
the container reported. The same listing prints from a shell — the script
ships in the [viz-workspace repo](https://github.com/dreamlake-ai/viz-workspace)
(clone it, run from `packages/viz/`):

```bash
npx tsx scripts/check-dreamrc.mts hf:your-name/your-dataset   # a Hub dataset
npx tsx scripts/check-dreamrc.mts https://bucket/my-dataset   # any object storage
```

This listing is what you write bindings against. The viewer never guesses
what a column means — you know `[21,3]` is a hand skeleton; the next step
is where you write that down.

For an MCAP camera, inspect the packet format as well as the schema name.
For a repeated joint array, inspect the joint identifiers and map each desired
joint to its dimension separately in the command and feedback topics. For a
hand or base path, select the two coordinate dimensions from the recorded pose
topic. Use the [MCAP bindings](../reference/viz-dataset-viz-reference.md#mcap)
and [trajectory view](../reference/viz-dataset-viz-views.md#trajectory2d)
when writing these entries.

## 4. Bind views

Replace `fields` with real views, naming which field goes where:

| data shape (from the inventory) | view |
|---|---|
| camera videos / image files | `videoStack` |
| image sequences (one file/chunk per frame) | `frameStack` |
| depth maps (float `[H,W]` or 16-bit PNGs) | `depthStack` |
| numeric columns (joints, actions) | `lineChart` |
| 2D positions over time | `trajectory2d` |
| task / subtask labels over time | `timeline` |
| discrete signals (gripper open/close) | `bandTrack` |
| 2D keypoints (`[J,2|3]` or COCO json) | `videoStack` `overlays`, `as: keypoints` |
| 3D keypoints, poses, meshes, glTF | `recon3d` |
| per-frame point clouds (`[N,3|6]`) | `pointCloud` |
| MuJoCo named channels + model snapshot (sim playback) | `mujoco` — [sim-playback](sim-playback.md) |
| URDF joint channels + robot snapshot (sim playback) | `urdf` — [sim-playback](sim-playback.md) |
| episode metadata | `metaPanel` |

A complete LeRobot binding is in
[assets/dreamrc/lerobot.dashrc](../assets/dreamrc/lerobot.dashrc):

```yaml
version: 1
dataset:
  format: lerobot
  episodes: auto
views:
  - view: videoStack
    cameras: ['observation.images.*']         # glob: every camera
    overlays:
      - { field: observation.keypoints_2d, as: keypoints }
  - view: lineChart
    series: [{ field: observation.state }]    # one trace per named dim
  - view: timeline
    tracks: [{ field: subtask_index, as: segments }]
```

Three things carry the whole grammar:

- **the slot** (`cameras`, `series`, `tracks`, `overlays`, `cloud`,
  `geometry`) decides how a field is decoded;
- **`as:`** settles it when a slot could read the field two ways
  (`keypoints` vs `segments` on `overlays`; `transform3d` / `vertices3d` /
  `pose3d` / `pointcloud` on `recon3d`) — the validator tells you when it is required;
- **globs** (`*`) bind whole families at once; names are never split on
  dots.

Layout composes with `split: row | column | grid` nodes; every view takes
`width` / `height` / `aspectRatio`. Every key with defaults:
[reference/viz-dataset-viz-spec.md](../reference/viz-dataset-viz-spec.md) —
every view's options, next to a live demo:
[reference/viz-dataset-viz-views.md](../reference/viz-dataset-viz-views.md);
robots, frame trees and URDF animation:
[reference/viz-dataset-viz-robots.md](../reference/viz-dataset-viz-robots.md).

For a Quest depth and hand overlay, inspect the actual fields for each
recording layout. Check one eye's projection metadata and the hands' frame
against the [MCAP reference](../reference/viz-dataset-viz-reference.md).
Follow the [recon3d example](../reference/viz-dataset-viz-views.md#recon3d)
with that eye and the tracked hands in one scene. Keep the original recordings
in place. If calibration is missing, use a depth tile and explain the limit.

Next: [validate](validate.md) until every binding decodes, then place the file
at the dataset root ([connect](connect.md)) and update that folder's README with
what to open in Visualize ([readme](readme.md)).

## Compare recordings vertically

Choose a continuous list with a Row preview when a reviewer needs to scan
signals across recordings and open individual files for event analysis. Start
from the [compact Row and full recording example](../reference/viz-dataset-viz-spec.md#compare-episode-rows-and-open-a-recording).
Inspect the existing directory layouts and any file-specific overrides first.

- Pick two recordings from the same list, one with a single matching plot and one with several plots and dense labels. Verify the actual field matches in both.
- Open Episodes fresh, then toggle Grid and List. Measure the settled heights, chart widths and order. At narrow width, scroll the plots horizontally.
- Drag the preview slider and check that its time changes. Inspect the network while jumping past several screens. Check the peak number of active recordings, and verify that the comparison preview skips label assets.
- Open the dense recording itself. Zoom to closely spaced events, select each, and check their timestamps and details. Capture the list and detail views for review.

## Scene collections

When the input is a collection of USD scenes, inspect the root and a sample
package before choosing the episode glob. Follow the USD scene collection
recipe in [configuration reference](../reference/viz-dataset-viz-spec.md).
Check that the enumeration covers all task directories and excludes support
assets. Test one scene from each task, then switch scenes and inspect viewer
warnings, materials, camera framing and resource cleanup. Verify both the
individual file preview and the collection's Visualize view before reporting
completion. Do not infer successful rendering from a valid configuration.

Open Episodes and verify that visible scenes render without selecting a card.
Scroll to a later scene and check that only nearby viewers mount.
For independent consumers, follow the resource API reference and run the
built-package example, including emitted worker, WASM and CSS assets. Hosts
inject scoped authorization; they do not replace the public renderer.

For a visual catalog, inspect existing preview assets before generating new
ones. If previews are absent, precompute thumbnails with bounded offline work;
never generate them by opening every scene in the user's browsing session.
Keep the original scene path on each index entry, verify index coverage against
the complete inventory, and record missing or failed thumbnails honestly.
Publish into a fresh managed prefix, verify representative image readback,
then switch the root config to the documented index. Preserve source scenes and
unrelated files. Regenerate previews after scene content or framing changes.

Validate file search, empty folders, episode content after folder navigation,
thumbnail failures, keyboard access, narrow screens and dark theme. Check rapid
switching and sustained browsing for overlapping workers, scene downloads or
retained GPU resources. Verify standalone, Libraries, Project and Source entry
points before declaring a shared-renderer change complete.

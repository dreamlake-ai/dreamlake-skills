<!-- generated from https://viz.dreamlake.ai/dataset-viz/views.md at 0.35.24 48ee4b5d; do not edit -->

<span id="view-components" />

# Choose a view

Start with the field you want to inspect. A video shows appearance; a chart
shows change; a trajectory or 3D scene shows motion in space. The examples below
include complete configs over public data.

All views accept `width`, `height`, and `aspectRatio`. Time-based views share
the episode cursor. Pair 3D scenes with a timeline or chart so you can change
time while keeping the scene pointer for orbiting.

## videoStack

Compare camera streams at the same episode time. Bind video or image fields to
`cameras`; use `columns` to arrange the tiles. This example adds hand keypoints
and interval captions through `overlays`. `as` selects the annotation type,
and `on` associates an overlay with a particular camera.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: live9080/dreamlake-ceramics }
dataset: { format: folder, episodes: "episodes/*/" }
views:
  - view: videoStack
    cameras: ["*"]
    columns: 1
    overlays:                              # this slot draws two different
      - { field: hand_keypoints, as: keypoints }   # things, so each entry
      - { field: subtasks, as: segments }          # says which one it is
```

## frameStack

Use `frameStack` when each camera is stored as encoded frames. The cursor selects
a frame to load, with nearby frames prefetched. The recording's fps maps frame
indices to seconds. Check image-codec support in the browser used to view it.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: omarrayyann/mv-umi }
dataset:
  format: umi
  path: bottles_rack_data.zarr.zip
  fps: 59.94
views:
  - view: frameStack
    cameras: ["camera0_rgb", "camera1_rgb"]
    columns: 2
```

## lineChart

Bind a scalar or vector to `series` to see how it changes with time. A vector
becomes a family of traces. Here the two action columns are target x/y positions;
`unit: px` labels their stored units without converting them. Use an explicit
`yRange` when comparing the same signal across episodes.

`lineWidth` sets the chart-wide width in CSS pixels (default 2); a series entry's
`width` overrides it. `activeLineWidth` sets the emphasized width when series
identification is active, with a floor at the resolved base width. By default
active traces use 1.65 times that base. These options pass through to
[`EpisodeLineChart`](https://viz.dreamlake.ai/components/episode-line-chart#line-width-and-active-emphasis),
including `highlightOnHover: true` when pointer identification is wanted.
Keep reference traces readable with `dash` and `opacity` instead of hairline widths.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: lerobot/pusht }
dataset: { format: lerobot }
views:
  - view: lineChart
    series: [{ field: action }]
    lineWidth: 2             # CSS pixels; a series.width can override this
    activeLineWidth: 4
    highlightOnHover: true
    title: Action - target x / y
    # pusht's action is a target position in the env's 512x512 pixel space.
    # A .dreamrc cannot pass a formatter, so the ticks read raw and 'unit' is
    # the only way to say what they are - without it the axis shows a bare
    # 467.90. (The pointCloud example above leaves it off on purpose: gym-xarm
    # actions are normalised, so there is no unit to name.)
    unit: px
    height: 220
```

For target-versus-measured XYZ positions, see the runnable
[position tracking guide](https://viz.dreamlake.ai/dataset-viz/position-tracking): one time axis, matched
axis colors, thin solid targets, and dashed measurements.

## trajectory2d

To draw a particular path from a multi-column pose topic, set both `xDim`
and `yDim` on the series entry. For example,
`{ field: /poses, xDim: left.position.x, yDim: left.position.y, label: Left hand }`
selects the two named columns. Additional entries can select the other hand
and base from the same topic.

Without explicit axes, an xy path shows where the target moved. The view uses columns named `x` and
`y`, or the first two columns. `invertY` defaults to image coordinates; set it
to `false` for upward-positive y. A `window` limits the displayed path to seconds
around the cursor. The faint background path provides context. The last 1.5 seconds
of motion fade from bright at the current position to dim at the oldest end.
An outlined 8-pixel dot marks the current position at any panel size.

Hover anywhere in the plot to preview the episode. The left edge is the start,
the center is halfway through, and the right edge is the end. Click to seek
to that time.

Set `lineWidth` for the whole view (default 2 CSS pixels), and `width` on a
`series` entry to override one path. `activeLineWidth` sets the recent trail's
width; its default is 1.65 times the path width, and an explicit value never
thins the base path. This changes stroke styling only: coordinates, missing-value
gaps, cursor lookup and seek times keep their existing behavior. Widths do not
scale with the SVG viewBox. Zero hides both the base and trail strokes but keeps
the cursor marker and recorded data. Negative or non-finite values use the same
fallback rules as the [line chart](https://viz.dreamlake.ai/components/episode-line-chart#line-width-and-active-emphasis).

A calibrated map can sit behind trajectories recorded in the map frame.
The map loads when the panel has a path to draw. The view fits the recorded
path and preserves the scale of the map. Set `extent: [minX, minY, maxX, maxY]`
on the trajectory view to include a shared area in world coordinates across episodes.
Samples outside this area also stay in view.

```yaml
background:
  image: replay/obstacles.png
  relativeTo: source
  metersPerPixel: 0.075
  originXY: [-46.3, -24.8]
  originCorner: bottomLeft
```

Paths default to the dataset directory. A DreamLake Source can resolve paths
from its root with `relativeTo: source`. An HTTPS image URL is also supported
when `relativeTo` is omitted. Use `bottomLeft` for maps with upward-positive Y
or `topLeft` for image coordinates. Set `invertY` to override that orientation.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: lerobot/pusht }
dataset: { format: lerobot }
views:
  - view: trajectory2d
    lineWidth: 2             # CSS pixels, independent of coordinate scale
    activeLineWidth: 4       # recent trail; never thinner than the base path
    series: [{ field: action, width: 2.5 }]  # override this path only
    height: 260
```

## timeline

The default `presentation: full` displays the timeline. Omit `tracks` to discover interval fields.
Use `tracks: []` to skip field discovery. Sidecar tracks in `trackFiles` still load.
Use `presentation: transport` for one play button, seek slider and clock readout.
This skips both track sources and the ruler. The Source list Row preview keeps the full time ruler and playback controls and suppresses only label tracks.
The ruler appears when duration is available while interval data loads.
Bind labelled intervals to `tracks`. WebVTT files, string columns, and integer
columns with label tables can supply them. With no tracks, a known episode
duration still gives you a ruler. `controls: false` hides the playback bar.

The playback bar's speed menu offers 0.25× to 2× in quarter steps, then 2.5×,
3× and 4×. A speed applies to the whole episode: cameras, charts and 3D views
all follow the same clock. An expanded camera or plot covers the playback bar,
so its header carries the same speed menu; choosing a speed there changes the
episode's speed, not only that view's.

Use `trackFiles` to load a small dataset-relative JSON asset for a specific episode
path. Unlisted episodes skip the read. Each file contains an array of tracks with
an `id`, optional `name`, and `blocks`. Times are seconds from the start of that
recording. Leave unobserved time empty. A point uses equal endpoints and
`marker: true`. Zoom in to separate nearby events. Click a marker to seek to its timestamp or a state interval to inspect its details.

```yaml
view: timeline
tracks: []
trackFiles:
  run.mcap: timeline/run.json
```

```json
[{"id":"safety","name":"Safety","blocks":[
  {"start":1,"end":3,"label":"E-stop active","color":"#fa8a7e"},
  {"start":4,"end":4,"marker":true,"label":"Reset","detail":"Operator reset"}
]}]
```

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: live9080/dreamlake-ceramics }
dataset: { format: folder, episodes: "episodes/*/" }
views:
  - view: timeline
    tracks: [subtasks]
```

## bandTrack

Use bands for flags and categorical states, such as an open/closed gripper.
Each column becomes a row of contiguous equal-value runs. `maxLevels` defaults
to 12; a column with more values shows a note suggesting a line chart instead.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: live9080/dreamlake-cognition-v2 }
dataset: { format: lerobot }
views:
  - view: bandTrack
    series:
      - { field: [sub_task_index, sub_task_start] }   # continuous here -> renders the "use lineChart" note
      - { field: [cartesian_so3_dict.cartesian_pose_state, torso_state_8], label: torso_8 }
```

## depthStack

Bind depth fields explicitly to `cameras`. Values are colorized; zero and invalid
readings are transparent. Set `min` and `max` to compare frames on the same
color scale. Otherwise, each frame uses its own valid range. `colormap` accepts
`turbo` or `gray`.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: juyil/libero_spatial_lerobot_depth }
dataset: { format: lerobot }
views:
  - view: depthStack
    # Both are float32 [256,256,1]; naming them is what says "depth maps" -
    # the catalog only ever said "numbers of this shape".
    cameras: ["depth_primary", "depth_wrist"]
    columns: 2
```

## pointCloud

Bind one xyz or xyz/rgb field to `cloud`. The scene fits its camera to the first
frame and follows the shared cursor. Set `up` to match your coordinate system;
the default is z-up. Use the adjacent chart to scrub while the scene pointer
remains available for orbiting.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: rishabhrj11/gym-xarm-pointcloud }
dataset: { format: lerobot }
views:
  - view: pointCloud
    cloud: ["observation.environment_state"]    # float32 [512,6] - xyz + rgb
    height: 360
  - view: lineChart          # the pointer orbits the scene - scrub here
    series: [{ field: action }]
    # Titled so the strip says what it is; no 'unit' because gym-xarm
    # actions are normalised - there is no unit to name, and the title
    # is what carries that.
    title: Action - normalised
    height: 140
```

<span id="app-playback-views" />

## recon3d

Bind scene files to `geometry` and motion fields to `tracks`. A rigid pose,
deforming mesh, and point set use `as: transform3d`, `vertices3d`, and `pose3d`
respectively. Object tracks join named geometry nodes. Set `up` for the data
frame; `trail` controls how much motion appears around the cursor.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: live9080/dreamlake-hand-object }
dataset: { format: folder, episodes: "episodes/*/" }
views:
  - view: recon3d
    geometry: ["scene"]                            # the glTF file; node names join tracks
    up: [0, 0, -1]                                 # near-top-down ego capture: the camera looks
                                                   # down at the table, so up is back along -z
    tracks:                                        # per-frame motion, all parquet tables of
      - { field: "*_pose", as: transform3d }       # numbers, so each says what it is; the
      - { field: "hand_verts_*", as: vertices3d }  # track's name (kettle_pose) is also the
      - { field: "hand_joints_*", as: pose3d }     # glTF node it drives
    height: 360
  - view: timeline           # the pointer orbits the scene - scrub here
    tracks: [subtasks]
```

## metaPanel

Show the episode name, duration, frame rate, and task text supplied by its
reader. Use `note` for a short explanation of the recording and `showTasks: false`
when repeated task text adds little to an episode list.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: lerobot/pusht }
dataset: { format: lerobot }
views:
  - view: metaPanel
    note: any free text rides along here
```

## fields

Inspect field addresses, types, and shapes before writing bindings. The field
name is what goes into `cameras`, `series`, or another slot. Display labels can
be changed without changing that address.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: live9080/dreamlake-lerobot-annotated }
dataset: { format: lerobot, episodes: auto }
views:
  - view: fields
```

For a camera and chart in one row, see [layout](viz-dataset-viz-spec.md#layout).
For a URDF driven by tf or joint states, see [robot motion](viz-dataset-viz-robots.md).
Function-valued options such as tick formatters belong in the React component
API; they cannot be supplied by YAML.

## usd

Render one static `.usd`, `.usda`, `.usdc` or `.usdz` scene. Bind exactly one
file field with `scene: [scene]`. The package includes the real renderer,
worker and WASM; no DreamLake application registration is needed.

``` file=".dreamrc"
version: 1
name: USD robot preview
storage: { driver: http, url: /examples/usd }
dataset: { format: usd, index: scene-index.json }
browser: { mode: collection, groupBy: none, pageSize: 50 }
views:
  - view: usd
    scene: [scene]
    height: 480
    cameraDirection: [1.6, 1, 2]
```

This live example composes an authored robot from a sibling USDA layer and
renders its geometry and colors. Download the [config](https://viz.dreamlake.ai/examples/usd/.dreamrc),
[scene](https://viz.dreamlake.ai/examples/usd/pick.usda), [second scene](https://viz.dreamlake.ai/examples/usd/place.usda),
[robot layer](https://viz.dreamlake.ai/examples/usd/robot.usda) and [scene index](https://viz.dreamlake.ai/examples/usd/scene-index.json), [pick thumbnail](https://viz.dreamlake.ai/examples/usd/pick.jpg), [place thumbnail](https://viz.dreamlake.ai/examples/usd/place.jpg) and [HTTP index](https://viz.dreamlake.ai/examples/usd/index.json)
to run it on your own static server.

| Parameter | Default | Behavior |
| --- | --- | --- |
| `scene` | required | Exactly one file field; wildcards are accepted only if they resolve to one field |
| `height` | `480` | Pixels or CSS size such as `70vh`; parent row slots can supply the height |
| `framing` | `scene` | Fit non-planar subject bounds; `workbench` focuses the upper 62% of those bounds |
| `focusPaths` | `[]` | USD prim path prefixes used in workbench framing; empty uses the upper-bounds heuristic |
| `cameraDirection` | `[-1, 0.65, 0.18]` | Non-zero finite direction from target to camera, normalized before fitting |
| `maxTextureSize` | `2048` | Integer 128–2048; use 512 for offline thumbnail generation to reduce decoder/GPU work |
| `exposure` | `1.0` | Positive tone-mapping exposure, maximum 4 |

Drag to orbit, right-drag to pan and scroll/pinch to zoom. Reset view restores
the configured framing. Focus workbench / Show full scene changes framing
without reloading geometry. Loading reports layers, geometry and textures;
failures offer Retry and unsupported content is listed in warnings.

Search is **not** part of this view. The example explicitly selects the public
collection browser; see [collection configuration](viz-dataset-viz-spec.md#collection-browser)
and [resource injection API](viz-dataset-viz-reference.md#usd-resources).

USD is a static preview, not a simulator or animation player. Renderer support
is bounded by the shipped OpenUSD reader; unsupported primitives/materials may
produce warnings. USDZ embedded resources are supported. Loose dependencies
must remain inside the allowed root and use HTTP(S), CORS-readable URLs without
redirects. Public resolution defaults to the entry file's directory; private or
signed storage must inject authorized resolution. Authored external URLs are
rejected. UDIM PNG atlases require an explicit file manifest listing their tiles.

Only a selected scene downloads. Rendering runs on demand with DPR capped at
1.5, textures capped at 2048 pixels, four concurrent fetches, 256 MiB layer and
texture budgets, a 512 MiB network budget and at most 2048 dynamic dependency
requests. Large images have additional decoder limits. Switching/unmounting
aborts work, terminates its worker and disposes geometry, textures and materials.
These are resource caps, not a promise that every scene below them fits every GPU.

## Inspect a visualization

Move over a camera or plot to reveal its maximize control, or focus the control
with the keyboard. It opens the shared media viewer while the episode's clock
continues to synchronize the expanded visualization with its siblings. The
control fades after 1.8 seconds without pointer activity; focused controls remain
visible. Escape returns to the inline view without resetting the playhead.

In a list of several episodes, the chevron beside maximize (and beside Close in
the expanded view) is **Next episode with _topic_**: it moves to the same
camera or plot in the episode directly after this one, keeping it inline or
expanded as it was. "Same" means the exact fields the view bound. If the next
episode did not record them, nothing moves and the control says so; it never
skips ahead or shows a different topic. The last episode's control reads "Last
episode". It is separate from the timeline's **Next frame** stepper.

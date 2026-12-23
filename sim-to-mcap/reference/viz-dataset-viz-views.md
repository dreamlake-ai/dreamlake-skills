<!-- generated from https://viz.dreamlake.ai/dataset-viz/views.md at 0.39.0 d8c17606; do not edit -->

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
`cameras`; use `columns` (default 3) to arrange the tiles and `tileAspect` (a
number or a ratio like `"16 / 9"`) to give every tile one ratio. This example adds hand keypoints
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

Cameras of one rig are rarely triggered at the same instant (a Quest's right
eye records 3.1 ms after its left). On timestamped streams (MCAP) the cameras
of one frame rate are therefore **paired**: the stack shows the frames of one
capture instant together, instead of each camera's own last frame — which put
left frame k beside right frame k−1 for most of every frame interval during
playback. A pair is shown once all of its frames have been recorded, so no
camera ever shows a frame from after the cursor; a camera that has not started
yet does not hold the others back.

| option | default | meaning |
|---|---|---|
| `pair` | `true` | `false` shows each camera's last frame at or before the cursor, independently. |
| `pairTolerance` | half a frame interval | Seconds (0–1). How far apart two frames of one pair may be; also bounds how far a camera that dropped frames can hold the others back. |
| `pairScope` | `episode` | `episode`: pair with the same-rate streams of every pairing view of the episode — a `frameStack` camera and a `depthStack` stream of one rate agree on the capture instant too. `view`: pair only within this view. |
| `pairRates` | `all` | `all`: a slower stream is also held to the next faster one of its scope — it shows its latest frame recorded at or before the faster picture on screen, never one recorded after it. `same`: only streams of one rate agree; a slower stream shows its own last frame at or before the cursor. |
| `pairHold` | one frame interval of the slower stream | Seconds (0–1). With `pairRates: all`, the longest a slower stream waits for a faster one that stalls (drops frames, a gap). Not applied once the faster stream has shown its last frame. |

Cameras pair only with cameras of the same frame rate (within 10%). Streams of
different rates (the Quest's ~20–30 fps depth beside its ~60 fps cameras) are
**aligned** instead (`pairRates: all`): each slower rate shows the latest frame
recorded at or before the capture time of the next faster rate's picture on
screen (the oldest frame of that pair). Without it, a depth frame recorded a few
ms after a camera pair showed up before the next pair did — for part of every
camera interval the depth was from a later instant than the cameras beside it.
The slower stream is delayed by at most one frame interval of the faster one
(or `pairHold` when the faster one stalls); the faster stream is never held.
Frame stepping keeps the faster stream as its reference, and a slower stream
chosen as `playback.stepReference` steps to where each of its frames first
appears. A slower stream in a view that sets `pairRates: same` is not held.

With `pairScope: episode`, the episode's views that pair share one tolerance:
the smallest `pairTolerance` any of them sets (else half a frame interval).

**Pairing by capture time.** The pairing above compares the times frames were
*logged*. Two encoders do not log one capture together: on the Quest the left
and right images of one capture reach the log up to ±240 ms apart (median
1 ms, p90 11 ms). On `20261219-192130.mcap`, log-time pairing showed the eyes of
two different captures 42% of the time at 1×, 27.78 ms apart at 7.30 s. When the
recording states when each frame was **captured**, a `frameStack` pairs by that
instead (`pairBy`):

- `meta`: a pairing-records channel. Each message is a map with one member per
  camera: an object with an integer `timestamp_ns` (that camera's capture time,
  equal to its frame's MCAP `publishTime`) or `null` (the recorder has no frame
  of that camera for this capture). The Quest's `/cameras/rgb_stereo/meta` is
  one: `{ frame_id, timestamp_ns, left: { timestamp_ns, … }, right: null,
  missing: right }`. The record logged last at or before the cursor is the
  pair on screen. Members are matched to cameras by their timestamps, not by
  name; when two members tie (stereo eyes usually share capture times) the one
  whose name appears in the camera's topic wins.
- `captureTime`: the frames' own capture times (MCAP `publishTime`) on one
  sensor clock. Frames whose capture times agree within `pairTolerance`
  (default here: a quarter frame interval) are one pair. The stack shows the
  newest capture whose frames have all been logged by the cursor. A partner
  that was recorded but is logged later is waited for, for up to `pairWait`. A
  partner that was never recorded (a dropped frame) is not waited for.
- `logTime`: the pairing above.
- `auto` (default): `meta` when a pairing-records channel is found and
  validates, else `captureTime` when the capture times validate, else
  `logTime`.

Neither capture mode is assumed. They are first checked against the
recording's own first frames. Capture times must differ from the log times,
increase frame by frame, and match across the cameras: at least half of the
frames find a partner within the tolerance. Pairing records must name these
cameras' frames. A recording that fails the check (no `publishTime`, cameras
on different clocks) pairs on log time. An explicit `meta` / `captureTime` that
fails logs a console warning saying why.

Where a camera has no frame at the capture on screen, its tile keeps its last
earlier frame, dimmed and labelled *no frame at this capture*. The partner's
tile is labelled *partner missing*. Their surfaces carry
`data-pair-state="missing"` / `"unpaired"` (`"paired"` otherwise), so a check
can assert the state. `data-pair-by` says what the stack ended up pairing by
(`meta`, `captureTime`, or `logTime` after a fallback). Playback, seeking, frame stepping and the readiness
checks all read the same pairing. Each step press moves to the next recorded
capture, so frame numbers may differ between the eyes after a drop.

| option | default | meaning |
|---|---|---|
| `pairBy` | `auto` | `auto`, `meta`, `captureTime` or `logTime` (above). `frameStack` only. |
| `pairMeta` | found by shape | The pairing-records topic, e.g. `/cameras/rgb_stereo/meta`. Without it, `auto` / `meta` use the first msgpack or json channel whose messages are record-shaped and that has a record for about every frame. |
| `pairWait` | `0.25` | Seconds (0–2). With `captureTime`, the longest a capture waits for a partner frame that was recorded but logged later. Past it, the capture is shown with that partner `missing`. The default covers the worst lag between the Quest's eyes (241 ms). |

```yaml
- view: frameStack
  cameras: [/cameras/rgb_left, /cameras/rgb_right]
  pairBy: meta                        # default auto finds it too
  pairMeta: /cameras/rgb_stereo/meta
```

```yaml
- view: frameStack
  cameras: [/cameras/cam_high_left, /cameras/cam_high_right]
  pairTolerance: 0.004   # pair frames recorded up to 4 ms apart
```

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

`autoFill` completes a curve that was only partly loaded before anyone
interacted with the episode (MCAP's
[loading before interaction](viz-dataset-viz-reference.md#mcap)).
While the chart is on screen, the rest of its series loads in the background
after the page's first paint, without a click. A chart that scrolls out of
view stops, and an off-screen chart never starts. `autoFill: true` is the
default and `false` turns it off. An object sets limits:

| Key           | Default | Meaning                                                                                                                       |
| ------------- | ------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `maxMB`       | `256`   | MiB of the episode's file read for on-screen charts. Above it, chunks spread evenly over the episode are read. `0` disables. |
| `quietMs`     | `750`   | How long the page's MCAP reads must have been idle before a background read starts.                                          |
| `concurrency` | `1`     | Background reads in flight across the page (1–4).                                                                             |

```yaml
- view: lineChart
  series: ["/state"]
  autoFill: { maxMB: 64 }
```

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
This skips both track sources and the ruler.

Source List view (`browser.layout: row`, or the reader's List toggle) hides
timelines by default. Set `showInList: true` on each timeline you want to
include alongside the charts. Grid and standalone views keep their configured
timelines. `browser.layout.timeline: footer | inline` places a timeline in List
only when that timeline also sets `showInList: true`; without it the timeline
is not shown in List whichever placement you choose.

```yaml
- view: timeline
  showInList: true
```

The ruler appears when duration is available while interval data loads.
Bind labelled intervals to `tracks`. WebVTT files, string columns, and integer
columns with label tables can supply them. With no tracks, a known episode
duration still gives you a ruler. A blue playhead marks the current position
and stays there when you hover elsewhere. Drag the ruler to seek.
`controls: false` hides the playback bar.
`trackRowHeight` sets each track row's height (default 22 px); `minZoom` and
`maxZoom` bound the zoom (default 1 to unbounded, 1 = whole episode).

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

### Topic waterfall

By default the timeline shows the ruler and any annotation tracks. It skips
per-topic timestamp queries, including during playback and scrubbing.

Set `waterfall: true` on a timeline to inspect one row per MCAP topic under
the ruler. All rows share the ruler's playhead and zoom. A collapsed row is a coverage
strip: message density, with each interval longer than the gap threshold
drawn in red. Expand a row to see a tick for every message, the length of
each long interval, and the stream's stats: count, median Δt, the longest
interval and how many intervals exceed the threshold. Hover a tick for its
timestamp and the Δt to the previous message, or hover a gap for its span.
Click a tick to seek to it, or click a gap to seek to the message before it.
The row header is a button, and Enter or Space toggles the row. In a focused
row, the arrow keys step from message to message. Shift+arrows, Page Up and
Page Down jump between gaps. Home and End go to the first and last message.

The times come from the file's index (MCAP `log_time`), not from decoded
messages. They load lazily. Until you play, seek, or expand a row, a row shows
only what the reader already holds. For a chunked file, that is the chunk
counts. For an unchunked file, it is the part already indexed. After that,
the reader fetches the MessageIndex records, about 16 bytes per message. For
the 535 MB Quest 3 recording, that was 123 small reads totalling 97 KB.
Expanding a row of an unchunked file finishes its index by walking the record
headers.

An options object also enables the waterfall. Use `topics` to limit the rows
to streams you want to inspect. Omit `waterfall` or set it to `false` to
remove the rows and their timestamp queries.

| Option           | Values                                  | Default   | Effect                                                                                                                                              |
| ---------------- | --------------------------------------- | --------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| `topics`         | list of topics, `*` matches any text    | all       | Which rows appear, in this order. By default every topic appears in catalog order, except topics the file states are empty.                        |
| `labels`         | `{ topic: label }`                      | —         | Row labels. Falls back to `dataset.labels`, then the topic.                                                                                       |
| `expand`         | `none`, `all`, list of topics           | `none`    | Rows expanded at first render.                                                                                                                    |
| `multiple`       | `true`, `false`                         | `true`    | When `false`, expanding one row collapses the others.                                                                                              |
| `gapThreshold`   | `auto`, seconds, `false`                | `auto`    | Intervals longer than this are gaps. `auto` is max(0.05 s, 3 × the stream's median interval), the same rule as recon3d's `gapThreshold`.     |
| `rowHeight`      | pixels, 4–400                           | `12`      | Collapsed strip height.                                                                                                                           |
| `expandedHeight` | pixels, 4–400                           | `40`      | Expanded tick lane height.                                                                                                                        |
| `load`           | `engaged`, `eager`, `manual`            | `engaged` | When timestamps are read: once the episode is played, sought or a row expanded; at once; or only for an expanded row.                             |
| `maxMessages`    | positive integer                        | `200000`  | Most timestamps a row holds. A longer stream loads only the visible window once you zoom in far enough.                                          |

```yaml
view: timeline
tracks: []
waterfall:
  topics: ["/cameras/*", "/hands", "/head"]
  labels: { "/hands": hands }
  expand: ["/hands"]
  gapThreshold: auto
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
color scale (`min` must be below `max`). Otherwise, each frame uses its own
valid range. `colormap` accepts `turbo` (default) or `gray`. `columns` (default
3) and `tileAspect` (a number or `"4 / 3"`) arrange the tiles as in `videoStack`.

Click a depth tile to seek, or press and drag horizontally to scrub the
episode. The timestamp follows the drag. A `~` before the frame number
marks a preview while the requested frame loads. Release to settle the
synchronized views at the selected time.

Timestamped depth streams (MCAP) pair exactly like
[frameStack](#framestack)'s cameras, with the same `pair`, `pairTolerance`,
`pairScope`, `pairRates` and `pairHold` options: depth streams of one frame
rate show the frames of one capture instant together, and — with the default
`pairScope: episode` — so do a depth stream and a camera of the same rate in
another view. A depth stream of a slower rate than the cameras (the Quest's
depth beside its 60 fps cameras) shows its latest frame recorded at or before
the camera pair on screen (`pairRates: all`, the default); `pairRates: same`
leaves it on its own last frame at or before the cursor.

```yaml
- view: depthStack
  cameras: [/depth::left, /depth::right]
  pairTolerance: 0.004
```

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
respectively. Use `as: pointcloud` for a frame of packed positions, optionally
with colour, already in the same coordinate system. Object tracks join named
geometry nodes. Set `up` for the data frame. Use `trail` to show motion around
the cursor.

Each pose track shows its last recorded sample at or before the cursor, never a
later one and never a blend of two. When that sample is older than the gap
threshold, the track has no current sample: it is drawn dimmed (or hidden) and
named in a "No current sample" marker, so a hole in the recording reads as a
hole instead of a frozen or jumping pose. Timestamps are used as recorded.

| Option         | Values                       | Default  | Effect                                                                                                                                       |
| -------------- | ---------------------------- | -------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `sampling`     | `hold`, `nearest`            | `hold`   | `hold`: last sample at or before the cursor. `nearest`: the closer neighbour, possibly a future one; never reports gaps (the earlier rule). |
| `gapThreshold` | `auto`, seconds, `false`     | `auto`   | Age after which a held sample counts as a gap. `auto` is max(0.05 s, 3 × the track's median sample interval); `false` never reports gaps.    |
| `gapStyle`     | `ghost`, `hide`              | `ghost`  | Draw a track in a gap dimmed at its last sample, or not at all. Both list it in the marker.                                                 |

### Quest depth and hands

Use one calibrated eye for a single surface. A second eye in the same scene
can double the outline at depth discontinuities. Here the left eye and both
hands share one orbitable view.

```yaml
- view: recon3d
  up: y
  height: 560
  originMarker: none
  gapThreshold: 0.15
  gapStyle: hide
  trail: { behind: 0.8, ahead: 0 }
  tracks:
    - { field: "/depth::left", as: pointcloud }
    - { field: "/hands::left", as: pose3d }
    - { field: "/hands::right", as: pose3d }
    - { field: /head, as: transform3d, marker: headset, axes: true, label: false }
```

Check the recording's field list. Multiplexed inputs use names such as
`/vr/input::hands::left`. A calibrated Quest cloud with tracked hands follows
the wrists until you take control of the camera. The left hand is turquoise
and the right hand is orange. The visor and headband follow the head pose. The blue arrow points forward.

The cloud uses the last frame at or before the cursor, even with nearest
pose sampling. It disappears on missing calibration or missing eye data.
An explicit `gapThreshold` in seconds hides older clouds regardless of
`gapStyle`. For clouds, `auto` allows three nominal frame intervals with a
250 ms minimum. Set it to `false` to disable age filtering.

A `depthStack` can show the same eye alongside the scene. Both views share
decoded depth. Maximize the `recon3d` tile with an explicit
`as: pointcloud` track for faster playback. While it fills the window, hidden
camera and depth tiles in this episode stop requesting display frames. They
resume at the current time when you close the viewer. See the
[MCAP reference](viz-dataset-viz-reference.md)
for projection requirements and limits.

### Origin and track markers

`originMarker` says what the data origin is. Each `transform3d` track that no
geometry claims is drawn with a marker, set per track entry.

| Option         | Values                               | Default | Effect                                                                                                                                                                  |
| -------------- | ------------------------------------ | ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `originMarker` | `auto`, `camera`, `axes`, `none`     | `auto`  | `camera`: the origin is the recording camera (frustum plus axes). `axes`: a world origin, axes only. `none`: nothing. `auto`: `axes` when a track is a viewer (`marker: headset` or `frustum`), else `camera`. |

Per `tracks:` entry (`transform3d` only):

| Key          | Values                                       | Default                                  | Effect                                                                                                                       |
| ------------ | -------------------------------------------- | ---------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `marker`     | `auto`, `headset`, `frustum`, `axes`, `none` | `auto`                                   | `headset`: a visor, headband and forward arrow. `frustum`: the pyramid alone. `axes`: the RGB triad. `auto`: what the reader declares, else `axes`. |
| `label`      | text or `false`                              | the field label on `headset` / `frustum` | Text drawn above the marker; `false` hides it.                                                                               |
| `forward`    | `-z`, `+z`, `-x`, `+x`, `-y`, `+y`           | `-z`                                     | The local axis a `headset` / `frustum` faces. `-z` is the WebXR / OpenGL view axis; an OpenCV camera faces `+z`.            |
| `axes`       | `true`, `false`                              | `true` only for `marker: axes`           | Also draw the RGB debug triad.                                                                                               |
| `markerSize` | metres > 0                                   | `0.2`                                    | Scales the headset or sets the depth of a frustum.                                                                      |

Use `marker: headset` on any unbound `transform3d` track that records a
head pose. Replace `/rig/hmd` with your field name. This works without a depth
stream or a device-specific reader.

```yaml
- view: recon3d
  tracks:
    - { field: /rig/hmd, as: transform3d, marker: headset, forward: "-z", label: false }
```

The arrow follows the device's forward axis. A head pose alone cannot tell
you eye gaze or a calibrated field of view. Set `axes: true` to inspect the
local coordinate frame, or `marker: frustum` for a camera pyramid. The arrow,
grid and generated depth colors follow the app theme. Recorded RGB stays
unchanged.

`marker: auto` uses what the reader states about the payload, never a topic
name. The Quest decoder marks the `HEAD_MOVE` stream (`/head`,
`/vr/input::head`) as a head, so it draws as a labeled headset and, with
`originMarker` unset, the floor origin shows axes instead of a camera. A view
without a viewer track renders as before: an unset `originMarker` still draws
the camera frustum, and tracks still draw triads. An explicit `originMarker`
is always used as written.

```yaml
- view: recon3d
  up: y
  tracks:
    - { field: "/head", as: transform3d }          # headset by default (Quest head stream)
    - { field: "/hands::left", as: pose3d }
    - { field: "/hands::right", as: pose3d }
    - { field: "/rig/camera", as: transform3d, marker: frustum, forward: "+z", label: wrist cam }
```

`auto` gives 50 ms on Quest 3 pose streams (about 74 Hz), the threshold their
gap reports use, and scales for slower streams (300 ms at 10 Hz) so regular
sampling never reads as a gap. A track with a single sample, such as a static
transform, is held without going stale.

A gap is reported only where the data is known to be loaded. While a seek or
the background fill has not yet delivered the time between the held sample and
the cursor, the track is loading, not in a gap: it keeps its held sample at
full opacity and is not named in the marker. Once that span has landed, a hole
in it is a gap as above.

```yaml
- view: recon3d
  tracks:
    - { field: "/hands::left", as: pose3d }
  gapThreshold: 0.1   # seconds
  gapStyle: hide
```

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

Choose `view: fields` to show the inventory expanded. Select its heading to
collapse it. Set `defaultOpen: false` to start with just the heading and field
count. Use `title` to rename the heading. Closing and reopening the panel
preserves your search and expanded rows.

```yaml file=".dreamrc.yaml"
version: 1
storage: { driver: hf, repo: live9080/dreamlake-lerobot-annotated }
dataset: { format: lerobot, episodes: auto }
views:
  - view: fields
```

### Recording topics

An MCAP detail player automatically adds a closed **Fields** panel below the
other views when the layout omits `fields`. Each topic groups the streams
that share its address before the first `::`. Expand **/controllers** below
to see both streams, or search for `right` to narrow the list. A shared
message count appears once on the collapsed topic.

```tsx file="FieldsDisclosureSpec.tsx"

// Sample catalog only. For a recording, use the result of episode.fields().
const fields: CatalogField[] = [
  {
    ref: '/cameras/left',
    label: 'Left RGB',
    kind: 'video',
    meta: { schema: 'foxglove.CompressedVideo', encoding: 'protobuf', count: 759, fps: 53.4 },
  },
  ...['left', 'right'].map((side) => ({
    ref: `/controllers::${side}`,
    kind: 'tensor',
    meta: {
      encoding: 'msgpack',
      questStream: 'controller',
      count: 885,
      fps: 62.3,
      dims: ['position.x', 'position.y', 'position.z', 'quaternion.x', 'quaternion.y', 'quaternion.z', 'quaternion.w'],
    },
  })),
]

export function FieldsDisclosureSpec() {
  return <FieldsDisclosure fields={fields} defaultOpen />
}
```

Search matches addresses, names, types and dimension names. Expand a field to
copy its exact address and inspect its schema, encoding, dimensions and any
unsupported reason. The inventory uses the loaded catalog and reads no live values.

In React, import `FieldsDisclosure` or `FieldsExplorer` from
`@dreamlake/viz/dataset-viz` and pass the array returned by `episode.fields()`
as `fields`. `FieldsDisclosure` starts closed unless you pass `defaultOpen`.
Use `FieldsExplorer` when your page already provides a heading and toggle.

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

Use the file pane to find scenes. See the
[episode browsing guide](viz-dataset-viz-spec.md#browse-episodes)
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

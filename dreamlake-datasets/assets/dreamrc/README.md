# `.dashrc` examples

Complete files to copy to a dataset root. None carries a `storage:` block —
the app injects the location; add one only while validating a draft locally
(`validate` action). Every key: `reference/viz-dataset-viz-spec.md`.

| file | use |
|---|---|
| `fields.dashrc` | first drop-in: the `fields` view prints what the dataset holds (set `format`) |
| `lerobot.dashrc` | LeRobot export: camera wall with 2D keypoint overlay, state chart, subtask timeline |
| `sim-mujoco.dashrc` | sim-playback dataset with `episode.json.sim: "mujoco"` |
| `sim-urdf.dashrc` | sim-playback dataset with `episode.json.sim: "urdf"` |

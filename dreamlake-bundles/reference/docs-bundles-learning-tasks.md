<!-- generated from https://docs.dreamlake.ai/bundles/learning-tasks.md at 0.1.300 3bd3f6764; do not edit -->

# Bundle a learning task

A task owns its observations, actions, rewards, and reset logic. Start with a
model and calibration you can load in the target simulator, then connect
them to the task.

## Use a bundled model in your task

Start by [adding the model](docs-bundles-use.md) and opening the file the CLI reports.
In mjlab, use its MJCF when you build the task’s scene. In Isaac Lab, use
a model entry in a format your scene supports. Check that the model’s
joint names and sensor frames match what your task expects.

## Package a task and register it explicitly

Keep the task project, its lockfile, and native launch code in the bundle. The directories below are an illustrative task layout.

```text
tabletop/
├── objects/block/
├── sensors/overhead/calibration.json
├── backends/register_mjlab.py
├── tasks/pick-block/
│   ├── pick_block/
│   │   ├── __init__.py
│   │   ├── env_cfgs.py
│   │   ├── rl_cfg.py
│   │   └── mdp/
│   ├── pyproject.toml
│   └── uv.lock
└── bundles.json                     # Declares the task, backends, and component refs
```

The task declares its supported backend and common dependencies. The backend entry in `bundles.json` points to a Python file and names the physics and render components. Multiple tasks can use the same backend. Keep measured camera intrinsics and the mount-relative transform with the reusable sensor. The task chooses how to read that sensor.

The consuming app calls the backend’s registration function before looking
up the task. For example, an mjlab backend can expose a function like this.

```python file="backends/register_mjlab.py"
def register_tasks(task_id, env_cfg, play_env_cfg, rl_cfg):
    from mjlab.tasks.registry import register_mjlab_task

    register_mjlab_task(task_id, env_cfg, play_env_cfg, rl_cfg)
```

From a separate consumer project, add your published task and run its
declared installer. This example uses an illustrative ref.

```bash
ref='your-team/tabletop@v1.0.0#pick-block:mjlab'
dl bundle add "$ref"
dl bundle install "$ref"
```

Open the task directory that `add` reports. Import the backend, call its registration function with your task configs, and launch through mjlab. Run one reset and one step before training. Check the observation and action shapes, control rate, and sensor frames.

See [Python backends](docs-bundles-reference.md#python-backends) for the manifest.

<!-- generated from https://docs.dreamlake.ai/bundles/develop.md at 0.1.385 ac4a1d5a3; do not edit -->

# Python bundles

A Python Bundle can carry the model files and the code that loads them.
This lets you release a camera calibration with the Python package that
interprets it.

**Downloading and installing are separate steps.** DreamLake restores the
files in your project. Your Python environment determines which package
you import. [Check what runs during installation](docs-bundles-security.md)

## What gets installed?

`dl bundle init ./hand --python` creates a Python project with `pyproject.toml`
and a package under `hand/src/`. Create your consumer directory beside `hand/`.

To record a dependency in a uv project, run **one** of these commands from
the consumer directory. Use the actual package path or wheel filename.

| What you need | Command |
| --- | --- |
| Edit a sibling Python package and see changes immediately | `uv add --editable ../hand` |
| Use a wheel from a downloaded release | `uv add ../../bundles/lab/hand/v1/dist/hand-0.1.0-py3-none-any.whl` |

Commit the consumer’s `pyproject.toml` and `uv.lock` alongside the bundle
manifests and root `bundles.lock.json`. On a fresh checkout, run
`dl bundle sync --locked` to restore the bundle files, then `uv sync --locked`
in the consumer project. The recorded path must exist when uv runs.
Verify the import with `uv run --locked python -c "import hand; print(hand.__file__)"`.

## Install the source into your Python project

To try a source checkout, clone [bundle-example](https://github.com/dreamlake-ai/bundle-example) beside your consumer project. Run this command from the consumer’s Python environment. This leaves `pyproject.toml` and `uv.lock` unchanged.

```bash
uv pip install -e '../bundle-example[mujoco]'
```

```python file="my_project/scene_setup.py"
from bundle_example import load_model

model = load_model()
```

## Build and install hooks

| Hook | When it runs | What it prepares |
| --- | --- | --- |
| `build.preBuild` | On explicit `dl bundle build`, before uv builds the wheel | Author-side build inputs. Generate an MJCF here if the wheel needs it. |
| `install.preInstall` | On explicit `dl bundle install <ref>`, before `install.command` | Files or setup the consumer's declared install command needs. |

Hooks are argument arrays. A failing hook stops its sequence. The author
build uses the Python backend declared in `pyproject.toml`.

## Build a wheel for the release

From the Python Bundle’s source directory, build the wheel.

```bash
dl bundle build . --output dist/wheels
```

Stage the bundle manifest and payload files alongside the wheel before
[publishing](docs-bundles-publish.md#check-and-publish). On CLI versions earlier
than 0.158.0, run asset preparation and `uv build --wheel` separately.

## Test a local bundle without changing the lock

An editable install controls Python imports. Use a bundle link when your app
also opens assets through its downloaded bundle path.

Try this in a fresh project directory. You can change a local copy of
the towel scene and test it through the path your Python code already
uses.

```bash
ref='fortyfive/usd-laundry-examples@1#pile-a'
dl bundle pull "$ref" -o ../local-pile
dl bundle add "$ref"
dl bundle link "$ref" ../local-pile
dl bundle sync
```

Open the model or run your task against the local tree. The tracked pin stays
the same. When you finish, run `dl bundle unlink "$ref"` to restore the
published files. The [publishing guide](docs-bundles-publish.md#prepare-an-existing-project)
covers reviewing and releasing the candidate.

## Bundle a learning task

A task defines how to reset the environment, how to interpret actions,
and how to compute observations and rewards. The backend connects that
task to a simulator. You can use the same model in several tasks.

### Use a bundled model in your task

Start by [adding the model](docs-bundles-use.md) and opening the file the CLI reports.
In mjlab, use its MJCF when you build the task’s scene. In Isaac Lab, use
a model entry in a format your scene supports. Check that the model’s
joint names and sensor frames match what your task expects.

### Package a task and register it explicitly

Keep the task project, its lockfile, and launch code together. This example uses mjlab.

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

From a separate project, add your published task. Replace the example ref with your own.
Review the installer before you run it.

```bash
ref='your-team/tabletop@v1.0.0#pick-block:mjlab'
dl bundle add "$ref"
dl bundle install "$ref"
```

Open the task directory that `add` reports. Import the backend, call its registration function with your task configs, and launch through mjlab. Run one reset and one step before training. Check the observation and action shapes, control rate, and sensor frames.

See [Python backends](docs-bundles-reference.md#python-backends) for the manifest.

<a id="read-a-released-task-through-the-harbor-package-api"></a>

For an evaluation task, you can [publish a Harbor benchmark](https://docs.dreamlake.ai/harbor#publish-a-test-and-benchmark)
or [read the release with the Harbor SDK](https://docs.dreamlake.ai/harbor#read-a-released-task-through-the-harbor-package-api).

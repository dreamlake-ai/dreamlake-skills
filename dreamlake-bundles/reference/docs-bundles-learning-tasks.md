<!-- generated from https://docs.dreamlake.ai/bundles/learning-tasks.md at 0.1.337 f7b990616; do not edit -->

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

See the [Harbor user guide](https://docs.dreamlake.ai/harbor) to publish a benchmark that pins the task, run it on a compatible worker and read its verified result.

## Read a released task through the Harbor package API

A namespace can distribute a single-step task by publishing a semantic release of a bundle named `harbor-registry-<task-name>`. The bundle carries `harbor/manifest.json`, the deterministic native Harbor task archive at `harbor/task.tar.gz`, and a numbered dependency on the source task. The manifest contains the task configuration, instructions, Harbor package content hash and per-file SHA-256 hashes. The bundle continues to use BLAKE3 for its own dependency closure.

Point Harbor SDK 0.10.0 at `https://api.dreamlake.ai/harbor`. The following read uses the signed-in DreamLake CLI profile with permission to access the example. The SDK sends its pinned API-version header.

```python
import subprocess
from harbor_client import HarborAPIClient

token = subprocess.check_output(["dl", "auth", "token"], text=True).strip()
with HarborAPIClient(token=token, base_url="https://api.dreamlake.ai/harbor") as api:
    release = api.packages.get_version("fortyfive", "harbor-offline-ledger", "1.0.0")
    manifest = api.packages.get_version_manifest("fortyfive", "harbor-offline-ledger", release.version)
    download = api.packages.download_archive(release.id)
    print(release.content_hash, len(manifest.files), download.size_bytes)
```

The three read operations resolve an exact semantic release, read its manifest and issue a five-minute GET grant. Access to the distribution bundle is checked again for each grant. Registry resolution uses the version of the compatibility bundle carrying the task. Use the native bundle release command to publish a new distribution. [Runnable offline ledger](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/main/harbor/upstream)

The package SDK can also page through registered versions and task files. Each page returns a forward and backward cursor. Use an exact release for stable replay. The `latest` reference selects the highest stable release, and `sha256:<digest>` resolves its native task content hash. To preserve older digest lookups when publishing a newer distribution, include the previous release tag as UTF-8 text at `harbor/digests/<64-character-hex-digest>`. The server verifies the digest against the selected release before returning it.

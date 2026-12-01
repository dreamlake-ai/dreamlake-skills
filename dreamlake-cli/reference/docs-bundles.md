<!-- generated from https://docs.dreamlake.ai/bundles.md at 0.1.262 78397c67; do not edit -->

# Managing environment assets with bundles

## Add an entry to your project

From your project root, add the entry you want. Copy its ref from the Bundle Registry or get it with `dl bundle entries`. Replace `your-namespace` with a namespace you can read.

```bash
NS=your-namespace
dl bundle add "$NS/workcell@1#bench"
```

```text
project/
├── bundles.json                        # The entries your project uses
├── bundles.lock.json                   # Resolved versions and hashes
└── bundles/
    └── your-namespace/workcell/v1/bench/
        ├── bundle.json
        ├── entries/
        │   ├── bench.json
        │   └── arm.json
        ├── robots/arm/
        └── scenes/bench/
```

`add` records the dependency, locks it, and downloads the selected entry with its dependencies. Open the scene at the path the command reports. The tree shows a scene that depends on an arm. The CLI keeps their authored paths so their includes can resolve.

Commit `bundles.json` and `bundles.lock.json`. Ignore the downloaded directory in Git. The consumer manifest can set `directory` to change the default `bundles/` path.

### Read an entry ref

```text
your-team / tabletop @ v1.0.0 # pick-block : mjlab
namespace   bundle      release    entry       backend
```

Write the ref without spaces, as in `your-team/tabletop@v1.0.0#pick-block:mjlab`. A release can be a snapshot number such as `@1` or a published release tag. The backend suffix selects how a task runs. Quote refs that contain `#`.

### Restore a checkout

```bash
dl bundle sync
```

Run this from a fresh checkout or in CI. Sync restores the saved pins. It reports an error if the project manifest needs a lock change.

<a id="add-an-existing-bundle-to-a-workspace"></a>
<a id="refs-and-the-lock-file"></a>
<a id="lock"></a>
<a id="delivery-by-prefix"></a>
<a id="pull"></a>

### Upgrade an entry

```bash
dl bundle update "$NS/workcell@2#bench"
dl bundle update "$NS/workcell#bench" --latest
dl bundle update "$NS/workcell#bench" --stable
```

Choose one command. An exact version selects that release. `--latest` follows the latest alias. `--stable` selects the highest stable semantic release. The lockfile stores the resolved snapshot. Review the manifest and lockfile diff, test the new entry, then commit both files. Use the optional [Git diff driver](https://cli.dreamlake.ai/bundles/lifecycle#review-lockfile-changes-in-git) to show the changed pins. To roll back, revert those files and sync again.

| Command | Use it to | Result |
| --- | --- | --- |
| `dl bundle add` | Start using an entry | Record the dependency, lock it, and get its files. |
| `dl bundle sync` | Set up a checkout | Restore the exact versions in the lockfile. |
| `dl bundle update` | Change a dependency's release | Resolve and lock the selected entry again. |
| `dl bundle install` | Prepare a task to run | Run its declared local install steps. |
| `dl bundle pull` | Download files to an explicit directory | Materialize the requested entry or full bundle. |
| `dl bundle init` | Start authoring | Create a bundle workspace. |

<a id="bundle-and-entry"></a>
<a id="a-bundle-is-a-unit-of-release"></a>

## Keep assets and tasks in a bundle

A bundle releases related entries together. An entry names one model, scene, task, or reusable component. Keep entries in separate bundles when their owners release them independently. For example, a workcell scene can pin a published arm. It keeps using that exact arm until its owner changes the pin.

Commit the editable sources you author. Keep downloaded dependencies, virtual environments, and generated runs out of Git. If the repo authors and consumes bundles, use different directories for those two jobs.

## Author a bundle

Run `dl bundle init workcell --namespace "$NS"` in your authoring project. It scaffolds `bundles/workcell/` by default. Run the authoring example in a separate workspace from the consumer example. Give each entry its own path.

```text
bundles/workcell/
  bundle.json
  entries/
    arm.json
    bench.json
  robots/arm/sim/arm.xml
  scenes/bench/sim/bench.xml
```

<a id="manifests-are-json"></a>
<a id="manifests"></a>
<a id="uses-prefixes"></a>

### Declare the files and dependencies

Put one JSON manifest for each entry in `entries/`. Set `uses` to the
directories that contain its files, such as meshes and textures. Set `model`
to the model file that the simulator loads.

**`bundle.json`**

```json
{"title": "Sample workcell"}
```

**`entries/arm.json`**

```json
{
  "kind": "robot",
  "model": "robots/arm/sim/arm.xml",
  "uses": ["robots/arm/sim/"]
}
```

**`entries/bench.json`**

```json
{
  "kind": "scene",
  "model": "scenes/bench/sim/bench.xml",
  "uses": ["scenes/bench/sim/"],
  "deps": {"#arm": {}}
}
```

<a id="compose-with-bundle-entries"></a>
<a id="use-an-entry-in-a-scene-stack"></a>

### Compose the scene

A reference in `deps` tells the CLI which files to get. The scene tells the
simulator how to use them. Save this small model in `robots/arm/sim/arm.xml`.

```xml
<mujoco model="arm">
  <worldbody>
    <body name="arm" pos="0 0 .15">
      <joint name="shoulder" type="hinge" axis="0 1 0"/>
      <geom name="link" type="capsule" fromto="0 0 0 0 0 .35" size=".035"/>
    </body>
  </worldbody>
</mujoco>
```

Save the scene in `scenes/bench/sim/bench.xml`. The include joins the robot
model and the scene floor.

```xml
<mujoco model="bench">
  <include file="../../../robots/arm/sim/arm.xml"/>
  <worldbody>
    <geom name="floor" type="plane" size="1 1 .1"/>
  </worldbody>
</mujoco>
```

A reference that starts with `#` uses an entry in the same bundle version.
The CLI puts the files in the same download tree. Keep distinct paths for
each entry. The CLI preserves those paths.

To get an arm from a different bundle, change `refs` to a pinned reference
such as `lab/arms@4#arm`. The CLI puts those files under
`.dreamlake/refs/lab/arms@4/` in the download. Update the scene or assembly
script to use that location. For a DreamLake scene stack, use a
[scene layer](https://docs.dreamlake.ai/scenes/layers) with a pinned source
such as `bundle:lab/arms@4#arm`. Set the layer operation and pose as needed.

<a id="push-and-inspect"></a>
<a id="push"></a>
<a id="check-declarations"></a>

### Check and publish

Check the arm entry in the authoring directory. Load the scene with MuJoCo
to test the include. Use a Python environment that has `mujoco` installed.

```bash
dl bundle check './bundles/workcell#arm'
python -c 'import mujoco; mujoco.MjModel.from_xml_path("bundles/workcell/scenes/bench/sim/bench.xml")'
```

Look at the changes that the push will make. Publish when the tests and the
dry run pass.

```bash
dl bundle push bundles/workcell --namespace "$NS" --name workcell --dry-run
dl bundle push bundles/workcell --namespace "$NS" --name workcell --release v1.0.0 -m 'Add bench scene'
```

The release tag is immutable. After the push, run `dl bundle versions "$NS/workcell"`. Use the version
that the CLI returns when you update your project.

<a id="versions"></a>
<a id="displayed-version"></a>

## Bundle a learning task

Keep the task project, its lockfile, and native launch code in the bundle. The directories below are an illustrative task layout.

```text
tabletop/
├── bundle.json                     # Lists backend entries and component refs
├── entries/pick-block.json
├── objects/block/
├── sensors/overhead/calibration.json
├── backends/mjlab.py
└── tasks/pick-block/
    ├── pyproject.toml
    ├── uv.lock
    └── pick_block/
        ├── __init__.py
        ├── env_cfgs.py
        ├── rl_cfg.py
        └── mdp/
```

The task declares its supported backend and common dependencies. The backend entry in `bundle.json` points to a Python file and names the physics and render components. Multiple tasks can use the same backend. Keep measured camera intrinsics and the mount-relative transform with the reusable sensor. The task chooses how to read that sensor.

```bash
dl bundle add "$NS/tabletop@v1.0.0#pick-block:mjlab"
dl bundle install "$NS/tabletop@v1.0.0#pick-block:mjlab"
```

Open the task directory that `add` reports. Follow the entry's native launch command. For example, an mjlab integration can register `Tabletop-PickBlock-v0` and launch it through mjlab's training command. Test one reset and step before training. Syncing a project downloads files. Use the explicit install command to run the local installation steps.

See [Python backends](https://docs.dreamlake.ai/bundles/reference#python-backends) for the manifest.

## Publish an update

Pull the full current version into a new authoring directory. A full copy
keeps the other entries in the next release.

```bash
dl bundle pull "$NS/workcell@1" -o bundle-authoring/workcell-next
```

Edit the source files. Check the changed entries. Check the latest version
with `dl bundle versions`. If it changed, pull the latest version and apply
your edits to it. Run a dry-run push. Publish with a message that describes
the change. The earlier version stays available.

Upgrade the entry from your consumer project. Run the same test against the new version, then commit the updated manifest and lockfile.

```bash
dl bundle update "$NS/workcell@2#bench"
```

<a id="browse-in-the-app"></a>
<a id="search-in-one-bundle"></a>
<a id="built-in-agent"></a>
<a id="find-simulation-assets"></a>
<a id="refer-to-a-bundle-in-memos-and-chats"></a>

## More information

- [Find and share bundle assets](https://docs.dreamlake.ai/bundles/find-assets) in the app, Memos, and Chats.
- [Bundle reference](https://docs.dreamlake.ai/bundles/reference) for manifests, env-set generators, hashes, and API details.
- [Bundle CLI reference](https://cli.dreamlake.ai/bundles/reference) for command flags.
- [Migrate to bundles](https://docs.dreamlake.ai/bundles/migration) to bring existing libraries and scenes into a bundle.

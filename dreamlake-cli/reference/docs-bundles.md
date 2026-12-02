<!-- generated from https://docs.dreamlake.ai/bundles.md at 0.1.267 e49ddc63; do not edit -->

# Bundles

If you build robot simulations or train policies, you’ll often want to reuse the same setup in another project. Say you share a workcell scene with a teammate. They need the robot model, meshes, and camera calibration that go with it. A bundle gives you one versioned release to share.

<a id="bundle-and-entry"></a>
<a id="a-bundle-is-a-unit-of-release"></a>

You can add just the part you need. A bundle gives each model, scene, or task a name called an **entry**. Add the workcell scene and DreamLake downloads the scene and its dependencies, keeps their file paths intact, and saves the exact versions in a lockfile. Your teammate can use that lockfile to get the same setup.

- [Use an existing bundle](#add-an-entry-to-your-project) in your project.
- [Follow the bundle lifecycle](#bundle-lifecycle) from source checkout to installed release.
- [Author a bundle](#author-a-bundle) so others can use your assets or tasks.

Use bundles for new work, including when you want to share a complete scene.
A scene can be one entry, and the robots and objects it uses can be entries
too. If you already published to the standalone Scene or Library tools,
you can [import that work into a bundle](https://docs.dreamlake.ai/bundles/migration).

## Add an entry to your project

Copy the entry ref from the Bundle Registry or find it with `dl bundle entries`. Run `add` from your project root. In this example, replace `your-namespace` with a namespace you can read.

```bash
NS=your-namespace
dl bundle add "$NS/workcell@1#bench"
```

```text
project/
├── bundles/
│   └── your-namespace/workcell/v1/bench/
│       ├── robots/arm/
│       ├── scenes/bench/
│       ├── entries/
│       │   ├── bench.json
│       │   └── arm.json
│       └── bundle.json
├── bundles.json                        # The entries your project uses
└── bundles.lock.json                   # Resolved versions and hashes
```

`add` records the dependency, locks it, and downloads the selected entry with its dependencies. Open the scene at the path the command reports. Here, the bench scene brings its arm model with it.

Commit `bundles.json` and `bundles.lock.json`. Ignore the downloaded directory in Git. The consumer manifest can set `directory` to change the default `bundles/` path.

### Read an entry ref

```text
your-team/tabletop@v1.0.0#pick-block:mjlab
└───────┘ └──────┘ └────┘ └────────┘ └───┘
Namespace Bundle  Release Entry      Backend
```

A release can be a snapshot number such as `@1` or a published release tag. The backend suffix selects how a task runs. Quote refs that contain `#`.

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

## Bundle lifecycle

| Phase | Sequence | What runs |
| --- | --- | --- |
| Develop from source | Prepare assets → `uv pip install -e <checkout>` → import | Python imports from your checkout. The bundle lock stays pinned. |
| Build and publish | Prepare assets → `uv build --wheel` → stage the wheel and bundle files → `dl bundle push <payload>` | uv invokes the build backend in `pyproject.toml`. DreamLake publishes the staged files. |
| Add or restore a release | `dl bundle add <ref>` on first use → `dl bundle sync` in a fresh checkout | Add records the pin and gets the files. Sync restores the lock. Both leave installation to an explicit step. |
| Install and use | `uv pip install <wheel>` or `dl bundle install <ref>` → import → explicitly register tasks when needed | If the entry declares an installer, DreamLake verifies the downloaded files and runs its commands in `install.directory`. |

**Choose the hook by when it runs.** Generate release assets before building
the wheel. For example, Dyna generates the calibrated MJCF before packaging
so consumers get a ready-to-use model. For a declared consumer installer, use
`install.preInstall` when `install.command` needs a local preparation step.
A failed step stops the install.

<a id="keep-assets-and-tasks-in-a-bundle"></a>

## Author a bundle

Release entries together when they change together. If another team releases the arm independently, keep it in its own bundle and pin the arm release in the workcell scene.

Commit the editable sources you author. Keep downloaded dependencies, virtual environments, and generated runs out of Git. If the repo authors and consumes bundles, use different directories for those two jobs.

Run `dl bundle init workcell --namespace "$NS"` in your authoring project. It scaffolds `bundles/workcell/` by default. Run the authoring example in a separate workspace from the consumer example. Give each entry its own path.

```text
bundles/workcell/
  robots/arm/sim/arm.xml
  scenes/bench/sim/bench.xml
  bundle.json
```

<a id="manifests-are-json"></a>
<a id="manifests"></a>
<a id="uses-prefixes"></a>

### Declare the files and dependencies

Put entry definitions in the `entries` map of `bundle.json`, keyed by slug.
If a script generates the whole catalog, have it write that same map.
Use separate `entries/<slug>.json` files when definitions are generated or
reviewed one at a time. Define each slug once.

The authoring workspace is the directory that contains `bundle.json`.
It can be the Git repo root or a subdirectory. If you build a release
candidate elsewhere, pass that output directory to `dl bundle push`.

Set `model` to the file the simulator loads and `uses` to the files or
directories the entry needs.

```json
{
  "title": "Sample workcell",
  "entries": {
    "arm": {
      "kind": "robot",
      "model": "robots/arm/sim/arm.xml",
      "uses": ["robots/arm/sim/"]
    },
    "bench": {
      "kind": "scene",
      "model": "scenes/bench/sim/bench.xml",
      "uses": ["scenes/bench/sim/"],
      "deps": {"#arm": {}}
    }
  }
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
├── objects/block/
├── sensors/overhead/calibration.json
├── backends/mjlab.py
├── tasks/pick-block/
│   ├── pick_block/
│   │   ├── __init__.py
│   │   ├── env_cfgs.py
│   │   ├── rl_cfg.py
│   │   └── mdp/
│   ├── pyproject.toml
│   └── uv.lock
├── entries/pick-block.json
└── bundle.json                     # Lists backend entries and component refs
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

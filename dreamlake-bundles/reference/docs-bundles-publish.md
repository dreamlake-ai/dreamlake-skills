<!-- generated from https://docs.dreamlake.ai/bundles/publish.md at 0.1.472 bb8f1b056; do not edit -->

# Authoring and releases

A **snapshot** captures the files and entries you publish together.
A **release** gives a tested snapshot a permanent name, such as `v1.0.0`.
You can keep testing new snapshots while your teammates use the same release.

<a id="build-and-publish-calibrated-taku-dvt"></a>
<a id="build-a-publishable-payload"></a>

## Set up the authoring workspace

An authoring workspace is a directory with a `bundles.json` manifest.
Start with one robot and one scene. The robot can load on its own.
The scene depends on the robot.

From your authoring project, set `NS` to a namespace where you can publish.

```bash
NS=your-namespace
dl bundle init workcell --namespace "$NS"
```

The CLI creates `bundles/workcell/`. Create the model directories shown
below. All paths in the manifest start at `bundles/workcell/`.

```text
bundles/workcell/
  robots/arm/sim/arm.xml
  scenes/bench/sim/bench.xml
  README.md
  bundles.json
```

### Declare the files and dependencies

Set `model` to the file the simulator opens. Use `uses` to select files
relative to the Bundle root. Use `deps` to include other entries.
Save this manifest in `bundles/workcell/bundles.json`.

```json file="bundles.json"
{
  "title": "Sample workcell",
  "name": "workcell",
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
      "deps": { "#arm": {} }
    }
  }
}
```

### Group exports with their source

When you publish several formats of the same robot, choose one entry as
the source. Add `derivedFrom` to each export. The gallery shows one stack
for the robot. Expand the stack to choose a format, or open the source
directly.

For example, add these entries beside `arm` after exporting the two files.

```json
{
  "arm-usd": {
    "kind": "robot",
    "derivedFrom": "#arm",
    "model": "robots/arm/usd/arm.usda",
    "uses": ["robots/arm/usd/"]
  },
  "arm-web": {
    "kind": "robot",
    "derivedFrom": "#arm",
    "model": "robots/arm/web/arm.glb",
    "uses": ["robots/arm/web/"]
  }
}
```

Pulling `#arm-web` downloads the web files. Use `deps` only if the
viewer also needs files from another entry. Keep `#arm` in the same
snapshot and point both exports directly to it.
[Entry fields](docs-bundles-reference.md#common-fields)

### Compose the scene

A reference in `deps` tells the CLI which files to get. The scene tells the
simulator how to use them. Save this small model in `robots/arm/sim/arm.xml`.

```xml file="robots/arm/sim/arm.xml"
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

```xml file="scenes/bench/sim/bench.xml"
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

To get an arm from a different bundle, change the key in `deps` to a pinned reference
such as `lab/arms@4#arm`. The CLI puts those files under
`.dreamlake/refs/lab/arms@4/` in the download. Update the scene or assembly
script to use that location. For a DreamLake scene stack, use a
[scene layer](https://docs.dreamlake.ai/scenes/layers) with a pinned source
such as `bundle:lab/arms@4#arm`. Set the layer operation and pose as needed.

For USD references and saved states, see [Asset reuse and composition](docs-bundles-cookbook.md).
For generated catalogs, [split large manifests](docs-bundles-reference.md#manifest-format)
into `entries/<slug>.json` files. Define each slug once.

## Check and publish

Return to the directory that contains `bundles/`. Add a README that
describes your scene and names the entry to open. For this new example,
use the following commands with `mujoco` installed in your Python environment.
The last command loads the bench from the files a reader will receive.

```bash
printf '%s\n' '# Sample workcell' 'Open #bench for the arm and floor.' > bundles/workcell/README.md
dl bundle fmt bundles/workcell
dl bundle check './bundles/workcell#arm'
dl bundle check './bundles/workcell#bench' -- python -c 'import mujoco, os; mujoco.MjModel.from_xml_path(os.environ["DREAMLAKE_BUNDLE_MODEL"])'
```

Preview the upload with `--dry-run`. Check the namespace and files before you publish.

```bash
dl bundle push bundles/workcell --namespace "$NS" --name workcell --release v1.0.0 --dry-run
```

If the preview contains the expected files, publish the snapshot and its tag.

```bash
dl bundle push bundles/workcell --namespace "$NS" --name workcell --release v1.0.0 -m 'Add bench scene'
```

The release tag is immutable. After the push, run `dl bundle versions "$NS/workcell"`. Use the version
that the CLI returns when you [update your project](docs-bundles-use.md#change-a-pin).

## Release an exact snapshot

A push assigns a permanent snapshot number. Each snapshot after the first points
to the previous snapshot. Publish a semantic release when that snapshot is ready
to share. The release tag and its optional parent release are fixed after publication.

If you pushed without a tag, release the tested snapshot separately. Skip the first command if `v1.0.0` already exists. The next two releases both use it as their parent.

```bash
dl bundle release "$NS/workcell@1" v1.0.0
dl bundle release "$NS/workcell@2" v1.1.0 --parent v1.0.0
dl bundle release "$NS/workcell@3" v1.0.1 --parent v1.0.0
dl bundle releases "$NS/workcell"
```

Both releases name `v1.0.0` as their parent. Snapshot `@3` still has snapshot
`@2` as its parent. Use `dl bundle versions "$NS/workcell" --json` to see
snapshot parents and root hashes. Use `dl bundle releases "$NS/workcell" --json`
to see release parents.

`--parent` accepts a published SemVer tag from the same bundle. Its snapshot
must be the same as or earlier than the snapshot to release. Omit it for a
release without a parent. Existing tags without recorded parents show an empty
parent. Repeat the same release command to retry after an interrupted response.

<a id="displayed-version"></a>

## Update entries in a shared bundle

First run `dl bundle versions "$NS/workcell"`. Use the current snapshot
as your base. In this example it’s `7`. Replace that number with yours.

**Publish only your entries.** Stage their files in `dist/workcell/`.
Check the proposed changes against the base you reviewed.

```bash
base=7
dl bundle push dist/workcell --namespace "$NS" --name workcell --partial --base "$base" --release v1.2.0 --dry-run
```

If the changes look right, repeat the command without `--dry-run` and
keep the same `--base`. A partial push preserves untouched entries and
rejects changes that would alter their effective hashes.

### Publish from a full checkout

To edit the full Bundle instead, set `base` to the current snapshot
as above. Pull it into a new directory.

```bash
dl bundle pull "$NS/workcell@$base" -o bundle-authoring/workcell-next
```

A new project uses `bundles.json`. A pull writes `bundle.json`. The
CLI accepts either manifest for authoring. Keep one at the root.

Edit the source files. Check the changed entries. Check the latest version
with `dl bundle versions`. If it changed, pull the latest version and apply
your edits to it. Run a dry-run push. Publish with a message that describes
the change. The earlier version stays available.

If you ship Python code, [build and test the local package](docs-bundles-develop.md)
before publishing its wheel.

## Licensing and attribution

Before publishing a remix, check the terms for the files you carry over.
Code, meshes, textures, and datasets can have different terms. Keep the
applicable license and notice files with the payload. In the README, credit
the upstream authors, link to the exact release, and describe your changes.
If permission to redistribute is unclear, get it before publishing.

To ship the applicable texts with a single entry, see
[Share license files](docs-bundles-cookbook.md#share-license-files).

Use the upstream source when available. Work in a separate authoring
checkout and use [a local link](docs-bundles-develop.md#test-a-local-bundle-without-changing-the-lock)
to test. The bundle CLI supports this manual workflow today.

## Prepare an existing project

Commit editable sources. Keep downloaded dependencies, virtual environments,
and generated runs out of the release. For a Python example, build the
[example project](https://github.com/dreamlake-ai/bundle-example) with
`./scripts/build_bundle.sh`. Preview it with `dl bundle push dist/bundle-example --namespace "$NS" --dry-run`.

### Flatten an asset zoo into the bundle root

Lift the category directories out of `asset_zoo/` when you stage the payload.
Keep each asset's subtree so meshes, textures, and layers stay together.

```text
source/                              dist/workcell/
└── asset_zoo/                       ├── robots/
    ├── robots/arm/arm.usda           │   └── arm/arm.usda
    ├── entities/bin/bin.usda         ├── entities/
    ├── scenes/bench/bench.usda       │   └── bin/bin.usda
    └── layers/materials.usda         ├── scenes/
                                     │   └── bench/bench.usda
                                     ├── layers/materials.usda
                                     └── bundles.json
```

Use `robots/` for robot models, `entities/` for other reusable objects and
parts, and `scenes/` for composed worlds. Add siblings such as `sensors/` or
`tasks/` as needed. Declare the entry's `kind` in `bundles.json`. A bin in
`entities/` can be an `entity`. Keep a layer used by several entries in
`layers/` once.

In `bundles.json`, name files from the payload root, for example
`robots/arm/arm.usda`. In `scenes/bench/bench.usda`, the same arm is
`../../robots/arm/arm.usda`. If a relative target moves to a different
location, update the path in the file that refers to it. Apply the same
check to MJCF includes and mesh paths. The CLI preserves the staged tree.

A Python authoring repo can keep its source under `src/<module>/` and
stage this layout during the build. Update `model`, `uses`, and backend
paths for the staged tree. Add `deps` for the entries the scene needs,
then run `dl bundle check './dist/workcell#bench'` and load the staged scene.

### Record the source

Set `sourceRepo` to a URL your readers can see. Have the build write the
full Git commit ID to `sourceCommit`. If the commit has a tag, you can add
`sourceTag`. Each snapshot retains these values in [its metadata](docs-bundles-reference.md#read).

### Write release READMEs and add media

Place a `README.md` at the root of the staged
bundle. Start with what the bundle contains and which entry readers should
open. Put entry-specific setup in a separate Markdown file and add
`readme` to that entry’s manifest. Here’s the updated `bench` entry.

```json
{
  "kind": "scene",
  "model": "scenes/bench/sim/bench.xml",
  "uses": ["scenes/bench/sim/", "docs/bench/"],
  "deps": { "#arm": {} },
  "readme": "docs/bench/README.md"
}
```

Keep the entry README and its media together.

```text
dist/workcell/
├── README.md
├── bundles.json
├── robots/arm/sim/arm.xml
├── docs/bench/
│   ├── README.md
│   ├── overview.webp
│   └── walkthrough.mp4
└── scenes/bench/sim/bench.xml
```

Start the root README with the entry to open.

```md
# {{bundle.title}}

Use :bundle-entry[bench] to open the bench scene in snapshot {{bundle.version}}.
```

Use the entry README to describe the setup.

```md
# {{entry.name}}

Check the floor and robot positions against this overview.

:bundle-image[docs/bench/overview.webp]

Watch the camera orientation and initial pose before opening the model.

:bundle-video[docs/bench/walkthrough.mp4]
```

An interactive example lets readers try a task before they download the
models. Publish it as an [artifact](https://docs.dreamlake.ai/artifacts) and put its reference on
a line of its own. The [Coffee Pick README](https://dreamlake.ai/fortyfive/bundles/coffee-pick/v/13#bundle-readme)
lets you move the mug and run the task again. The example below follows
the latest revision of the simulation.

```md
:artifact[fortyfive/coffee-pick]{embed="true" height="560"}
```

Check that your readers have access to the artifact. For a public Bundle,
open the README in a signed-out window and try the controls.

For the complete syntax and scope rules, see [Bundle READMEs](docs-bundles-reference.md#bundle-readmes).
Check the README and media in the published snapshot before sharing it.
Record the bundle address and qualified entry ref with an immutable version,
so the handoff follows the released files even when titles change.
Use the [CLI release readiness check](https://cli.dreamlake.ai/bundles/reference#bundle-readme-and-thumbnail-readiness)
on the exact published snapshot to verify it has a root README and readable
entry thumbnails. An embedded README image does not set the entry thumbnail.
If automatic rendering is unavailable for an entry,
[attach a thumbnail](https://cli.dreamlake.ai/bundles/reference#previews)
after publishing.

## Bundle workspace

A bundle workspace lets you edit several bundles in one project. Put the bundles you edit in `workspace/`. DreamLake keeps the releases they use in `bundles/` at the project root.

Use DreamLake CLI **0.187.0** or later. Check your version with `dl --version`.

### Where files go

```text
robot-project/
├── bundles.json          # lists workspace members
├── bundles.lock.json     # records the exact releases they use
├── workspace/
│   ├── hand/bundles.json
│   └── table-mount/bundles.json
└── bundles/              # downloaded releases for the whole project
```

Commit the root manifest, the lockfile and the source under `workspace/`. Add `/bundles/` and `.dreamlake/` to `.gitignore`.

### How members find each other

Declare the members in the root `bundles.json`. For example, this includes each bundle one directory below `workspace/`:

```json
{
  "namespace": "lab",
  "workspace": {
    "members": ["workspace/*"]
  }
}
```

Each member declares its own dependencies. The member’s `name` and `namespace` identify it. Here the members inherit the namespace `lab` from the root.

For example, put this in `workspace/hand/bundles.json`:

```json
{
  "name": "hand",
  "entries": { "v2": { "kind": "entity" } }
}
```

In `workspace/table-mount/bundles.json`, use `@workspace` to select the editable hand:

```json
{
  "name": "table-mount",
  "refs": ["lab/hand@workspace#v2"]
}
```

Run these commands from `workspace/table-mount/`:

```bash
dl bundle sync
dl bundle why 'lab/hand'
```

The CLI finds the declaring root. You can also add the reference from the member with `dl bundle add 'lab/hand@workspace#v2'`. To keep using published version 2, use `lab/hand@2#v2` instead. Editing the local hand leaves that pin unchanged.

### Where dependencies go

Suppose the hand uses a wrist camera and the table mount uses a desk camera. Both cameras come from the same RealSense release. The project stores that release once under `bundles/`, with the files needed for both cameras.

The same rule applies to dependencies of dependencies. If the camera bundle needs another bundle, that release goes in the root `bundles/` too. If two members need different versions, the project keeps both versions side by side. One root lockfile records them so a fresh checkout can restore the same files.

For example, entries from camera release 3 share `bundles/lab/cameras/v3/`. Release 4 goes in `bundles/lab/cameras/v4/`. Relative links let models find shared files after you move the project. Use `dl bundle sync --locked` to restore a fresh checkout from the committed lock.

### Import a Python member

An `@workspace` reference lets DreamLake find a sibling bundle. Python still needs the package in its environment. If the hand is a Python package and the table mount uses uv, run `uv add --editable ../hand` from `workspace/table-mount/`. This records the hand in the consumer’s `pyproject.toml`. See [Develop a Python bundle](docs-bundles-develop.md) for wheel installation and restore steps.

### Publish a member

Use the member’s `refs` for development. If consumers also need the hand, declare it in the published entry’s `deps` map. Dry-run the push from the member with `dl bundle push . --dry-run`. The CLI checks for a published snapshot that matches the editable hand. If none matches, publish the hand first. The CLI stages exact versions for publication and leaves the source references editable.

See the [CLI workspace guide](https://cli.dreamlake.ai/bundles/lifecycle#bundle-workspace) for build and restore details.

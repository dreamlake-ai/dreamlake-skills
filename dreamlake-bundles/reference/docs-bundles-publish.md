<!-- generated from https://docs.dreamlake.ai/bundles/publish.md at 0.1.309 3cca55ddd; do not edit -->

# Author and publish a bundle

<a id="build-and-publish-calibrated-taku-dvt"></a>

## Build a publishable payload

The [bundle-example repo](https://github.com/dreamlake-ai/bundle-example)
ships an MJCF model and Python wheel. Start from a clean checkout and run
`./scripts/build_bundle.sh`. It writes `dist/bundle-example/` with the
model, wheel, and `bundle.json`. Review the candidate with `dl bundle push
dist/bundle-example --dry-run`. When publishing your own copy, choose a
namespace you manage, then [add the published ref in a fresh project](docs-bundles-use.md)
and verify the model and Python import.

## Set up the authoring workspace

Release entries together when they change together. If another team releases the arm independently, keep it in its own bundle and pin the arm release in the workcell scene.

Commit the editable sources you author. Keep downloaded dependencies, virtual environments, and generated runs out of Git. If the repo authors and consumes bundles, use different directories for the generated dependency files and staged release. One `bundles.json` can declare publisher entries and project dependency pins.

From your authoring project, set `NS` to a namespace where you can publish.

```bash
NS=your-namespace
dl bundle init workcell --namespace "$NS"
```

This scaffolds `bundles/workcell/` by default. Run the authoring example in a separate workspace from the consumer example. Give each entry its own path.

```text
bundles/workcell/
  robots/arm/sim/arm.xml
  scenes/bench/sim/bench.xml
  bundles.json
```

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
`entities/` can be an `object`. Keep a layer used by several entries in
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

### Declare the files and dependencies

Put entry definitions in the `entries` map of `bundles.json`, keyed by slug.
If a script generates the whole catalog, have it write that same map.
Use separate `entries/<slug>.json` files when definitions are generated or
reviewed one at a time. Define each slug once. Set optional `sourceRepo` to
an HTTP(S) repository URL you are comfortable exposing to the bundle's
readers.

To make a release reproducible, have the release build write the full Git
commit ID into `sourceCommit`. Add `sourceTag` if a tag pointed to that commit
when you built the release. Write these fields into the staged manifest from
the authoring checkout used to build it. Each Bundle snapshot preserves the
source fields in `meta` on the [version endpoint](docs-bundles-reference.md#read).
Use the commit ID to recover the exact source if a tag later moves.

The authoring workspace is the directory that contains `bundles.json`.
It can be the Git repo root or a subdirectory. Checkouts with a legacy
`bundle.json` still work. When staging a release in a separate directory, pass
that directory to `dl bundle push`. Its manifest should declare the published
entries and metadata. Keep authoring-only code and downloaded assets outside
the staged tree unless they are part of the intended release.

In `bundles.json`, set `model` to the file the simulator loads and `uses` to the files or directories the entry needs.

```json file="bundles.json"
{
  "title": "Sample workcell",
  "sourceRepo": "https://github.com/your-team/workcell",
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

### Write release READMEs and add media

With bundle README support, place a `README.md` at the root of the staged
bundle. Start with what the bundle contains and which entry readers should
open. Put entry-specific setup in a separate Markdown file and add
`readme` to that entry's manifest. For example:

```json
{
  "kind": "scene",
  "model": "scenes/bench/sim/bench.xml",
  "uses": ["scenes/bench/sim/", "docs/bench/"],
  "readme": "docs/bench/README.md"
}
```

The entry README and its media can live together:

```text
dist/workcell/
├── README.md
├── bundles.json
├── docs/bench/
│   ├── README.md
│   ├── overview.webp
│   └── walkthrough.mp4
└── scenes/bench/sim/bench.xml
```

A root README might include:

```md
# {{bundle.title}}

Use :bundle-entry[bench] to open the bench scene in snapshot {{bundle.version}}.
```

The entry README might include:

```md
# {{entry.name}}

Check the floor and robot positions against this overview.

:bundle-image[docs/bench/overview.webp]

Watch the camera orientation and initial pose before opening the model.

:bundle-video[docs/bench/walkthrough.mp4]
```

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
dl bundle push bundles/workcell --namespace "$NS" --name workcell --release v1.0.0 --dry-run
dl bundle push bundles/workcell --namespace "$NS" --name workcell --release v1.0.0 -m 'Add bench scene'
```

The release tag is immutable. After the push, run `dl bundle versions "$NS/workcell"`. Use the version
that the CLI returns when you [update your project](docs-bundles-use.md#upgrade-an-entry).

### Release an exact snapshot

A push assigns a permanent snapshot number. Each snapshot after the first points
to the previous snapshot. Publish a semantic release when that snapshot is ready
to share. The release tag and its optional parent release are fixed after publication.

Suppose you tested snapshots `@1`, `@2`, and `@3`. Release a minor update and a
maintenance update from the same earlier release.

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

Stage the entries you own and the files they need. Use the exact parent
snapshot for both the dry run and the push.

```bash
dl bundle push dist/workcell --partial --base 7 --release v1.2.0 --dry-run
```

Review the file changes before publishing. Partial push preserves untouched
entries and rejects changes that would alter their effective hashes.

### Publish from a full checkout

Pull the full current version into a new authoring directory. A full copy
keeps the other entries in the next release.

```bash
dl bundle pull "$NS/workcell@1" -o bundle-authoring/workcell-next
```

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

Use the upstream source when available. Work in a separate authoring
checkout and use [a local link](docs-bundles-develop.md#test-a-local-bundle-without-changing-the-lock)
to test. The bundle CLI supports this manual workflow today.

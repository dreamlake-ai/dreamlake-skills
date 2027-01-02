<!-- generated from https://cli.dreamlake.ai/bundles.md at 0.227.0 ed45b83b; do not edit -->

# Managing environment assets with bundles

A simulation can use assets from several projects. One team updates the robot.
Another team updates the scene. A test can then get a different mesh, even
when the test code stays the same. A new checkout also needs to know which
files to get and where to put them.

A bundle gives assets the same release cycle as a software package. An
author publishes a version. A project records the version it needs. Another
user can get the same files from that record. Use the same pins in local
development and CI.

Use `dlb` as shorthand for `dl bundle`. For example, `dlb add` and
`dl bundle add` run the same command and accept the same arguments.

To edit several bundles together, see [Bundle workspace](https://cli.dreamlake.ai/bundles/lifecycle#bundle-workspace).

## Commands by step

| Step | Command | Result |
| --- | --- | --- |
| Find a bundle | `dl bundle list` or `dl bundle search` | See available bundles or entries. |
| Select an entry | `dl bundle entries`, then `dl bundle entry` | See the entries and their versioned addresses. |
| Test an entry | `dl bundle check` | Load the entry with its declared files. |
| Preview a release | `dl bundle push --dry-run` | See the proposed version and entry changes. |
| Publish a release | `dl bundle push` | Save a bundle version in your namespace. |
| Add a project dependency | `dl bundle add` | Save, lock, and download the selected entry. |
| Restore project files | `dl bundle sync` | Restore the exact dependency pins. |
| Score a policy on a robot task | [`dl bundle run`](https://cli.dreamlake.ai/bundles/evaluate) | Run new starts on your team's compute and get one score. |
| Start an update | `dl bundle pull` with the bundle address | Get the full source tree for the next release. |

<a id="bundle-and-entry"></a>
<a id="a-bundle-is-a-unit-of-release"></a>

A **bundle** is the unit of release. An **entry** names one asset or
configuration in that bundle. For example, a workcell bundle can have an arm
entry and a scene entry. Keep entries together if they have the same release
cycle. Use a separate bundle if another team must release an asset on its own.

## Keep asset history in DreamLake

DreamLake keeps the assets and the published versions. Each release points
to the root of a tree. A directory points to child files and directories by
their hashes. Two releases can point to the same files and subtrees.

Use one bundle for assets that change together. Use separate bundles for
assets with different owners or release cycles. For example, give the arm
and the scene separate bundles if different teams maintain them. The scene
can pin a version of the arm. A new arm release then leaves the scene pin
in place.

Commit `bundles.json` and `bundles.lock.json` when you pin dependencies.
Ignore downloaded assets and commit the editable bundle source you author.
The same `bundles.json` can declare entries to publish and entries to consume. Use
`dl bundle versions` to see the history. Use `dl bundle entry --versions`
to see which releases changed an entry. See the [storage reference](https://docs.dreamlake.ai/bundles/reference#storage)
for details.

## Add an existing bundle to a workspace

From the consumer project root, add the entry you want to use. Set `NS` to the publisher namespace.

```bash
NS=your-namespace
dl bundle add "$NS/workcell@1#bench"
```

The command creates or updates `bundles.json` and `bundles.lock.json`, downloads the entry and its dependencies, and prints their local path. Commit both JSON files. Restore the saved pins on a fresh checkout with:

```bash
dl bundle sync
```

See [Add](https://cli.dreamlake.ai/bundles/lifecycle#add), [Update](https://cli.dreamlake.ai/bundles/lifecycle#update), and [Install](https://cli.dreamlake.ai/bundles/lifecycle#install) for command options. Use `pull` when you want a download to a directory you choose.

## Author a bundle

Use a separate authoring directory. Keep the installed copies under
`bundles/`. Give each entry its own path. The directory name `sim/` has no
special behavior. You can use it under each entry’s path.

```text
bundle-authoring/workcell/
  robots/arm/sim/arm.xml
  scenes/bench/sim/bench.xml
  bundles.json
```

<a id="manifests-are-json"></a>
<a id="manifests"></a>
<a id="uses-prefixes"></a>

### Declare the files and dependencies

Put authored entries and generated catalogs in the `entries` map of
`bundles.json`, keyed by slug. Separate files under `entries/` are supported
for entries that are generated or reviewed independently. Define each slug
once. Set `model` to the file the simulator loads and `uses` to the file and
directory prefixes the entry needs.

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
dl bundle check './bundle-authoring/workcell#arm'
python -c 'import mujoco; mujoco.MjModel.from_xml_path("bundle-authoring/workcell/scenes/bench/sim/bench.xml")'
```

Look at the changes that the push will make. Publish when the tests and the
dry run pass.

```bash
dl bundle push bundle-authoring/workcell --namespace "$NS" --name workcell --dry-run
dl bundle push bundle-authoring/workcell --namespace "$NS" --name workcell -m 'Add bench scene'
```

After the push, run `dl bundle versions "$NS/workcell"`. Use the version
that the CLI returns when you update your project.

<a id="versions"></a>
<a id="displayed-version"></a>

For releases with browser README support, include a root `README.md` and
check the entry thumbnails. See [Document the release](https://cli.dreamlake.ai/bundles/lifecycle#document-the-release)
for the authoring and review steps.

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

Run `dl bundle update "$NS/workcell@2#bench"` from the consumer project to select the new version. Test the new entry and commit the manifest and lockfile.

## More information

- [Bundle CLI reference](https://cli.dreamlake.ai/bundles/reference) for command flags.
- [Bundle reference](https://docs.dreamlake.ai/bundles/reference) for manifests and hashes.
- [Find and share bundles](https://docs.dreamlake.ai/bundles/find-assets) for the DreamLake app.

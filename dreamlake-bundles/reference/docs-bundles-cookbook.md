<!-- generated from https://docs.dreamlake.ai/bundles/cookbook.md at 0.1.439 a84e48379; do not edit -->

# Asset reuse and composition

Composition lets you change one part of a scene and keep the rest.
**USD references** tell your viewer how to put the scene together.
**Bundle dependencies** tell the CLI which files to bring along.

## When to split a bundle

Start with a task and its environment in one bundle. A teammate should be able
to pick the task and run it. You can give a part its own entry without asking
anyone to manage another release.

| What do you need to change? | Where should it live? |
| --- | --- |
| One task’s reset, scoring or scene setup | Keep it with the environment. Use a folder to organize the files. |
| A second task uses the same bench | Give the bench a named entry. Let both tasks depend on it. |
| A robot will be used across environments | Give the robot a bundle with its sensor mounts, calibration and supported exports. Pin the entry each environment uses. |
| A camera or gripper already exists elsewhere | Import the existing entry. If it needs improvement, change it at the source. Look for a shared home with the same owner, audience and release schedule before creating a new bundle. |
| The asset needs different access or has its own release schedule | Split it where those requirements differ. Check that the intended reader can access every required input. |
| A viewer needs a flat file | Export one for that viewer. Keep the layers that people edit and record how to rebuild the export. |

A good test is to change a camera mount. You should edit it once. Someone
running the old task should still get the old mount until they update the pin.

## What did we author, and what did we export?

A robot can have a source model, a USD export and a browser mesh. The editor
needs to know which model to change. A browser may need only the mesh.

| Question | Record it here |
| --- | --- |
| Which checkout produced this release? | Set `sourceRepo` and `sourceCommit` on the bundle. Keep the build command, tool versions and any pinned external inputs in that checkout. |
| Which entry should I edit? | Choose the canonical entry in this snapshot. Point each export’s `derivedFrom` directly at it. A scene that places the robot is a consumer. |
| Which files do I need to open it? | List the entry’s own files in `uses`. Name the other entries it needs at runtime in `deps`. |
| How do I reproduce a conversion with several inputs? | Keep the recipe with the source and link it from the entry’s README. Include the intermediate steps and the exact revisions. |

`derivedFrom` describes one source in the same snapshot. It does not fetch
that source. It cannot express a chain, several parents or a source in another
bundle. For those cases, keep the full build history in the recipe. If a file
also needs the source at runtime, declare that dependency separately.
[Group exports with their source](docs-bundles-publish.md#group-exports-with-their-source)

**Use USD layers for the state that actually changed.** Reference the shared
towel model. Put the placement on the instance. For a fold with unchanged
topology, override the points in a stronger layer. A new top towel can
reference the previous pile if the lower towels stayed in place. If the
weight compressed them, save those changes too. A layer that replaces a large
point array can still be large.

**Check both directions.** Rebuild an export from the pinned checkout. In a
clean directory, pull just the consuming entry and open it without the source
tree. Check the composed pose, materials and sensor frames. Inspect the files
that arrived. A source pointer should survive the pull even when the source
files stay behind.

## Tree shaking

You might have a thousand starting states for a task. To run one trial,
you only need the state you picked and the assets it uses. We call this
**tree shaking**.

Try it with the public [laundry examples](https://dreamlake.ai/fortyfive/bundles/usd-laundry-examples/v/1).
If you already pulled `#pile-a` in [Key concepts](docs-bundles-use.md#add-a-published-model),
open that copy. Otherwise, run this in an empty directory.

```bash
dl bundle pull 'fortyfive/usd-laundry-examples@1#pile-a' -o one-pile
```

Open `one-pile/towels/scenes/pile-a.usda` in a USD viewer. You get a blue
towel with a folded gold towel on top. The download includes `bundle.json`
and four USD layers. The second pile, the dryer and the workshop scripts
stay out.

| Entry | What the layer contributes | Direct dependencies |
| --- | --- | --- |
| `#pile-a` | Places two towels | `#blue` and `#fold` |
| `#fold` | Saves one folded shape | `#gold` |
| `#gold` | Changes the cotton color | `#blue` |
| `#blue` | Defines the mesh and the blue cotton material | None |

The CLI follows `deps` from the entry you select. It collects the files
listed in each entry’s `uses`. Both paths to `#blue` lead to the same
file, so you get one copy.

**What keeps an environment small?** Give each starting state its own
entry. Select just that state in `uses`. If you include the whole
`scenes/` directory, the CLI downloads every scene in it. It uses the
manifest to select files, even when your USD layer references just one.

## Reuse a towel mesh

A towel has a shape, a material and a pose in the scene. You can change
each of them independently. Pull the editable version of the example to
see where each change goes.

Use a fresh Python virtual environment with the
[DreamLake CLI](https://cli.dreamlake.ai). We tested the commands with
CLI 0.200.0 and OpenUSD 26.11. Review the downloaded scripts before running
them. [Security model](docs-bundles-security.md)

```bash
python -m pip install usd-core==26.11
export DREAMLAKE_PYTHON="$(command -v python)"
dl bundle pull 'fortyfive/usd-laundry-examples@1#towels' -o towels-workshop
cd towels-workshop
dl bundle check './towels#pile-a' --strict-usd
dl bundle check './towels#pile-b' --strict-usd
python check-towels.py towels
```

This entry includes a local Bundle named `towels`. Look in its
`bundles.json` and `entries/` directory. Each local check stages seven of
the nine files, including the manifests. Both piles open four USD layers
and contain nine prims. The script verifies the material, geometry and
placement of both towels in each pile.

**Move one towel.** Open `towels/scenes/pile-a.usda`. In the translation
below, change the first value from `0` to `0.03` and reload the scene.
The top towel moves 3 cm along X. The bottom towel and both towels in
pile B stay put. Undo the edit before you run the checks again.

```usda
def Xform "Bottom" (prepend references = @../shared/base.usda@) {}
def Xform "Top" (prepend references = @../states/fold.usda@)
{
    double3 xformOp:translate = (0, 0.05, 0.005)
    uniform token[] xformOpOrder = ["xformOp:translate"]
}
```

**Change the color.** The base mesh in `shared/base.usda` already has a
material. The layer in `models/gold.usda` changes one input on its shader.

```usda
def Xform "Cloth" (prepend references = @../shared/base.usda@)
{
    over "Cotton"
    {
        over "Surface"
        {
            color3f inputs:diffuseColor = (0.9, 0.6, 0.1)
        }
    }
}
```

**Save the fold.** The layer in `states/fold.usda` references the gold
towel. It overrides the mesh’s `points` and updates its `extent`. The
faces and vertex order stay the same. In `scenes/pile-b.usda`, both
towels use that fold at different poses.

**Describe the download.** Here is `towels/entries/pile-a.json`. Pile A
declares the two assets it places. The fold brings in the gold material.

```json
{
  "kind": "scene",
  "model": "scenes/pile-a.usda",
  "uses": ["scenes/pile-a.usda*"],
  "deps": {"#blue": {}, "#fold": {}}
}
```

The trailing `*` matches a filename prefix. A backup named
`pile-a.usda.bak` would match too. Keep backups outside the release tree.

**What if I miss a dependency?** Copy `towels/` to `copy/` and remove
`"#gold": {}` from `copy/entries/fold.json`. The viewer can still find
`gold.usda` on disk. Run `dl bundle check './copy#pile-a' --strict-usd`.
The isolated check reports an unresolved `models/gold.usda`. Restore `#gold`
on the fold so every scene that uses the fold gets the fix.

## How much space does a stack need?

Tree shaking limits the download. Within one Bundle, identical files
share storage across snapshots. Change one vertex and you store a new
copy of that layer. Put the changing points in their own layer so the
topology and textures stay shared. [Storage](docs-bundles-reference.md#storage)

Moving a towel costs a transform. Refolding it requires new vertex
positions. Adding a towel can also change every towel underneath it.

![A blue towel settles into a different shape as each new towel lands on the pile.](https://docs.dreamlake.ai/figures/bundles/towel-stack.png)

Suppose you save the stack after each of twelve towels lands. If the
lower towels keep their shapes, you can reuse their layers and add one
shape per step. If all the towels deform every time, you need
`1 + 2 + … + 12 = 78` shapes. You can still share the rest mesh,
textures and material.

Keep the previous pile’s ID in your generation record. Declare a previous
layer as a dependency only when the new pile actually uses it. A single
reset can then load the layers it needs without pulling the whole history.

**Can I resume a simulation from the fold?** The example saves geometry.
A solver may also need velocities, contact state or other data. Verify
the rest mesh, vertex order, coordinate frame and units. Restore the pile
and step the target simulator to check contacts.

### Store each state once

A simulator often works in float64, while USD viewers read `points` as float32.
If you save both, each state costs twice as much or more. Choose one stored
precision and measure what the rounding changes.

| Value | Store it as | Rounding |
| --- | --- | --- |
| Positions in meters | `points`, which is `point3f[]` | At most 0.00003 mm for coordinates up to 1 m |
| Velocities of a settled state | A custom `half3[]` attribute | At most 0.25 mm/s for speeds up to 1 m/s |
| Faces, texture coordinates and rest shape | Once, in the shared mesh layer | None |

USD compresses integer arrays such as face indices. It stores `point3f[]`
data uncompressed, so precision and sharing decide the size of a state layer.
Packing the rounded layers with zstd saved only 8% more in our test, and a
viewer can no longer open them.

This script saves one state in both forms and prints the size and the error.
It uses the environment from [Reuse a towel mesh](#reuse-a-towel-mesh) and NumPy.

```python file="state-precision.py"
import os
import numpy as np
from pxr import Sdf, Usd, UsdGeom, Vt

x = np.random.default_rng(0).uniform(-1, 1, (8000, 3))      # meters, float64
v = np.random.default_rng(1).normal(0, 0.01, (8000, 3))     # meters per second


def save(path, attributes):
    stage = Usd.Stage.CreateNew(path)
    mesh = UsdGeom.Mesh.Define(stage, "/Towel")
    stage.SetDefaultPrim(mesh.GetPrim())
    mesh.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(x.astype(np.float32)))
    for name, kind, value in attributes:
        mesh.GetPrim().CreateAttribute(name, kind, custom=True).Set(value)
    stage.GetRootLayer().Save()
    return os.path.getsize(path)


types = Sdf.ValueTypeNames
twice = save("twice.usdc", [
    ("sim:points", types.Double3Array, Vt.Vec3dArray.FromNumpy(x)),
    ("sim:velocities", types.Double3Array, Vt.Vec3dArray.FromNumpy(v))])
once = save("once.usdc", [
    ("sim:velocities", types.Half3Array, Vt.Vec3hArray.FromNumpy(v.astype(np.float16)))])

stage = Usd.Stage.Open("once.usdc")
towel = stage.GetDefaultPrim()
x2 = np.array(towel.GetAttribute("points").Get(), float)
v2 = np.array(towel.GetAttribute("sim:velocities").Get(), float)
print(f"{twice} bytes, then {once} bytes")
print(f"position {abs(x2 - x).max() * 1000:.6f} mm, velocity {abs(v2 - v).max() * 1000:.4f} mm/s")
```

In a set of 1,200 saved towel piles, this change cut the download from
3.68 GB to 1.16 GB.

**What we tested.** These were towels at rest, in one simulator and in the
first stages of one robot task. We saw no sign of a difference there, but a
small one is possible. Your savings depend on what your files store twice.
Fast motion loses more velocity precision, and other solvers or stiffer
materials may need float64. Test your own case.

**Test the rounded state in the simulator.** Check every state for
intersections before and after rounding, because thin cloth layers sit close
together. Restore a few states and let them rest. If the solver gives different
results on repeated runs, repeat the exact state too and compare against that
spread. Then compare full runs of your task.

Give the smaller layout a new format name and publish it as a new snapshot.
Readers of the old layout keep their pin until they can read the new one.

## Share license files

People who pull one pile should get the license for each towel in it.
You can keep one copy of each license text in the Bundle.

**Set the default once.** Put a short `license` identifier in `bundles.json`.
An entry can specify its own `license` for its files. Both levels accept
`attribution`. Use an SPDX identifier when one fits, or a `LicenseRef-…`
for other terms. Give an asset with different terms its own entry. The
pile’s license does not change the licenses of its dependencies.

**Keep the original files.** From `towels-workshop/`, run `cp -R towels licensed`.
Suppose the gold finish comes from another studio.
Save each distinct license text once under `licences/`. Keep separate notices
when the credits differ, even if the license text is identical. These names
and credits illustrate the layout. Use the actual files and identifiers
from your sources.

```text
licensed/
  bundles.json
  licences/
    LicenseRef-Base/
      LICENSE
    LicenseRef-Gold/
      LICENSE
      NOTICE
```

Replace the copy’s `bundles.json` with this example. Leave `entries/fold.json`
and both pile entries alone.

```json
{
  "name": "towels",
  "license": "LicenseRef-Base",
  "attribution": "Example mill",
  "entries": {
    "blue": {
      "kind": "entity",
      "model": "shared/base.usda",
      "uses": ["shared/", "licences/LicenseRef-Base/"]
    },
    "gold": {
      "kind": "entity",
      "model": "models/gold.usda",
      "license": "LicenseRef-Gold",
      "attribution": "Example studio",
      "uses": ["models/", "licences/LicenseRef-Gold/"],
      "deps": {"#blue": {}}
    }
  }
}
```

**Will the files arrive?** `licences/` is a folder convention. The CLI
follows `uses` and `deps`. Both piles reach `#blue` through `#fold` and
`#gold`. A separate entry that needs the default text and has no path to
`#blue` must include `licences/LicenseRef-Base/` in its own `uses`.

```bash
dl bundle check './licensed#pile-a' -- sh -ec '
  test -s licences/LicenseRef-Base/LICENSE
  test -s licences/LicenseRef-Gold/LICENSE
  test -s licences/LicenseRef-Gold/NOTICE
  test ! -e scenes/pile-b.usda
'
dl bundle check './licensed#blue' -- sh -ec '
  test -s licences/LicenseRef-Base/LICENSE
  test ! -e licences/LicenseRef-Gold
'
```

The first check stages ten files, including both texts and the notice.
The second stages three files, including just the base license. Compare
the delivered files with the originals before release.
[Licensing and attribution](docs-bundles-publish.md#licensing-and-attribution)

## Try a published part

You can also reference an entry from a different Bundle. In a fresh
directory, inspect this public rigid part and pull the example script.

```bash
pin='fortyfive/wuji@1#docking-docking-usd-5c4dfa1'
dl bundle entry "$pin" --json
dl bundle check "$pin" --strict-usd
dl bundle pull 'fortyfive/usd-laundry-examples@1#part' -o part-workshop
cd part-workshop
```

Review `usd-reuse.py`. With [OpenUSD installed](#reuse-a-towel-mesh),
run the following commands.

```bash
python usd-reuse.py
dl bundle check './release#load' --strict-usd
```

The script adds the pinned part, combines it with a cloth state and
references the same load in two rooms. Expect four passing lines with five
layers and no missing paths, before and after locked restore. The final
check assembles the release with 11 prims. See the
[Reference](docs-bundles-reference.md#usd-paths-and-dependencies) for resolver rules
and validation limits.

## A complete home

The same idea works at the scale of an apartment. An artist can open
the Blender source. A reviewer can pull the stills. Both can refer to
the same snapshot.

![Sunlight falls across the dining table and kitchen in the Afternoon apartment.](https://docs.dreamlake.ai/figures/bundles/afternoon.jpg)

*Afternoon, dining area.* Use `#home` for the furnished interiors and
textures, `#usd` for the USD export, `#blender` for the editable scene,
or `#stills` for the renders. These links require project access.
[Source repository](https://github.com/dreamlake-ai/afternoon-apartment) ·
[Afternoon, snapshot 13](https://dreamlake.ai/fortyfive/bundles/afternoon-apartment/v/13)

## Publish the dryer

Use this walkthrough when you own an asset that other projects will
reference. You’ll publish a dryer, add it to a room, then prepare the room
for reuse. You need write access to a namespace for the upload.

**Just want to try the room?** Pull the workshop below, then skip to
[Use the dryer](#use-the-dryer). Use `fortyfive/usd-laundry-examples@1#dryer`
as your ref throughout. Its model path is `dryers/models/dryer.usda`.
Generate both USD paths with `dl bundle usd-ref`. The optional Python
check expects your own `#front-load` release.

### Prepare the files

Start in a fresh directory. The workshop includes a dryer and two room
templates. Replace `your-team` with your namespace in the manifests,
commands and generated paths. Use the actual snapshot from your upload
where the example shows `@1`.

```bash
dl bundle pull 'fortyfive/usd-laundry-examples@1#dryer' -o dryer-workshop
cd dryer-workshop
```

Open `dryers/models/dryer.usda` in your viewer. The default prim `/Dryer` contains the
cabinet, door, hinge and finish. It uses meters and Z up. Both joint targets
and the material are under that root so they travel together. For a real
model, keep relative texture paths and include the texture directory.

### Describe what to download

In `dryers/bundles.json`, set your namespace and review the entry.

```json
{
  "name": "dryers",
  "namespace": "your-team",
  "entries": {
    "front-load": {
      "title": "Front-load dryer",
      "kind": "entity",
      "model": "models/dryer.usda",
      "uses": ["models/"],
      "deps": {}
    }
  }
}
```

`model` is the file to open. `uses` includes everything under `models/`.
`deps` is empty because this dryer carries its own material and physics.

### Check and preview

Run from the parent of `dryers/`.

```bash
dl bundle fmt dryers
dl bundle fmt --check dryers
dl bundle check './dryers#front-load' --json
dl bundle push dryers --namespace your-team --no-previews --dry-run
```

Expect one entity and three files in the dry run. Check the destination
and parent version. Stop if the name belongs to someone else.
With OpenUSD installed, expect `smokeLoad.status` to be `ok` and eight prims.
A skipped load leaves the model unverified. Before sharing, run the dryer’s [strict check](#validate-the-handoff).

### Upload and share

Only run this step when ready to create a snapshot. The example skips thumbnail
rendering. Add a preview before a catalog handoff using the [publishing guide](docs-bundles-publish.md#write-release-readmes-and-add-media).

```bash
dl bundle push dryers --namespace your-team --no-previews -m 'Add hinged dryer'
```

Share the exact changed entry printed by push, for example
`your-team/dryers@1#front-load`. Include the runtime requirements and test
results. For this sample, tell the recipient to expect a 2 kg door and a
hinge with limits of −100° to 0°.

## Use the dryer

### Find and inspect

The `room/` template contains the layer you’ll use as the room author.
If you have the exact ref, you can skip the search.

```bash
cd room
dl bundle search dryer --namespace your-team --entities
ref='your-team/dryers@1#front-load'
dl bundle entry "$ref" --json
dl bundle check "$ref" --json
dl bundle add "$ref"
```

Look for `manifest.model` equal to `models/dryer.usda`. Check the owner's
simulator tests before choosing a model by kind or title. After `add` the
project contains these files, among others.

```text
room/
  bundles.json           project pins and installation directories
  bundles.lock.json      exact snapshots and hashes
  bundles/your-team/dryers/v1/front-load/
    bundle.json
    models/dryer.usda
```

### Place it in the room

From `room/`, ask the CLI for the reference relative to the new layer.

```bash
dl bundle usd-ref "$ref" --from rooms/laundry.usda
```

In `rooms/laundry.usda`, replace the token after `prepend references =`
with the one the CLI printed,
including its delimiters. The first `..` takes you to the project root.

```usda
#usda 1.0
(
    defaultPrim = "Room"
    metersPerUnit = 1
    upAxis = "Z"
)
def Xform "Room"
{
    def Xform "Laundry"
    {
        double3 xformOp:translate = (2, 1, 0)
        uniform token[] xformOpOrder = ["xformOp:translate"]
        def Xform "Dryer" (prepend references = @../bundles/your-team/dryers/v1/front-load/models/dryer.usda@) {}
    }
}
```

Open the room. Inspect `/Room/Laundry/Dryer`. The door center should be at
`(2, 0.67, 0.48)` meters. Move `Laundry` to place the appliance without
changing its door transforms. A second room can reference the same file
under a different parent. Leave the downloaded files untouched.

## Restore and upgrade

Commit `rooms/`, `bundles.json` and `bundles.lock.json`. Ignore the downloaded
`bundles/` directory. Rehearse a clean checkout from inside `room/`.

```bash
mkdir ../restore
cp -R rooms bundles.json bundles.lock.json ../restore/
(cd ../restore && dl bundle sync --locked)
```

Open `../restore/rooms/laundry.usda` and repeat the checks. Only the local
layers and the two manifests crossed the handoff.

Suppose the owner changes the finish, repeats the publish steps and shares
snapshot 2. Run in the original project.

```bash
dl bundle update 'your-team/dryers@1#front-load' --to 2
ref='your-team/dryers@2#front-load'
dl bundle entry "$ref" --json
dl bundle usd-ref "$ref" --from rooms/laundry.usda
```

Replace the token in the room layer. In this example `v1/` changes to `v2/`. The old directory can still exist. Repeat the restore in a
**different empty directory**, verify the new finish and commit the layer and
both manifests together. To roll back, restore all three and sync again.

See [path calculation and CLI shortcuts](docs-bundles-reference.md#usd-paths-and-dependencies) for custom paths.

## Publish the room

Return to `dryer-workshop/` with `cd ..` and open `release/`.
Use the same local room layer with **one path change**. A pulled entry
stores its external dependencies under `.dreamlake/refs/`.

```text
release/
  bundles.json
  rooms/laundry.usda
```

In `release/bundles.json`, declare
the pinned dryer under the room entry.

```json
{
  "name": "laundry-room",
  "entries": {
    "laundry": {
      "kind": "scene",
      "model": "rooms/laundry.usda",
      "uses": ["rooms/"],
      "deps": {"your-team/dryers@1#front-load": {}}
    }
  }
}
```

From the parent of `room/`, generate the path for the **pulled** layout.
Use the pin currently installed in `room/`. If you upgraded, use snapshot
2 in both `deps` and the command.

```bash
(cd room && dl bundle usd-ref 'your-team/dryers@1#front-load' --from rooms/laundry.usda --release)
```

Paste the token into `release/rooms/laundry.usda`.
Snapshot 1 gives this line. The embedded `@` requires triple delimiters.

```usda
def Xform "Dryer" (prepend references = @@@../.dreamlake/refs/your-team/dryers@1/models/dryer.usda@@@) {}
```

```bash
dl bundle fmt release
dl bundle check './release#laundry' --json
dl bundle push release --namespace your-team --no-previews --dry-run
```

Expect the room and dryer to compose into ten prims. The check downloads
the dependency into a temporary directory. The preview stages only your
release files. Add a README and repeat the [upload step](#upload-and-share)
with `release` when ready. The same pattern works for a pile and a cart.
Give each a pinned dependency and a separate reference under a placement prim.

## Validate the handoff

With [OpenUSD installed](#reuse-a-towel-mesh), run these from
`dryer-workshop/`. The second command requires access to the
published dryer. Expect eight prims in the dryer and ten in the room.

```bash
dl bundle check './dryers#front-load' --strict-usd --json
dl bundle check './release#laundry' --strict-usd --json
```

Require a zero exit code and `smokeLoad.status` of `ok`. Strict mode loads
payloads and fails on unresolved paths or composition errors.

| Symptom | Action |
| --- | --- |
| Model absent despite a successful download | Add a USD reference. A string ID or `deps` alone cannot place a prim. Check `defaultPrim`. |
| Works only on the author's machine | Check relative paths, `uses`, textures, payloads and shader requirements in a clean checkout. |
| New version still shows the old model | Compare the authored path with the installed target and the lock. |
| Every room needs a separate model edit | Keep a reference and local overrides. Save flattened or baked exports separately for consumers that require them. |
| A restored towel explodes | Check the ordered rest mesh, frame, velocities and solver data before stepping. |
| Large catalog fails to register | [Split entry manifests](docs-bundles-reference.md#manifest-format) and preview again. |

Check joint targets, collisions, bindings and mass after composition. Test
each selected variant. Run reset, step and contact tests in the target
simulator before claiming simulation readiness.

### Optional Python checks

From `dryer-workshop/`, review and run `python check-laundry.py room restore`.
With the sample placement this checks the locked path, materials, colliders,
mass, hinge and door position. A stale reference fails even if the old file
is still present. After an upgrade, use the new restore directory as the
second argument.

<!-- generated from https://docs.dreamlake.ai/bundles/use.md at 0.1.422 969639ed4; do not edit -->

# Key concepts

A **Bundle** is a versioned collection of files. An **entry** is the part
you select. You can share a complete environment and still let someone
download just the robot.

## Read an entry ref

Take `fortyfive/usd-laundry-examples@1#pile-a`.

| Part | Meaning |
| --- | --- |
| `fortyfive` | The namespace that owns the Bundle |
| `usd-laundry-examples` | The Bundle name |
| `@1` | A snapshot of the Bundle |
| `#pile-a` | The entry to load from that snapshot |

A **pin** records the version you chose. You can also use a published release
tag. Quote refs
in shell commands so the shell passes the full name to the CLI.

## Add a published model

If you want to try a model once, download a standalone copy.

```bash
dl bundle pull 'fortyfive/usd-laundry-examples@1#pile-a' -o one-pile
```

Open `one-pile/towels/scenes/pile-a.usda` in a USD viewer.
Keep the files together so the loader can find the referenced layers.

**Use the same model across machines.** From your project directory, add
the entry as a dependency.

```bash
dl bundle add 'fortyfive/usd-laundry-examples@1#pile-a'
```

The CLI writes your pins to `bundles.json`. It records the resolved versions
and hashes in `bundles.lock.json`. Commit both files. Leave the downloaded
`bundles/` directory out of Git.

### Restore a checkout

From a fresh checkout, run `dl bundle sync --locked`. If the manifest
requires a lockfile change, the command stops. A teammate can now load
the same model without copying your local files.

### Change a pin

Use `dl bundle update <ref>` to select another snapshot. Review the changes
in both manifests. Check any USD paths that contain the old version.
[Restore and upgrade a scene](docs-bundles-cookbook.md#restore-and-upgrade) · [Git diff driver](https://cli.dreamlake.ai/bundles/lifecycle#review-lockfile-changes-in-git)

<a id="choose-a-model-scene-or-task"></a>
<a id="reproduce-the-calibration-render"></a>
<a id="upgrade-an-entry"></a>
<a id="install-python-code"></a>
<a id="install-executable-entries"></a>
<a id="download-a-standalone-copy"></a>

## Choose a release boundary

Give an asset its own entry when someone needs it independently.
Use separate Bundles when the owners, permissions, or release schedules
differ. Pin the external entry so a new release cannot change your scene
until you choose to update it.

## Decide what goes in each entry

For the [towel task](docs-bundles.md), you can change one part at a time.

| Component | Keep together | Change separately |
| --- | --- | --- |
| The robot | Arm, joint limits, collisions and gripper mount | Where the arm sits on the bench |
| The camera | Intrinsics and calibration relative to its mount | Which camera the task reads |
| A towel | Rest mesh, vertex order, material, textures and cloth parameters | Its fold and placement |
| A pile | The selected towel states and their poses | The tray and the rest of the room |
| The workcell | Robot, camera, bench and tray placements | Which pile to start from |
| A policy run | The agent code, policy weights, preprocessing and action conventions | Which workcell and pile to use for the next run |

**Where do the agent and policy go?** In this example the agent picks
which towel to move. The policy reads the camera image and joint state
and commands the arm. A task entry can include both directories in `uses`
and select its inputs through `deps`. Here is an example `entries/pick-towel.json`
for a project that already defines `#workcell` and `#pile-a`.

```json
{
  "kind": "task",
  "uses": ["agent/", "policy/"],
  "deps": {"#workcell": {}, "#pile-a": {}}
}
```

The task code places the pile on the bench and loads the checkpoint.
`agent/` and `policy/` are ordinary file paths. Downloading a task leaves
its code on disk until you run it. To compare two checkpoints, pin the
same inputs for both runs and record the exact checkpoint for each.
[Package a learning task](docs-bundles-develop.md#package-a-task-and-register-it-explicitly)

**Installing code.** A task can declare a separate installation step.
Review its commands before you run them. [Python bundles](docs-bundles-develop.md) · [Security model](docs-bundles-security.md)

<a id="keep-one-environment-small"></a>
<a id="keep-license-files-with-the-asset"></a>

For a smaller download, select one pile and its dependencies.
Include the applicable license files with each asset.
[Tree shaking](docs-bundles-cookbook.md#tree-shaking) · [Share license files](docs-bundles-cookbook.md#share-license-files)

## Check an upgrade

| What changed? | What should I test? |
| --- | --- |
| Scene placement | Move one instance. Open the other room and confirm the original placement. |
| Mesh or cloth solver | Compare rest points, vertex order, face indices, units and frame. Restore positions, velocities and solver state. Step once and check contacts before attempting a lift. |
| Robot or calibration | Check joint order, camera frames and gripper alignment against the policy inputs. |
| Policy | Hold the scene, starting state and seed fixed. Check observation preprocessing, action units and control rate before comparing runs. |

If a mesh changed vertex order, matching vertex counts alone cannot make an
old fold compatible. Regenerate the state or verify how each old vertex
maps to the new mesh. [Inspect a saved fold](docs-bundles-cookbook.md#reuse-a-towel-mesh)

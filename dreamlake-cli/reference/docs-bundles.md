<!-- generated from https://docs.dreamlake.ai/bundles.md at 0.1.345 d5ef9d0cf; do not edit -->

# Bundles

Bundles is a package manager for simulation environments. It gives robotics
and RL teams one versioned release for the models, scene files, calibrations,
and task code they share across projects.

<a id="bundle-and-entry"></a>
<a id="a-bundle-is-a-unit-of-release"></a>

A release has named **entries**. Pick an entry for what you want to load or
run. For example, a tabletop bundle might offer `#arm` for a model,
`#sim:mjlab` for a runnable scene, `#pick-block:mjlab` for a learning task,
and `#overhead-camera` for its calibration. A sim or task can bring the
entries it depends on.

[Use a bundle](https://docs.dreamlake.ai/bundles/use) to add your first entry and see what lands on disk.

See [Bundle workspace](https://docs.dreamlake.ai/bundles/workspace) to develop several bundles together and share their downloaded dependencies.

## Filter the bundle catalog (development preview)

In **Bundles**, choose one personal or organization namespace, then filter by
entry kind to find bundles containing that kind of entry. Members can open
Trash to see deleted bundles. The catalog has no creator or editor filter.
On the public `/bundles` search page, select a namespace before searching
for individual entries by text or kind.

## Choose your next step

<a id="add-an-entry-to-your-project"></a>
<a id="add-an-existing-bundle-to-a-workspace"></a>
<a id="read-an-entry-ref"></a>
<a id="restore-a-checkout"></a>
<a id="upgrade-an-entry"></a>
<a id="refs-and-the-lock-file"></a>
<a id="lock"></a>
<a id="delivery-by-prefix"></a>
<a id="pull"></a>

[Use a bundle](https://docs.dreamlake.ai/bundles/use) · Add a pin, restore your project, or upgrade a release.

<a id="author-a-bundle"></a>
<a id="keep-assets-and-tasks-in-a-bundle"></a>
<a id="declare-the-files-and-dependencies"></a>
<a id="manifests-are-json"></a>
<a id="manifests"></a>
<a id="uses-prefixes"></a>
<a id="compose-the-scene"></a>
<a id="compose-with-bundle-entries"></a>
<a id="use-an-entry-in-a-scene-stack"></a>
<a id="push-and-inspect"></a>
<a id="push"></a>
<a id="check-declarations"></a>
<a id="check-and-publish"></a>
<a id="versions"></a>
<a id="displayed-version"></a>
<a id="publish-an-update"></a>
<a id="update-entries-in-a-shared-bundle"></a>

[Author and publish a bundle](https://docs.dreamlake.ai/bundles/publish) · Stage your files, declare entries, and release them. For an existing collection, start with [Flatten an asset zoo](https://docs.dreamlake.ai/bundles/publish#flatten-an-asset-zoo-into-the-bundle-root).

<a id="test-a-local-bundle-without-changing-the-lock"></a>

[Develop a Python bundle](https://docs.dreamlake.ai/bundles/develop) · Build a wheel or link local changes into a consumer.

<a id="bundle-a-learning-task"></a>

[Bundle a learning task](https://docs.dreamlake.ai/bundles/learning-tasks) · Package a task and connect it to a simulator backend.

<a id="browse-in-the-app"></a>
<a id="search-in-one-bundle"></a>
<a id="built-in-agent"></a>
<a id="find-simulation-assets"></a>
<a id="refer-to-a-bundle-in-memos-and-chats"></a>

[Find and share bundle assets](https://docs.dreamlake.ai/bundles/find-assets) · Browse the registry, search by asset, or share a pinned entry.

[Bundle security model](https://docs.dreamlake.ai/bundles/security) · Understand installation trust, isolation, and the proposed secure lifecycle.

[Bundle release overview](https://docs.dreamlake.ai/bundles/release) · Learn about reproducible environments and the secure installation lifecycle.

## Bundle lifecycle

`bundle link`, `bundle build`, and `push --partial` require CLI 0.158.0 or
later. With an earlier CLI, build Python wheels with `uv build --wheel` and
push a complete staged payload.

| Phase | Sequence | What runs |
| --- | --- | --- |
| [Add or restore a release](https://docs.dreamlake.ai/bundles/use) | `dl bundle add <ref>` on first use → `dl bundle sync` in a fresh checkout | Add records the pin and gets the files. Sync restores the lock. Both leave installation to an explicit step. |
| [Install and use](https://docs.dreamlake.ai/bundles/use#install-python-code) | `uv pip install <wheel>` or `dl bundle install <ref>` → import → explicitly register tasks when needed | If the entry declares an installer, DreamLake verifies the downloaded files and runs its commands in `install.directory`. |
| [Develop from source](https://docs.dreamlake.ai/bundles/develop) | Prepare assets → `uv pip install -e <checkout>` → import | Python imports from your checkout. The bundle lock stays pinned. |
| [Test a local bundle](https://docs.dreamlake.ai/bundles/develop#test-a-local-bundle-without-changing-the-lock) | `dl bundle link <ref> <prepared-checkout>` → test → `dl bundle unlink <ref>` | The consumer opens files from the local tree. Unlink restores the pinned release. |
| [Build and publish](https://docs.dreamlake.ai/bundles/publish) | `dl bundle build <checkout> --output <payload>` → stage the bundle files → `dl bundle push <payload>` | uv invokes the build backend in `pyproject.toml`. DreamLake publishes the staged files. |

For a Python project, the wheel and the simulation files can travel in the
same release. [Bundles's Life-cycle hooks](https://docs.dreamlake.ai/bundles/develop#bundless-life-cycle-hooks)
explains which preparation runs on the author side and which runs on the
consumer side.

## Reference and migration

- [Bundle reference](https://docs.dreamlake.ai/bundles/reference) for manifests, hashes, and API details.
- [Bundle CLI reference](https://cli.dreamlake.ai/bundles/reference) for command flags.
- [Migrate to bundles](https://docs.dreamlake.ai/bundles/migration) to bring existing libraries and scenes into a bundle.

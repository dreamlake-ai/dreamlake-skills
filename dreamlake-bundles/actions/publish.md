# Build and publish a bundle

Start from the reviewed [authoring source](init.md). Use the repo's build
script when it already stages a complete payload. Keep one build entry point
for the repo. For a Python project without one, start with:

```bash
payload=dist/tabletop
dl bundle build . --output "$payload"
# Stage bundles.json, README.md, notices, and the files named in the manifest.
```

`build` prepares the wheel. It does not stage the other files. For assets
without Python, stage only the files that belong in the release. A standalone
asset directory can be its own payload when its contents are ready to ship.

```text
dist/tabletop/
├── backends/mujoco.py
├── robots/arm.xml
├── tabletop-0.1.0-py3-none-any.whl
├── README.md
└── bundles.json
```

For an existing `asset_zoo/`, stage `robots/`, `entities/`, and `scenes/`
as siblings at the payload root. Move whole asset subtrees. Put shared
layers in one root `layers/` directory and keep the entry kinds in
`bundles.json`. Check the native relative references after staging.
See [Flatten an asset zoo](../reference/docs-bundles-publish.md#flatten-an-asset-zoo-into-the-bundle-root).

Use staged paths in the manifest. Preserve each simulator file's relative
dependencies and include the files that the published entry needs to run.
The bundle resolves the dependency files. The simulator still needs its native
include, layer, or reference to load them.
Keep the payload out of Git. Stage the release files and the publish settings.
Local consumer pins and download destinations configure the authoring
checkout. Declare dependencies the released entry needs in its `deps`.

```bash
dl bundle check "$payload#arm"
dl bundle push "$payload" --namespace your-team --name tabletop --release v1.0.0 --dry-run
```

1. Check each changed entry against its declared closure. Run the simulator
   or framework validation too. For a Python task, install the staged wheel,
   explicitly initialize the backend, then reset and step the task.
2. Review the staged file list, namespace, bundle name, release tag and
   reported changes. Review any layout warnings. Keep local environments,
   caches, and unrelated generated files out of the release.
3. Publish the reviewed payload when authorized. Replace `--dry-run` with
   `-m 'Describe the change'`. Keep previews enabled for renderable model
   entries. Read back the version and preview status. If a renderable entry
   has no thumbnail, use the preview command to render or attach one.
4. In a fresh consumer project, add the exact release and verify its files
   and imports. Restore it from the saved lock in a second checkout.

For an update to the same shared bundle, use a full current checkout or stage
only the owned entries with `--partial --base <snapshot>`. Review the dry run
with the same base before pushing. If the parent moved, reapply the edits to
the new current version and check again.

See the [publishing guide](../reference/docs-bundles-publish.md),
[entry checks](check-and-deps.md), and
[consumer workflow](use.md).

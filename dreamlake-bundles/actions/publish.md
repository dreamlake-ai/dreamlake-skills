# Build and publish a bundle

For a workspace member, sync before building and dry-run the complete
member. If an upstream member has no matching published version, identify
it and publish it first when authorized. Check the resolved pins in the
consumer and verify the source still uses the intended local references.
Never substitute the latest version to clear a mismatch.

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

For a customer handoff with runnable examples, put the walkthroughs, render
scripts and their Python helpers under `examples/` in the customer source repo.
Point them at the files restored by `dl bundle sync`. Stage the model, motion,
materials and approved preview media once. For example, two walkthroughs can
inspect and render one `scenes/bench/` entry with media under `docs/bench/`.

Add a short root README that names the entry a reader should open first.
For entry-specific setup, place the entry README and any referenced media
inside that entry's declared closure. Include the containing directory in
`uses` (for example, `docs/bench/`) when staging the Markdown and its media
together. Check the installed versions before using browser README variables
or directives. Follow the publishing guide's
[release README example](../reference/docs-bundles-publish.md#write-release-readmes-and-add-media)
and the product reference's [README syntax](../reference/docs-bundles-reference.md#bundle-readmes).
Review the staged Markdown and media with the release audience in mind.

When the bundle has more than one family of entries, group them. Add
`collections` to `bundles.json`: a list of `{name, title, description, items}`,
in display order, with items such as `#jar-cherry` or `#jar-*`. Attach the
artifact or memo that explains the bundle with `resources`, a list of
`{kind, ref}`. Every reader of the bundle can read these refs in `bundle.json`,
so ask before you attach a private resource to a public bundle. Read the fields at
<https://docs.dreamlake.ai/bundles/reference#collections-and-resources>.

```bash
dl bundle check "$payload#arm"
dl bundle push "$payload" --namespace your-team --name tabletop --release v1.0.0 --dry-run
```

1. Check each changed entry against its declared closure. Run the simulator
   or framework validation too. For a Python task, install the staged wheel,
   explicitly initialize the backend, then reset and step the task.
2. Review the staged file list, namespace, bundle name, release tag and
   reported changes. Review any layout warnings. Keep local environments,
   caches, and unrelated generated files out of the release. List candidate
   example and test files before publishing:

   ```sh
   find "$payload" -type f \( -path '*/examples/*' -o -path '*/tests/*' -o -name '*.py' \) -print
   ```

   Check each candidate against the entry's runtime requirements. Move
   sample renderers and test harnesses into the repo. Keep any backend or
   task code needed to run the published entry.
3. Publish the reviewed payload when authorized. Replace `--dry-run` with
   `-m 'Describe the change'`. Keep previews enabled for renderable model
   entries. Record the namespace and bundle slug, then read back the immutable
   version and qualified entry ref for the handoff. Attach a reviewed image
   for any entry that cannot render automatically. Run the exact-snapshot
   [release readiness check](../reference/cli-bundles-reference.md#bundle-readme-and-thumbnail-readiness)
   when supported. Use a regular entry closure check as well.
4. Open the released README from the intended audience's account. Follow an
   entry link and open each declared image and video. In a fresh consumer
   project, add the exact release and verify its files and imports. Restore
   it from the saved lock in a second checkout.

For an update to the same shared bundle, use a full current checkout or stage
only the owned entries with `--partial --base <snapshot>`. Review the dry run
with the same base before pushing. If the parent moved, reapply the edits to
the new current version and check again.

See the [publishing guide](../reference/docs-bundles-publish.md),
[entry checks](check-and-deps.md), and
[consumer workflow](use.md).

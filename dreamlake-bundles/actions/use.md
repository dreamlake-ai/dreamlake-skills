# Use a bundle in a project

From the consumer root, add the exact entry you intend to use:

```bash
ref='example-lab/tabletop@v1.0.0#pick-block:mjlab'
dl bundle add "$ref"
git diff -- bundles.json bundles.lock.json
```

Read the path printed by the CLI and verify the model or task files there.
Commit `bundles.json` and `bundles.lock.json`. If this checkout also publishes
entries, keep their settings in the same `bundles.json`. Ignore the
materialized download directory. On a fresh checkout, run `dl bundle sync`
to restore the lock. For an older two-manifest checkout, see
[migration](init.md#migrate-an-existing-checkout).

Install a shipped wheel into the consumer's Python environment. If the
entry declares an installer, review its steps, then run
`dl bundle install "$ref"` explicitly. Call native task registration when
the entry requires it. Smoke-test the import or simulator load.

To upgrade, choose an exact version, the latest snapshot, or the highest
stable release. Run one of these commands:

```bash
dl bundle update 'example-lab/tabletop@v1.1.0#pick-block:mjlab'
dl bundle update 'example-lab/tabletop#pick-block:mjlab' --latest
dl bundle update 'example-lab/tabletop#pick-block:mjlab' --stable
```

Review the new exact pin and lock diff, then rerun the smoke test. Unlink local overrides before upgrading or verifying
a published release. To roll back, restore the tracked manifest and lock and
sync again.

Use [pull](pull.md) for a standalone download and [remix](remix.md) for
changes you intend to release. See the [consumer guide](../reference/docs-bundles-use.md)
for paths and upgrade examples.

# Remix a Bundle

```bash
upstream='example-lab/tabletop@v1.0.0'
dl bundle cat "$upstream"
```

1. Identify the exact upstream release and entries. Open the source link.
   For a missing or stale link, search GitHub by owner, Bundle and entry.
   Match the manifest and revision before editing a separate checkout.
2. If the source is unavailable, run
   `dl bundle pull "$upstream" -o ./bundle-authoring/tabletop-remix`.
   Start with the full release. Keep consumer pins and wheels intact.
3. Check redistribution terms on the code, models and textures. Preserve
   [licenses and notices](../reference/docs-bundles-cookbook.md#share-license-files).
   Resolve unclear permissions before publishing. Credit the authors and
   record the upstream pins and changes in the README.
4. Choose the derivative’s namespace and name. Update paths and manifests.
   [Pin reusable assets](compose.md) when they can stay upstream.
5. [Test local changes](develop.md) in a separate consumer. Review the
   destination, files and [attribution](../reference/docs-bundles-publish.md#licensing-and-attribution)
   in the dry run. [Publish](publish.md) when authorized, remove local
   overrides and verify the released entry.

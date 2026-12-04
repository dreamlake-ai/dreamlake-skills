# Remix a bundle

Use this when you want to change someone else's release and publish a derivative under your own namespace.

1. Identify the exact upstream bundle release and entries you plan to reuse. Open the source-repo link in the bundle listing. If the listing has no link or it is stale, search GitHub by the bundle name, namespace or owner, and entry names. Confirm the repository by comparing its manifest, entry names, and release tag or commit. Fork or clone the source into a separate authoring checkout, or pull updates in an existing checkout. Use the revision that built the release when reproducing it.
2. If source is unavailable, pull the full release into a new authoring directory. Treat installed dependencies and entry-only pulls as read-only inputs. An installed wheel alone does not replace the upstream build source.
3. Inspect the upstream manifests, license and notice files. Check the redistribution terms for the files you carry over, including code, models, meshes, and textures. Preserve the applicable licenses and notices. Record the upstream authors, exact release or entry refs, and your changes in the README. Public visibility alone grants no redistribution permission. Resolve unclear terms before publishing.
4. Set a new bundle name and pass your own namespace explicitly when publishing. Keep relative paths intact, update the affected entry definitions, and leave independent assets pinned as dependencies when you can use them as published.
5. Validate from the authoring checkout. Test the candidate in a separate consumer project. Use a local bundle link to test model paths against the existing pin and an editable install to test Python imports. Remove those overrides before you smoke-test the release.
6. [Build and publish](publish.md) to the derivative's namespace. Check that the dry run targets the new bundle and that the staged README and notices are present.

```bash
upstream='example-lab/tabletop@v1.0.0'
dl bundle cat "$upstream"
dl bundle pull "$upstream" -o ./bundle-authoring/tabletop-remix
```

Use the released CLI's manual workflow. Record attribution in the source and staged README. Use the documented `attribution` field for bundle- or entry-level credit when useful. See [licensing and attribution](../reference/docs-bundles-publish.md#licensing-and-attribution) and [local development](develop.md).

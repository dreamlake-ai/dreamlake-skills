# Add a bundle dependency

```sh
dl bundle add --help
dl bundle add "$entry_ref"
git diff -- bundles.json bundles.lock.json
```

1. Identify the consumer project and the selected entry. Ask which backend to use if the task offers several and the user gives no preference or default. Run from the project root. Quote the ref.
2. Read the reported local paths and check that the requested files are there. For a new project, also inspect the untracked manifest and lockfile.
3. Keep the manifest and lockfile together in Git. Keep downloaded files out of Git. Preserve the project's existing paths and explicit targets.
4. To restore a checkout, run `dl bundle sync --locked`. To change a pin, use `dl bundle update --help` and run the selected update. Review the manifest and lock diff before reporting the new version.
5. For a task the user wants to install, inspect the selected implementation's local installation steps. Run `dl bundle install "$entry_ref"` explicitly, then follow the native launch instructions. Report installation and a successful framework smoke check separately.

Use `dl bundle pull "$entry_ref" -o "$destination"` when the user only wants a download. Use the [bundle-publish action](bundle-publish.md) to change authored source. If a project command is absent, check the executable and version via [setup](setup.md). Use the Python SDK only for explicit SDK integration or a documented capability gap.

Read the [bundle guide](../reference/docs-bundles.md) for the product workflow and the [CLI bundle guide](../reference/cli-bundles.md) for commands and flags.

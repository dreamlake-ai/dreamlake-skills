# Add a bundle dependency

```sh
dl bundle add --help
dl bundle add "$entry_ref"
git diff -- bundles.json bundles.lock.json
```

1. Identify the consumer project and the selected entry. Ask which backend to use if the task offers several and the user gives no preference or default. Check for a declaring workspace root. Run from the consuming member when adding a member dependency, or from the project root for a project dependency. Quote the ref.
2. For a workspace, confirm local development is intended before choosing a workspace reference. Keep exact release pins intact. Review the consuming manifest and the shared root lock together. Use `dl bundle why` to trace a shared dependency. Read the reported local paths and check that the requested files are there. For a new project, also inspect the untracked manifest and lockfile.
3. Keep the manifest and lockfile together in Git. Keep downloaded files out of Git. Preserve the project's existing paths and explicit targets. If the project
   also publishes entries, keep the publish settings alongside the dependency
   pins in `bundles.json`.
4. To restore a checkout, run `dl bundle sync`. To change a pin, use `dl bundle update --help` and run the selected update. Review the manifest and lock diff before reporting the new version.
5. For a task the user wants to install, inspect the selected implementation's local installation steps. Run `dl bundle install "$entry_ref"` explicitly, then follow the native launch instructions. Report installation and a successful framework smoke check separately.

For installable Python code, follow the entry's documented install method. If it ships a wheel, install the wheel from the downloaded entry into the consumer environment. During source development, use the source repo's build step and an editable install when supported. Smoke-test the same import from both environments. For a clean consumption check, start with an empty directory and let `dl bundle add` or `dl bundle sync` materialize the entry.

When the user wants a local bundle checkout to stand in for a pinned entry,
check that `dl bundle link --help` is available. Prepare the checkout's model
and dependency files, link the existing pin, and verify that the consumer
opens the local model with its original relative paths. Check that the
tracked manifest and lock are unchanged. Unlink before upgrading the pin or
testing the published files again.

Use `dl bundle pull "$entry_ref" -o "$destination"` when the user only wants a download. Use the [bundle-publish action](bundle-publish.md) to change authored source. If a project command is absent, check the executable and version via [setup](setup.md). Use the CLI for routine bundle operations. If the user explicitly requests an SDK integration, use the documented API for their SDK version. The SDK can also fill a documented CLI gap.

Read the [bundle guide](../reference/docs-bundles.md) for the product workflow and the [CLI bundle guide](../reference/cli-bundles.md) for commands and flags.

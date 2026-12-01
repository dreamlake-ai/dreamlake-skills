# Author and publish a bundle

```sh
dl bundle init --help
dl bundle check "$workspace#$entry"
dl bundle push "$workspace" --namespace "$namespace" --dry-run
```

For a new bundle, initialize the workspace. For an update, start with the full pinned source tree. Work in an editable directory separate from the consumer's downloads.

1. Inspect the entry's declared files and dependencies. Keep relative model and layer paths intact. For a task, inspect its bundled source and backend entry. Check that any Python backend path and component refs resolve.
2. Test the entry in isolation with the simulator or framework it uses. For a runnable task, exercise registration, reset, and a step through the native launch path.
3. Review the dry-run changes before pushing. Verify the intended namespace and bundle identity. With authorization to publish, run `dl bundle push` using the reviewed workspace.
4. Verify the new pin by pulling the published entry into a fresh location. Inspect its entry and preview. For an entry with a renderable model, include a thumbnail in the release workflow and use `dl bundle preview --help` for a missing preview. Report any preview still pending.

Use the [bundle-project action](bundle-project.md) to add the published pin to a consumer project. Use the Python SDK only for explicit SDK integration or a documented capability gap.

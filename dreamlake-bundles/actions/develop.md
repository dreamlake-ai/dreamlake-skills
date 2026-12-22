# Develop a Python bundle

Prepare the authoring checkout, then run the editable install inside the
consumer's Python environment.

```bash
uv pip install -e '../tabletop'
```

Import the package normally. When a framework requires task registration,
call the registration function from the consumer before looking up the task.
Run one reset and one step through the native framework. For a learning task,
check observation and action shapes, the control rate, and sensor frames.

If the app also opens files from a pinned bundle path, prepare the complete
local payload and link the existing pin from the consumer root:

```bash
dl bundle link "$ref" ../tabletop/dist/tabletop
dl bundle sync
# Run the consumer with the local payload.
dl bundle unlink "$ref"
```

Check that the project manifest and lock remain unchanged. A bundle link
changes file resolution. The editable install changes Python imports.
Restore the released wheel as well when testing the published version again.

Review [build and install hooks](../reference/docs-bundles-develop.md#build-and-install-hooks)
and their argument arrays before running code. Keep generated wheel inputs
in the author build. Verify [task registration](../reference/docs-bundles-develop.md#bundle-a-learning-task)
in the consumer.

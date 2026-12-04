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

| Explicit command | Hook |
| --- | --- |
| `dl bundle build` | `build.preBuild` prepares author-side inputs before uv builds the wheel. |
| `dl bundle install` | `install.preInstall` prepares the consumer before `install.command` runs. |

Read hook argument arrays before running them. A failed hook stops the
sequence. Push, add, and sync leave build and install execution to the
explicit commands. Put generated wheel inputs in the author build.

See [Python development](../reference/docs-bundles-develop.md) and
[learning tasks](../reference/docs-bundles-learning-tasks.md).

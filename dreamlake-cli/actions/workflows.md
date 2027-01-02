# Push or list a workflow spec

To stream a run or show a past session on the canvas, use the live or recover
action of `dreamlake-workflows`.

Writing or validating a WorkflowSpec, fixed templates and the review after
publishing belong to `dreamlake-workflows`. This action covers only the CLI
push and listing of an existing spec file.

```bash
dl workflow --help
dl workflow push ./workflow.json
dl workflow list
```

Inspect the spec schema and validate before pushing, and do not treat a
successful push as a workflow run. See [workflows](../reference/cli-workflows-push.md)
for spec shape, namespace and run-trace commands.

An owned Workflow mount is unsupported by both Project stream versions. Review
foreign mounts and any incoming-mount dispositions in [projects](projects.md).

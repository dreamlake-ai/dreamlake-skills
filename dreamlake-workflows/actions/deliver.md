# Deliver a prepared spec

Write the validated spec to `<name>.workflow.json` (pretty-printed, two-space
indent). Check it against the bundled JSON Schema
[`assets/schema.json`](../assets/schema.json); use a JSON Schema validator
when available. The CLI performs both schema and graph validation before any
network request ([reference/cli-workflows-push.md](../reference/cli-workflows-push.md)).

A generated spec is the deliverable when the user asked to design or generate
it. If the user also explicitly asks to publish, continue with
[publish](publish.md). Do not push as an assumed part of generation. The
standalone CLI is supported; the Python package provides the SDK, not the
CLI. Check `dl workflow --help` for current syntax.

When handing over an unpublished file, summarize stages, node-family choices
and reasons, human gates, and assumptions about available UDFs or queues. Mark
assumed names for user verification.

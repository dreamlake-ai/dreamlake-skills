<!-- generated from https://cli.dreamlake.ai/workflows/push.md at 0.229.0 ca54989a; do not edit -->

# Push a saved workflow

`dl workflow push` publishes a graph that can run again. A `WorkflowSpec v1` JSON
file describes its stages, nodes and edges. See
[what a spec is made of](https://docs.dreamlake.ai/workflows), or
[let your agent write it](https://cli.dreamlake.ai/workflows/skill).

## Push a spec

```bash file="terminal"
dl workflow push ./grasp-pipeline.workflow.json
```

The `.workflow.json` (or `.json`) suffix is optional, so
`dl workflow push ./grasp-pipeline` finds the same file.

The workflow name comes from the spec's own `name` field. `--name` overrides
it, which is how you push one spec under two names.

Every push appends a new version. The command prints the version it wrote.

## Validation

The CLI checks the spec on your computer before it uploads anything.

Two layers run:

1. **The form** — is every field there, and does it have the right type? Python SDK 0.67.0
   is too old for `presentation.clips` and rejects it.
2. **The graph** — do the two ends of each line fit together, does every switch cover all
   its cases, and is there no loop?

```text file="output"
spec failed validation (3 problem(s)):
  - nodes/0: Instance does not have required property "title".
  - nodes/0: is not valid under any of the given schemas
  - stages/0: Instance does not have required property "title".
```

Each line names the place in the file and what is wrong there.

## Managing workflows

```bash file="terminal"
dl workflow list
dl workflow show grasp-pipeline
dl workflow update grasp-pipeline --description "..." --tags a,b
dl workflow delete grasp-pipeline     # soft — version history survives
```

You cannot undo `workflow delete`. A new workflow can then take the same name.

`workflow create` and `workflow update --file` handle a separate,
script-based workflow format. They are unrelated to `push` and do not share
its versioning.

## Run traces

These are for the process executing a workflow, not for day-to-day use.

```bash file="terminal"
dl workflow push-run grasp-pipeline ./wf_abc123.json
dl workflow watch-run grasp-pipeline ./wf_abc123.json --interval 5
```

`push-run` sends one snapshot. `watch-run` keeps sending them until the run
leaves the `running` state, then sends a final one.

Snapshots are reduced to fit the server's body limit. When a run is large,
free-text previews are capped and older log lines are dropped first; the
status, the phase and agent skeleton, and the run totals always survive.

> **Note:** Like `artifact push`, `workflow push` brokers scoped credentials and writes
> the spec to object storage itself. The spec never passes through the API
> server.

## Moving a Project

A Project that refers to a workflow cannot be [moved as a whole](https://cli.dreamlake.ai/projects#move-a-whole-project-and-its-supported-resources).
Workflows cannot change owner yet. Do not leave the workflow out of the request
or copy it to get around this.

## Hold wires together

When many edges run side by side, a clip holds them together as one ribbon. Put clips
in `presentation.clips` of the spec:

```json file="grasp-pipeline.workflow.json"
{
  "presentation": {
    "clips": [
      {
        "id": "grip-wires",
        "edgeIds": ["rim", "base"],
        "x": 220,
        "y": 96,
        "expanded": true
      }
    ]
  }
}
```

- `id` — unique in the spec.
- `edgeIds` — two or more edges of the spec. An edge may pass through several clips. A
  repeated or unknown ID in one clip fails validation.
- `x`, `y` — the position on the horizontal canvas. The vertical view swaps them.
- `expanded` — optional. Whether the clip starts open.

You can save a moved clip as a new version. Clips change only the picture: the server
removes them before the workflow runs. A v1 spec can leave out `presentation`.

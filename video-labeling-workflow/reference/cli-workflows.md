<!-- generated from https://cli.dreamlake.ai/workflows.md at 0.202.10 1936b3d4; do not edit -->

# Workflows

A workflow has two sides, and they use different commands:

- **The spec** — a `WorkflowSpec v1` JSON document describing stages, nodes,
  and edges. Managed with `workflow push`.
- **The runs** — traces produced while a workflow executes. Sent with
  `workflow push-run` and `workflow watch-run`.

## Pushing a spec

```bash file="terminal"
dl workflow push ./pipeline.workflow.json
```

The `.workflow.json` (or `.json`) suffix is optional, so
`dl workflow push ./pipeline` finds the same file.

The workflow name comes from the spec's own `name` field. `--name` overrides
it, which is how you push one spec under two names.

Every push appends a new version. The command prints the version it wrote.

## Validation

The spec is validated locally, before anything is uploaded. An invalid spec
costs you nothing but the error message.

Two layers run:

1. **The JSON Schema** — required fields, types, and the shape of each node
   family. The standalone CLI and server include `presentation.clips` in their
   v1 schema. The schema bundled with Python SDK 0.67.0 rejects that field
   when its JSON Schema validator is installed. This also affects workflows
   applied through that version of the Python writer.
2. **Graph rules** a schema cannot express — type compatibility across edges,
   fan-in legality, switch case coverage, and acyclicity.

```text file="output"
spec failed validation (3 problem(s)):
  - nodes/0: Instance does not have required property "title".
  - nodes/0: is not valid under any of the given schemas
  - stages/0: Instance does not have required property "title".
```

A failed `oneOf` reports one line rather than listing what each alternative
wanted. A compute node is not "missing `sampler`" — it simply is not a
sampler.

## Managing workflows

```bash file="terminal"
dl workflow list
dl workflow show my-flow
dl workflow update my-flow --description "..." --tags a,b
dl workflow delete my-flow          # soft — version history survives
```

With a server that includes the dreamlake-workspace #1343 fix (not yet
released), `workflow delete` also removes the workflow from every project it
was filed in. There is no restore; a new workflow with the same name can then
take its place.

`workflow create` and `workflow update --file` handle a separate,
script-based workflow format. They are unrelated to `push` and do not share
its versioning.

## Run traces

These are for the process executing a workflow, not for day-to-day use.

```bash file="terminal"
dl workflow push-run my-flow ./wf_abc123.json
dl workflow watch-run my-flow ./wf_abc123.json --interval 5
```

`push-run` sends one snapshot. `watch-run` keeps sending them until the run
leaves the `running` state, then sends a final one.

Snapshots are reduced to fit the server's body limit. When a run is large,
free-text previews are capped and older log lines are dropped first; the
status, the phase and agent skeleton, and the run totals always survive.

> **Note:** Like `artifact push`, `workflow push` brokers scoped credentials and writes
> the spec to object storage itself. The spec never passes through the API
> server.

## Project ownership-transfer boundary

Project sharing and attachment support do not make a Workflow transferable.
Workflow references still block the entire [`project move`](https://cli.dreamlake.ai/projects#move-a-whole-project-and-its-supported-resources)
request. That workflow includes owned Memos, Artifacts and Envs with the matching
client/backend; Source, Workflow, Annotation and structural content remain
unsupported. Do not omit a Workflow from a mixed manifest, silently detach it,
or copy/delete it to report a partial transfer as complete. No standalone
Workflow transfer is added.

## Saved URLs

Use [Links](https://cli.dreamlake.ai/links) to save web and DreamLake URLs as ordinary files in Projects, Sources, and Bindrs. The guide
covers list, add, read, update and remove commands, immutable resource IDs,
creation recovery, version conflicts, and the TypeScript API.

### Shared ribbon clips

A v1 document can include `presentation.clips`. Each clip identifies two or more existing edges and its position in horizontal canvas coordinates. The vertical view swaps the axes. `expanded` optionally records the initial display state. Moving a clip or inspecting one of its edges can be saved as a new document version. The scheduler receives the original nodes and edges after the server removes presentation metadata.

```json
{
  "presentation": {
    "clips": [
      {"id": "summary-wires", "edgeIds": ["counts", "totals"], "x": 220, "y": 96, "expanded": true}
    ]
  }
}
```

A clip ID is unique within a document. An edge may pass through several clips. Duplicate or unknown edge IDs within a clip fail validation. Existing v1 documents can omit the entire presentation object.

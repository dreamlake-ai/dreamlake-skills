# Publish a WorkflowSpec

```bash
dl workflow push <file.workflow.json> [--namespace <slug>]
```

The CLI validates the schema and graph locally before any network or version
write. Report the version, graph counts, and canvas URL. For rejected specs or
version questions see [recover-validation](recover-validation.md). This action
publishes a prepared spec; it does not design workflow graphs
([design](design.md)).

## Procedure

**1. Check the destination.** Use the requested namespace when supplied.
Otherwise run `dl namespace status` from the workflow directory and check
the effective namespace and its source. Use `dl namespace list` if you need
to disambiguate the intended workspace. Once the destination is clear, pass
it explicitly to the push.

**2. Push.** The CLI validates against the WorkflowSpec schema *and* the graph
rules before any network call. Invalid JSON or failed local validation leaves
remote state unchanged and consumes no version.

```bash
dl workflow push "$WORKFLOW_FILE" --namespace "$NAMESPACE"
```

Success prints the version, shape, and canvas URL:

```
workflow:  <name> v1 · 5 stages · 8 nodes · 9 edges
✓ pushed <name> v1
  open:  https://dreamlake.ai/<namespace>/workflows/<name>
```

**3. Report to the user**: the version, the node/edge counts (so they can see
the shape matches what was described), and the URL as a clickable link. Tell
them the page has a **Run** button and that node states light up live on the
canvas while it executes. Flags and management commands:
[reference/cli-workflows-push.md](../reference/cli-workflows-push.md).

## Project-derived access

The backend and Web update are released. CLI Project attachment commands require
0.62.0 or later; Python Project support requires SDK 0.29.0 or later. Check
installed versions separately from server support.

The released Project-sharing backend allows explicit Project READ to read attached
Workflow specs and WRITE/ADMIN to register supported spec updates. The public
Workflow catalog follows its independent metadata policy; public Project
visibility does not authorize private spec content. Project grants do not
authorize execution, host/secret access, catalog management or ownership transfer.
Do not infer permission to use Run from permission to publish a content version.
Project-only uploads require scoped temporary credentials; an unsafe broker mode
returns `DELEGATED_UPLOAD_UNSUPPORTED` (403).
See [reference/docs-workflows.md](../reference/docs-workflows.md).

For a new Project attachment, require independent resource sharing-management
authority and actual Project WRITE/ADMIN; ordinary organization-member READ or
public Project visibility is insufficient. Grouping an already-live attachment
into a Bindr of that same Project needs Project write authority and resource
readability, without sharing it again. Use the server's current `canBind` result,
not a role guessed from membership. See
[reference/docs-api-project-queries.md](../reference/docs-api-project-queries.md).

## Whole-Project transfer

An owned Workflow mount blocks the streaming Project move. Review foreign
mounts and their dispositions in the `projects` action of `dreamlake-cli`.

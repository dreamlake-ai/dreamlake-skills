<!-- generated from https://cli.dreamlake.ai/runnable-api.md at 0.213.0 dc94cac2; do not edit -->

# Runnable registry API

All routes are authenticated and namespace-scoped under
`/namespaces/{namespace}`. Server permissions remain authoritative.

| Method / path | Purpose |
| --- | --- |
| `GET/POST /repos` | List/register a repository pointer. |
| `GET /repos/{repo}` | Read a repository by ID or name. |
| `GET/POST /repos/{repo}/snapshots` | List/register immutable archive pointers. |
| `GET/POST /runnables` | List/register a mutable definition head. |
| `GET/PATCH /runnables/{runnable}` | Read/save a definition. |
| `GET/POST /runnables/{runnable}/versions` | List/register immutable source versions. |
| `GET /runnables/{runnable}/versions/{sha256}` | Read exact source bytes and version metadata. |
| `GET/POST /runnables/{runnable}/executions` | List/register immutable execution bindings. |
| `GET /runnables/{runnable}/executions/{digest}` | Read one complete binding by its full execution digest. |

## Execution bindings in TypeScript and Embr

The API already stores execution bindings. The typed client methods below are
available in CLI/TypeScript SDK **0.197.0** or newer; check your installed package before using them.
A source version identifies one module. An execution binding additionally pins
its repository snapshot, complete archive, entrypoint, locked runtime and runner.
An invocation is an attempt to execute that binding; registration does not run it.

```typescript
import {createClient} from '@dreamlake/dreamlake-cli/api';

const client = createClient({remote: 'https://api.dreamlake.ai', token});
const runnables = client.runnables('acme');
const {executions} = await runnables.executionBindings('recipes.process');
const pinned = await runnables.executionBinding('recipes.process', executionDigest);
// Only when asked to register this already-prepared binding:
const stored = await runnables.registerExecution('recipes.process', {
  binding: pinned.binding, executionDigest: pinned.executionDigest,
});
```

Supply your configured bearer and the full lowercase digest returned by a prior
bind/registration. The listing returns at most 200 records, newest first; it has
no pagination and must not be presented as a complete history. An exact read
can find a known older digest even when it is outside that listing.
`RunnableExecutionRecord` retains the returned `canonical` bytes and typed
`binding`. The client does not silently select the first/latest binding.

Registration validates existing references on the server and is idempotent by
canonical content. The optional expected digest must match. It does not upload
the archive, install dependencies, choose a host, submit an attempt or retry a
failed mutation. A different binding creates a different digest. Current
Runnable/read and registration permissions still apply; these endpoints expose
private code/runtime metadata and are not partner run-only APIs. See
[bound executions](../bound-execution/) for preparation and receipts. New attempts are switched
off; use a [function run](https://docs.dreamlake.ai/lakeshore/function-runs) to run a function.

Embr discovers these canonical routes with `dreamlake_resource_api_discover`.
Read a binding using the returned `dreamlake_resource_api_read` operation.
In the matching gateway release, registration uses `dreamlake_resource_api_write`;
attempt submission retains `dreamlake_resource_api_control`. Always inspect the
discovered operation and required scope rather than hard-coding its opaque ID.
The gateway calls the same authenticated API and does not grant host or code
access. Older gateway releases may classify registration as control.

For Python, use `DreamLakeClient.runnables.execution_bindings`,
`execution_binding` and `register_execution` in **Python SDK 0.70.0** or newer;
the same routes, exact digest and no-launch boundary apply. See the
[Python SDK example](https://github.com/fortyfive-labs/dreamlake/blob/main/docs/api/runnables.md#immutable-execution-bindings).

Snapshot registration is idempotent by repository plus commit. Source registration
is idempotent by runnable plus SHA-256 of source. A 200 existing receipt is not
permission to overwrite it; compare requested fields. No source-version delete
endpoint exists. Registry heads have a soft-delete API; a permanent-release
retention policy must be reconciled before exposing deletion as a release action.

UDF example:

```json
{"module":"recipes","qualname":"add","kind":"udf",
 "metadata":{"repo_id":"REPO_ID","snapshot_id":"SNAPSHOT_ID",
 "source_file":"tasks/math.py","entrypoint":"tasks.math:add"}}
```

Agent example:

```json
{"module":"recipes","qualname":"triage","kind":"agent",
 "markdown":"Inspect {{ target }}.",
 "metadata":{"agent":{"projects":["research"],
 "arguments":[{"name":"target","type":"string","required":true}],
 "context":[{"kind":"repo","repo":"udf-recipes","snapshot":"SNAPSHOT_ID","mode":"ro"}]}}}
```

Agent prompts, README templates (`metadata.readme`), and runtime configuration
are editable draft fields. PATCH accepts `expectedUpdatedAt` and rejects stale
updates. Publishing captures the complete definition separately from executable
source versions. Context references never grant access.

## Whole-agent versions

Available in CLI and TypeScript SDK 0.130.0+ with the definition-version backend.

```bash cli-help="runnable definition publish"
dl runnable show Reviewer --namespace team --json
# Use updatedAt from the draft you reviewed:
dl runnable definition publish Reviewer --namespace team --expected-updated-at 2026-11-16T12:00:00.000Z --label v1
```

```bash cli-help="runnable definition list"
dl runnable definition list Reviewer --namespace team --page 1 --page-size 20
```

```bash cli-help="runnable definition show"
dl runnable definition show Reviewer DEFINITION_SHA256 --namespace team
```

```bash cli-help="runnable definition activate"
dl runnable definition activate Reviewer DEFINITION_SHA256 --namespace team --expected-updated-at 2026-11-16T12:00:00.000Z
```

Replace the example timestamp and hash with current returned values. Every command
emits JSON. Publish captures and activates the saved draft. Activate selects a
previous immutable release and preserves the draft. Stale writes return 409;
read current state before retrying. Optional labels are display names; hashes
identify content. Identical definitions reuse the original release and label.

```typescript
const agents = client.runnables('team');
const draft = await agents.get('Reviewer');
const release = await agents.publishDefinition(draft.id, {
  expectedUpdatedAt: draft.updatedAt, label: 'v1',
});
const history = await agents.definitionVersions(draft.id, {page: 1, pageSize: 20});
const frozen = await agents.definitionVersion(draft.id, release.version);
const current = await agents.get(draft.id);
await agents.activateDefinition(draft.id, release.version, {expectedUpdatedAt: current.updatedAt});
```

These wrap `/runnables/{id}/definition-versions` (GET history, POST publish),
`/definition-versions/{hash}` (GET detail), and
`/definition-versions/{hash}/activate` (POST). `publishedDefinitionVersion` points
to the active release. Existing `/versions` and `latestVersion` still refer to
executable source. Release bodies include frozen prompts and source revisions;
current source permissions are checked on every detail read and execution.

For built-in execution, `client.agent.definitions(namespace, {view: 'draft'})`
selects drafts explicitly; omission prefers published releases and supports
unpublished legacy agents. Pass a catalog selection's `id`, `revision`, and
`version` as `agentDefinition` to `client.agent.chat`. See
[agent authoring](https://docs.dreamlake.ai/agents/authoring) for snapshot scope,
limits and access behavior.

## Execution vocabulary

A repo names the code project; a snapshot pins a tree; a UDF/agent identifies
what to invoke; a run identifies one execution. The proposed bundle runnable
reuses repo/snapshot records and adds an execution entrypoint. Relaunch must
record the snapshot, resolved runtime, inputs, target, and resource versions.
Do not substitute declaration snapshot IDs for execution-control-plane snapshot
IDs; those APIs currently have separate records.

## Nymph, hosts, and Jobs

Keep these receipt types distinct:

| Execution path | Identity / evidence |
| --- | --- |
| [Function run](https://docs.dreamlake.ai/lakeshore/function-runs) (Python SDK) | Run ID; the queue's scheduler picks a worker with free resources. |
| `dl run --target` | Managed host-run receipt; selects a host and exact enrollment when required. |
| `dl jobs register/report` | External job observation; not proof that DreamLake launched or verified the process. |
| Provider worker provisioning | Durable provisioning request; acceptance is not workload readiness. |

A future unified execution receipt needs `execution_kind`, typed linked IDs,
requested placement and resolved worker/enrollment. Relaunch creates a new
execution with fresh authorization, capability/readiness checks and a new request
identity. Recovering the same uncertain submission must reuse its original
identity and exact payload. Retiring, archiving or revoking a host cannot delete
retained runnable code. Code retention after repository deletion remains an
explicit policy decision for receipts that outlive the repository.

## Workflow composition

A workflow version retains its orchestration program or graph and a dependency
lock of exact UDF versions. A workflow run is one execution of that version;
its receipt links each node/call to the resulting invocation or host-run ID.
Changing a UDF must not change an existing workflow version.

Existing interfaces are distinct:

| Representation | Command | Current behavior |
| --- | --- | --- |
| JavaScript program | `workflow create NAME --file workflow.js`; `workflow update NAME --file workflow.js` | Creates script-based workflow versions. |
| WorkflowSpec v1 graph | `workflow push workflow.json` | Validates schema/graph rules and uploads a new version through its separate storage path. |
| Execution trace | `workflow push-run NAME wf_run.json` | Records an observed run; does not execute the workflow. |

The common pinned-UDF composition contract remains planned. It must retain exact
orchestration bytes/digest, full UDF hashes and entrypoints, input/output wiring,
runtime requirements, and verified delivery bindings. Resolve aliases or `latest`
before retaining a version. Script and graph histories are not currently joined;
do not interchange their version IDs. A `.dreamrc` workflow declaration requires
an explicit schema before implementation. See [workflows](https://cli.dreamlake.ai/workflows).

## Saved URLs

Use [Links](https://cli.dreamlake.ai/links) to save web and DreamLake URLs as ordinary files in Projects, Sources, and Bindrs. The guide
covers list, add, read, update and remove commands, immutable resource IDs,
creation recovery, version conflicts, and the TypeScript API.

## Rename or retire a runnable

These commands require a CLI build containing the head-management commands.
Use the exact name or full ID. A rename keeps the ID, module, qualname, filings
and immutable versions. Update callers that address the old name.

```bash cli-help="runnable rename"
dl runnable rename old-reviewer reviewer --namespace lab
```

Retirement archives the catalog entry. The name remains reserved and direct
ID reads remain available. Archiving does not revoke access or stop running jobs.

```bash cli-help="runnable update"
dl runnable update reviewer --retire --namespace lab
dl runnable list --include-retired --namespace lab
dl runnable update reviewer --restore --namespace lab
```

The CLI reads the head and sends a PATCH by ID with `expectedUpdatedAt`.
After a conflict, inspect the current record before deciding whether to retry.

For `dl declare`, a file containing `{"kind":"agent","name":"demo-bot"}`
keeps its plain name. The CLI fills in `agents` and `demo_bot` as the module
and qualname. Undotted session and UDF names default to `sessions` and `udfs`
respectively. Explicit module and qualname pairs and dotted names keep their
existing behavior. A file containing only a name requires
`--collection runnables` and defaults to UDF. Declaration creates a head only.

<!-- generated from https://docs.dreamlake.ai/agents/resource-tools.md at 0.1.455 b69f71c7d; do not edit -->

# Resource APIs in the built-in agent

For reusable runner configuration and revision-pinned launch tools, see
[Session environments](https://docs.dreamlake.ai/agents/session-environments).

The built-in agent's resource API catalog is collected from the
server's registered routes, including routes enabled by deployment flags. It
is not a separately maintained copy of the HTTP API.

The built-in agent can create **agent definitions**, which are first-class
runnables rather than sessions. Ask, for example:

> Create a Reviewer agent in my project, using this memo as its instructions
> and the Review skills folder as its optional skills.

`dreamlake_agents_create` accepts `name`, optional `namespace`, `description`,
`projects` and `tools`. Instructions are either `markdown`, or
`instructionNoteId` plus optional `skills` entries with `kind` (`note` or
`folder`) and `id`. The canonical runnable route checks the caller's resource
permissions and performs project filing. The result contains the runnable ID
and its Agents editor link; creation does not launch a session.

```json
{
  "name": "Reviewer",
  "markdown": "Review the requested change. Cite the files you inspected.",
  "projects": ["example-project"],
  "tools": ["dreamlake_notes_read", "dreamlake_resource_api_discover", "dreamlake_resource_api_read"]
}
```

## Organize saved sessions and agent definitions

Ask the built-in agent to link a saved session or an existing agent definition
to a project folder or Bindr. For example, “Link the review session to the
Drafts folder, then show me which agents and sessions are linked there.”

- `dreamlake_associations_list` takes `namespace`, `kind` and `id`. Start from
  `session`, `agent`, `folder` or `bindr`. Pass the returned `nextCursor` as
  `cursor` for another page. An optional `pageSize` selects 1–50 visible items.
- `dreamlake_associations_add` and `dreamlake_associations_remove` take the
  namespace, kind and ID of the session or agent, plus `targetKind`,
  `targetId`, `targetNamespaceSlug` and the destination `projectId`. Use the
  saved session ID or agent definition ID, even when you start from a folder.
  The destination must belong to the authorized project.

Start from the selected project. Writes require the agent's write tools and
a project where the caller can edit content. A turn pinned to a namespace
can list and change links only within that namespace. A refusal leaves the
current selection and permissions unchanged.

A successful add returns `linked: true`. Removal returns `linked: false`.
List the destination to check the result. You can only see links between
items you can already read. These tools cannot grant a project access to
session history, start a terminal or launch a linked agent.

See [folder and Bindr controls](https://docs.dreamlake.ai/workspaces#link-sessions-and-agents-to-folders-and-bindrs)
for the same actions in the browser.

## Accounts and namespaces

An account is the authenticated identity. A namespace selects the default resource
scope within that account's existing access. Switching namespace never signs in
as another user, moves a saved session, or creates a Project delegation.

| Operation | Built-in agent | Browser command | External agent with local CLI |
| --- | --- | --- | --- |
| Inspect identity | `dreamlake_auth_status` | `/auth status` | `dl auth status` |
| List saved logins | Reports one browser identity; local profiles are unavailable | `/auth profiles` explains the browser boundary | `dl auth profiles` |
| Switch account | `dreamlake_auth_switch` returns a sign-in link | `/auth switch` opens the authenticated sign-out/sign-in flow | `dl auth switch <profile>` |
| List namespaces | `dreamlake_namespace_list` | `/namespace list` | `dl namespace list` |
| Inspect namespace | `dreamlake_namespace_status` | `/namespace status` | `dl namespace status` |
| Select namespace | `dreamlake_namespace_use` with `namespace` | `/namespace use <namespace>` or `/su <namespace>` | `dl namespace use <namespace>` or `dl su <namespace>` |

The browser has one active login. Its account switch clears that login through
the existing identity-provider flow and asks you to sign in again. Saved server
conversations retain their original owner; return to that account to reopen
them. A handoff result has `status: "sign_in_required"` and
`accountChanged: false`; it is not proof that another account was activated.
Credentials and local CLI profile files never enter the server tool context.
CLI profile selection changes the local CLI configuration, not the browser login.

The namespace-use tool requires the turn's write capability. It checks current
membership and the exact conversation owner and active turn before saving the
selection. The current turn keeps its admitted identity and namespace; subsequent
turns use the selected namespace and recheck access. Namespace status reports
both `namespace` (this turn) and `nextTurnNamespace` (the saved selection).
After an uncertain switch response, read status before retrying. An Agent
definition remains bound to its own namespace; reselect the definition before
changing that scope. Scoped delegated credentials cannot change identity
or scope through these controls.

The corresponding authenticated API surfaces are:

- `GET /agent/identity`: credential-free caller ID, personal namespace,
  memberships, and browser sign-in handoff metadata. It never provisions an
  agent or lists local CLI profiles.
- `POST /agent/sessions/:id/namespace` with `{ "namespace": "fortyfive",
  "turnId": "the-active-turn-id" }`: saves the next-turn selection, returning
  `apiVersion: 1`, `namespace`, `appliesTo: "next_turn"`, `sessionId`, and `turnId`.
  A stale turn or foreign conversation cannot redirect ongoing work.
- `GET /agent/sessions/:id`: reads the owner's saved `actingNamespace`; callers
  starting an external agent turn may also supply `actingNamespace` directly
  to the existing chat API. Every admission independently checks membership.
  The response also says where the conversation came from: `createdVia` for the
  entry that first created it, and `turnSource` and `caller` on each user
  message (for example `web` and `human`). They are informational, grant
  nothing, and are absent on conversations saved before they were recorded.

The deployment can enable interactive built-in agent chat for individual
accounts outside the designated team. A personal namespace alone does not
enable chat. A response of `403 agent_team_access_required` on a signed-in
chat request means the account lacks access. Individual chat access grants
no organization membership, private Project access, DreamBot terminal sign-in
or Slack delegation. Resource APIs check the caller's own permissions.

## Start privately from a source

Deployments advertising `nativeSourceOrigin: 1` in
`GET /agent/capabilities` support a separate **New private conversation** action
on Memo, Artifact, Bindr and Bundle headers. **Here** uses the original agent
composer in the current workspace; **New tab** opens the source and that
composer together. Opening either creates only a local draft. It does not send,
create a server session, join the source conversation or change access.

The existing source avatar continues its source conversation. A message fork
keeps its selected conversation context. A new private source conversation
starts without either history, selected layout, other open sources or a quoted
selection. Its initial context is the canonical source reference and title;
content reads use the normal authorized tools. A source reference does not grant
access to the source, its Project or contained items.

`POST /agent/chat` accepts an optional strict `sourceOrigin` on a fresh private
session: `{ namespace, kind, id }` for `note`, `artifact` or `bindr`, or
`{ namespace, kind: "bundle", name, version }`. Artifact `id` is its public route
slug; Memo and Bindr IDs are canonical resource IDs. The server resolves and
pins a separate immutable resource ID, checks current read access on every send
and refuses replacement or retargeting. It replaces supplied page context with
the canonical reference. The acting namespace remains a separate authorized
native preference.

The owner's session response returns `sourceOrigin` with `version`, `source`
and `resourceId`. Resuming an existing unbound session cannot add this origin;
older Bundle conversations continue with their original behavior. A clean
launch keeps its own local draft and admitted-session pointer. A copied pointer
for another source is refused without sending or dropping the newer draft.

## Choose tool permissions

Open the **Permissions** popover in agent chat, or the matching control in
**Built-in agent** settings. **Read only** lets the agent inspect accessible DreamLake resources and connected accounts. It can draft text in the conversation. **Full access** enables changes and administrative tools within your existing permissions, including commands on authorized enrolled hosts and authorized actions in connected apps. The selected level applies to your next message. Your browser remembers the choice for your signed-in account across chat and settings.

With Full access, when you ask for a change to an identified Memo, such as the one you have open, the agent is instructed to edit it and read it back instead of showing a draft and asking whether to apply it. Ask for a draft, preview or suggestion to keep the result in chat. The agent should still ask when the target or intended result is unclear, and required approvals still apply.

Arrow keys move focus in the popover. Enter, Space or a click selects the level. Each call still requires the relevant Project permission, host permission or provider authorization. App tool policies can require approval or block an action. See [Connected agent apps](https://docs.dreamlake.ai/agents/apps).

## Compact tool discovery

Native web turns negotiate `webRunToolCatalogVersion: 1` with Embr before
admission. A supporting runtime receives three provider tools:
`dreamlake_tools_search`, `dreamlake_tools_describe`, and
`dreamlake_tools_invoke`. Search pages contain at most 12 authorized tool names
and short descriptions; describe returns the complete input schema and its
revision. Invoke requires that revision and the frozen catalog revision.
This reduces repeated schema declarations without removing canonical plugins.

A search with several keywords returns the tools that match all of them. If no
tool does, it returns the closest ones with `match: "partial"`. Other authorized
tools that match only some keywords are listed by name in `related` (at most 12;
`relatedOmitted` counts the rest), with a `note` that the result is not the full
tool list. `nextCursor` pages the main matches only. To confirm that a tool is
not offered in this turn, use an empty query and follow `nextCursor` to the end.
Tools outside the turn's permissions never appear in any of these fields.

Runtimes without this capability keep the existing canonical declarations.

The catalog is fixed before turn admission from the same scopes, agent
definition, browser capabilities and allowlist used by canonical dispatch.
Embr retains exact discovery results and schemas across rounds. Every response
must echo the admitted catalog identity; mismatches stop continuation. The
gateway resolves invocation back to the canonical plugin, retaining the actor,
call ID, current ACL/grant checks, browser lease, approvals and durable receipt.
Discovery itself grants no authority and creates no effect receipt.

Discovery and schema lookup consume ordinary tool calls. Complete requests,
including discovered schemas and history, remain subject to the existing size
and usage limits. Oversized exact schema results are refused, never truncated.
Bounded private-work profiles and delegated turns retain their existing schemas
and budgets; compact discovery does not activate private work or increase limits.

## API tokens

The agent can help with your [API tokens](https://docs.dreamlake.ai/api-tokens). It never sees one.

| You ask | The agent does |
| --- | --- |
| "Which API tokens do I have?" | Lists names, access, end dates and last use. The list contains no secrets. |
| "Revoke the nightly-eval token" | Revokes it, after you confirm |
| "Make a token for my evaluation script" | Gives you a link to **Settings → API tokens** with the name, bundles, Dash projects and end date filled in. You create the token there and copy it to where it is needed. |

Do not paste a token into the chat. If you did, revoke it. For GitHub Actions, the
agent should suggest a [trusted repository](https://docs.dreamlake.ai/lakeshore/cicd#trust-a-github-repository).

## Your own settings

Ask the agent about your settings, for example "is Slack chat set up?" or
"帮我开启 Slack 对话". It reads them with `dreamlake_owner_settings`, which returns
the following:

- whether your DMs to the DreamLake Assistant Slack app are answered, by whom,
  and what is missing;
- your DreamBot permission mode and the number of pending approvals;
- the tool access of the DreamBot connection;
- for each setting, the tool that changes it, if this conversation has that tool,
  or the step only you can take, with its link or terminal command.

With **Full access**, `dreamlake_slack_dm_set` chooses who answers your Slack DMs:
`dreambot`, `assistant` or `off`. It reads the setting, changes it, and reads it
back. It reports a change only when the read-back confirms it. Your DreamBot
permission mode applies as for any other tool call.

The whole **Settings → Connections** page is also available to the agent:
DM chat, @mention history, DreamLake data, and per-app access and tool policies.
`dreamlake_assistant_connections` reads it. `dreamlake_assistant_connections_change`
applies only narrowing changes and returns a private review link for everything
else. See [Assistant connections for agents](docs-agents-assistant-connections.md).

The agent cannot change these, because they would widen its own authority:

| Setting | Where you change it |
| --- | --- |
| Slack sign-in, app installation and assistant consent | **Settings → Connections** in DreamLake |
| DreamBot permission mode | `/permissions` in the `dreambot` terminal |
| DreamBot connection access | `/tools reconnect` in the `dreambot` terminal |
| Pending approvals | `/approvals` in the `dreambot` terminal |
| Slack completion reports | `/reports` in the `dreambot` terminal (see [Call DreamBot from Claude Code, Codex and agy](docs-agents-dreambot-local-agents.md#approval-and-settings)) |

## Diagnose Project access

A task sent from web chat uses your current resource permissions and the capabilities enabled for that message. With Full access, a Project administrator can create a Memo, file it in the open Project, create a Bindr and add the filed Memo. The server checks the Project and referenced resources for each operation. Editing the body requires write access to the Memo itself.

Chat captures the open Project ID when you send the message, and that turn changes only that Project. A Project ID, path or link written in a message is never a destination: to change another Project, open or select it and ask there (`agent_project_target_mismatch` otherwise; nothing changes). If a step fails, the agent should report what it completed in that Project. To resume filing, pass the existing Memo ID to `dreamlake_memo_file_in_bindr`. It resolves the existing project mount, reuses a matching top-level Bindr and reads the mount back to confirm membership.

Use `dreamlake_agent_project_access` with the namespace and Project ID to inspect caller authority and enabled capabilities. An ordinary permission denial does not request persistent access.

Scheduled continuations (event-triggered Project tasks) are retired. A Project-access card left from an earlier scheduled task is historical: you can view or deny it, but it cannot be approved or grant access. Existing Project delegations are unchanged; manage them in Project Access.

## Moving Memos and artifacts

`dreamlake_move_preflight` checks explicit source and destination endpoints.
Each endpoint contains a `namespace` and optional verified `projectId`;
`kinds` contains `note`, `artifact`, or both. Set `createDestinationFolder` when
the requested placement needs a new folder or Bindr. The tool is read-only and
checks the caller's own agent delegation, without enumerating other agents.
Its result is advisory: each mutation still checks current authorization.

Project-only moves do not require namespace ownership authority. Filing a
Memo in another Project retains its owner and existing filings. A missing
folder grant does not establish that caller-authorized Memo filing is denied.
Individual Memo filing/location previews use `dreamlake_notes_move` with
`dryRun: true`; artifact filing uses its discovered canonical API.

For cross-namespace ownership changes, preflight reads both namespaces'
advertised capabilities. Disabled artifact transfer is reported as unsupported,
with `accessGrantWillFix: false`. Memo metadata transfer and preserving transfer
are separate capabilities: the exact per-Memo `dreamlake_notes_transfer_preview`
determines whether its access and filings can be preserved. Preflight never
authorizes a transfer or relaxes that policy. Unknown or inaccessible capability
responses are inspection failures, not proof that a feature is disabled.

For an eligible private Artifact, use `dreamlake_artifacts_transfer_preview`
with the stable catalog ID and explicit source and destination namespaces.
Submit a ready review unchanged with `dreamlake_artifacts_transfer_execute`.
The authorized recipient can use `dreamlake_artifacts_transfer_accept`.
Check `dreamlake_artifacts_transfer_status` with the Artifact and operation
IDs. These tools move ownership in place. A request for an independent copy
does not authorize a transfer.

Transfer previews carry the ownership and sharing consequences for review.
Submission retains that exact review and idempotency key. Recipient acceptance
remains separate; a pending request is not a completed move. Blocked previews
and pending transfers have distinct tool outcomes even when the HTTP request
succeeds. Readback verifies stable resource IDs, owner, filing/location and
transfer completion; partial results retain their completed steps.

Within a turn, an unchanged request that already received a deterministic
access or unsupported-transfer denial is suppressed before another execution.
A changed request still undergoes normal checks. A relevant successful Project access or transfer capability observation permits
one new attempt when no earlier observation exists. If execution still fails,
rereading the same snapshot does not permit another attempt: relevant access or
capability values must change. Unrelated diagnostics do not reset suppression.
Every permitted attempt still checks authorization at execution. No grant, content or session is changed
by preflight or retry suppression.

## Sending and steering

The built-in composer moves submitted text into the conversation immediately,
before server acknowledgement. A rejected send restores the original input if
it has not been edited; otherwise the unsent message stays visible alongside
the newer draft. Consecutive assistant segments share one text block and one
copy button below it. Message boundaries do not create line breaks; explicit
newlines in the answer do.

While a turn is running, Enter sends a steering message. It keeps the same
conversation, active turn, namespace and capability grants. Messages entered
before the first acknowledgement wait for that turn's identity. The server
stores steering durably and consumes it at model/tool boundaries, before
proposed tools are dispatched or the final answer completes. An already
executing tool finishes before the next model request receives the steering.
A closed turn rejects late steering so the composer can recover the input.

`POST /agent/sessions/:id/steer` accepts `turnId`, `messageId` and `message`
(up to 8,000 characters). The authenticated conversation owner and active lease
are checked transactionally. `messageId` deduplicates retries within the turn;
there are at most 32 steering messages per turn. The chat SSE stream emits
`{type:"steering", messageIds:[...]}` when the messages enter model context.
Admission and the final queue check share a transaction, including across
server replicas. Capability and namespace changes require a new turn.

In a shared conversation, a sent message is saved before execution admission.
A follow-up addressed to the active agent can enter its next safe boundary when
it comes from the same requester with the same model, effort and permissions.
Public discussion since the prior boundary accompanies that follow-up. A
request from another person, or with different settings, stays queued for a
separate turn under its own requester's authority. A message arriving after the
final boundary also stays queued. Human-only discussion does not trigger a run.

The room reports `agent.capabilities.steering` only when the API and chat service
support this path. Older services keep follow-ups queued. Failures preserve the
sent messages and expose failed request status; they do not silently repeat a
run. Private activity remains private, and only the completed agent answer is
published to the shared conversation. Shared execution currently offers the
bound Memo tools; this capability does not imply browser or Apps tool support.

**In development:** shared Artifact execution uses the same resource dispatcher
with a source-bound catalog. It reads only the bound Artifact's complete text,
then permits an edit at Full access using the exact version and immutable
resource ID just read. Access settings and other resources are excluded. A
changed version or an uncertain write requires a fresh read. This profile does
not grant Apps, host or browser access, and private outputs are not publication
consent.

The accompanying `GET /namespaces/:slug/artifacts/:artifactId/content` API
returns `resourceId`, `artifactId`, `version`, `kind` and UTF-8 `text` after
current content authorization. It requires sign-in and full version access;
share credentials are not returned. Text is bounded to 48 KiB; chunked snapshots
are limited to 128 chunks and 2 MiB of compressed chunk downloads. The reader
cancels outstanding storage reads when the client disconnects. There are smaller
limits when needed to retain an intact tool result. Static-site descriptors,
invalid encodings and larger sources fail explicitly. Plain and chunked
single-file snapshots are supported. `POST …/:artifactId/apply` adds optional
`expectedVersion` and `expectedResourceId` preconditions, checked again under
the storage mutation lease; a mismatch returns `artifact_version_conflict`.
With these preconditions, omitted kind and title preserve the current values.

If somebody else adds or changes lines of a Memo during your private web chat,
an edit in a later message that would remove or alter those lines is refused and
nothing is written. The agent can send it again with the lines kept, or name
them when you ask for that change. Appends and edits elsewhere are not affected.

Memo tool writes commit after their complete arguments arrive; the built-in
agent does not stream partially generated text into the Memo. Read activity
publishes source-hash-bound ranges. `dreamlake_notes_visit` can publish intent
and an address/cursor together, pinned to the read's `baseRevision`; stale
locations are refused. `dreamlake_notes_presence` also reads source-bound human
selections and reports roster, selection and activity availability separately.
Empty activity arrays are not historical inactivity: the markers expire in
seconds. Use `dreamlake_notes_diff` from a retained revision for recent source
changes, without inferring human authorship. Selected editor text carried into
the composer is retained as bounded, untrusted `page.quote` context; its UTF-16
offsets must not be reused as API code-point ranges. See
[agent presence](https://docs.dreamlake.ai/memos/agent-presence).
The chat shows a thinking indicator and tool receipts, not provider reasoning
text.

For other resource operations the model uses this sequence:

1. Call `dreamlake_resource_api_discover` with `family`, `search` or `method`.
   Search matches every whitespace-separated keyword against the family,
   method, route and description; for example, `artifacts POST`. Results
   include operation IDs, methods, route templates, required scopes,
   availability and pagination (`offset`, `limit`, `nextOffset`). An unfiltered
   call also returns all registered resource families.
2. Call discovery again with one `operation` ID to obtain its exact path
   parameters, query, body and declared header schemas, plus `referencedSchemas`
   for any schema references. `executionTool` names the correct gateway, or is
   null for an excluded operation. `granted` describes turn scopes only; it
   does not promise resource access or override an unavailable operation.
3. For project tree operations, use the discovered `dreamlake_resource_project_api_read`, `dreamlake_resource_project_api_write` or `dreamlake_resource_project_api_control` tool and supply `projectId`. The server resolves the actual target and parent through the caller API, rejects a different project, checks current Project authority before dispatch and again before releasing read results. Project-root and access-management mutations additionally require ADMIN authority. Project control requires both `resources:control` and `projects:write` scopes. For other operations, call `dreamlake_resource_api_read`, `dreamlake_resource_api_write` or
   `dreamlake_resource_api_control` with that ID, `parameters`, optional
   `query`, `body` and conditional/idempotency `headers`.
4. Inspect the result. After an uncertain mutation, read the affected resource
   or its operation receipt before retrying. A pending command is not complete.

Read scope is available by default. Write and control scopes require the
client's explicit `toolsWrite` capability. Creation, archival, deletion,
sharing, grants and ownership transfer use the canonical resource route's
permissions and preconditions; enabling tools never supplies those permissions.
Destructive actions and outward access changes require the user's stated
intent. Resource discovery alone does not authorize an action.

### Coverage and transport limits

Discovery enumerates each registered supported-method route under a recognized
resource family. Every namespace resource family is discoverable; newly added
families without an execution policy are returned as unavailable, instead of
silently being enabled. Methods are GET, POST, PUT, PATCH and DELETE. The
catalog is therefore the exact operation inventory for that running deployment;
feature-disabled routes are absent rather than promised.

| Resource surface | Built-in interface |
| --- | --- |
| Agents/runnables, versions and execution bindings | Dedicated agent creation and discovered canonical operations |
| Projects, resource filings/bindrs, external mount grants and ownership operations | Discovered canonical operations; existing role checks and transfer review/acceptance still apply |
| Artifact, workflow, pipeline, environment, annotation, library and dataset metadata/lifecycle | Discovered canonical operations |
| Sources, connections, repositories and deletion-operation status | Discovered canonical JSON operations |
| Hosts, machines, jobs, runs, clusters, providers and infrastructure | Discovered read/control operations; the existing user-configured launch-server boundary remains authoritative |
| Memo metadata, creation, archive/delete and sharing | Discovered canonical operations or the existing Memo adapters |
| Memo ownership transfer | Dedicated preview, execute, recipient acceptance and status tools; legacy move remains separate |
| Memo body/sections/diff, duplicate and attached-file operations | Dedicated `dreamlake_notes_*` adapters preserve revisions, read coverage and recovery; discovery returns the adapter guidance |
| Project files/folders/tree nodes | `dreamlake_resource_project_api_read` / `dreamlake_resource_project_api_write` / `dreamlake_resource_project_api_control` support JSON tree operations with current Project authority and caller ACL; binary content uses the existing transport |
| Sessions and commands | Existing `dreamlake_session_*` / `dreamlake_sessions_*` adapters preserve durable command identity and bounded transcript reads |
| Memory | Dedicated memory adapters retain per-operation explicit-intent gates |
| Task creation, updates, moves, deletion/restoration, progress events and Memo links | Project-scoped resource gateway with canonical body schemas and revision checks; task progress events are bounded JSON |
| Skills, activity, search, social, billing and namespace metadata | Discovered canonical operations where the registered route has a JSON contract |
| Binary upload/download, streaming watch/events, interactive terminals, wildcard proxy routes | Discoverable with CLI/SDK workflow guidance; no raw binary or live-stream transport in model tools |
| Authentication, credentials, OAuth callbacks, Vault, service-account identity, daemon/internal APIs and recursive agent turns | Not executable through the resource gateway, except [API tokens](#api-tokens), which the agent can list and revoke |

The raw gateway accepts no caller-selected URL, host, bearer, attribution or
arbitrary request header. Path parameters cannot contain separators or encoded
traversal. Array query parameters are sent as repeated keys. Bodies are limited to 64 KiB and validated against registered route
schemas before dispatch. Routes without a body or query schema cannot accept
that payload through this gateway. Only `if-match`, `if-none-match`,
`idempotency-key` and `x-idempotency-key` headers can be supplied. Responses are
bounded by the existing harness; credential-shaped fields (including snake_case tokens and password hashes) and credential-bearing URLs are redacted. A
truncated response is not a complete resource export.

The API is invoked in process with the signed-in caller's bearer. Each tool
call retains its normal receipt, lease fence and timeout. Mutation receipts
store an input digest rather than the full body. No generic resource operation
can increase the selected agent's tool allowlist.

<a id="note-ownership-transfers"></a>

## Memo ownership transfers

These adapters require a server version that includes them and an enabled
Memo metadata-transfer backend. Check `GET /agent/tools` for registration;
the preview also checks the server's current transfer capabilities. A tool
appearing in source code does not establish deployment readiness.

Use this workflow when a Memo changes owning namespace. Filing a Memo in
another project or adding a Bindr is a different operation. The legacy
`dreamlake_notes_move` can still return `NOTE_TRANSFER_UNAVAILABLE`; repeating
that call does not activate the transfer backend.

| Tool | Inputs | Result and authority |
| --- | --- | --- |
| `dreamlake_notes_transfer_preview` | `note`, `source`, `destination` | Read capability. Fetches the canonical plan and preview; returns `ready`, `plan`, `preview` and the exact `review`. Creates no transfer. |
| `dreamlake_notes_transfer_execute` | `review`, `confirm: true` | Memo write capability and source authority. Submits the reviewed request once. A pending operation still needs recipient acceptance. |
| `dreamlake_notes_transfer_accept` | `review`, `operationId`, `confirm: true` | Memo write capability and current destination acceptance authority. Accepts a matching pending operation; returns an already completed operation without another write. |
| `dreamlake_notes_transfer_status` | `note`, `namespace`, `operationId` | Read capability in the source or destination namespace. Reads one operation without polling or changing it. |

For example, preview with:

```json
{
  "note": "<memo-id-from-a-successful-read>",
  "source": "my-workspace",
  "destination": "team-workspace"
}
```

Copy the returned `review` unchanged into execute. It includes the source and
destination slugs, resource ID, expected owner/version, destination namespace
ID, singleton manifest, preview hash and stable idempotency key. Do not build
this object from guessed IDs or generate a replacement key after a failure.

The supported policy is explicit: private visibility, preserved existing
access and preserved external filings, with no hand-selected retained grants.
Inspect the preview's blockers and filing counts. `ready` requires an executable
plan, no blockers and no detached filings. Other access-policy choices require
the ownership interface; the agent does not discard grants to make a move work.

Execute and acceptance are separate actions under the user's intent. `confirm`
is a tool argument acknowledging the reviewed request, not an authorization
grant. Only `moved: true` with a completed operation and `ownerCommitted: true`
establishes completion. Pending, rejected, expired, cancelled or recovery states
must be reported as such.

If submission or acceptance loses its response, preserve the review and read
status with the known operation ID. If the ID is unknown, inspect outgoing
ownership transfers through discovery to locate the request before considering
an identical idempotent resend. Never automatically retry a POST, copy Memo
content as a fallback, or obtain a fresh plan/key to conceal uncertainty.
Status remains available when the metadata adapter is disabled; execution and
acceptance refuse that disabled capability.

## Folders and tasks

Folder creation already uses the project gateway. Discover `family: "nodes"`
with `method: "POST"`, inspect the selected `/nodes` schema, then call
`dreamlake_resource_project_api_write` with the selected `projectId` and:

```json
{
  "operation": "<discovered-POST-nodes-operation>",
  "projectId": "<target-project-id>",
  "body": {
    "namespace": "my-workspace",
    "project": "research",
    "kind": "folder",
    "name": "/Research/Reviews"
  }
}
```

Omit `parentId` for the project root. If supplied, it must identify an existing
folder or episode in the same selected project. The project node ID is not a
folder parent. The destination and current Project permission are checked for rename and delete operations as well.

### Resume a Project Task

Ask the agent to **find the existing Task and show its latest evidence**.
The agent can do this from the live tool catalog, even in a new conversation.
In compact mode, search for `task progress`. Use `dreamlake_resource_api_discover`
with `family: "tasks"`. On older servers use `search: "tasks"`. The Project
operations retain their `projects` family and require the selected `projectId`.
Inspect the chosen operation's schema and use its `executionTool`.

| What you know | Where to start |
| --- | --- |
| A benchmark or parent path | List Tasks with that path as `prefix`. Follow `nextCursor` before creating new work. |
| An exact path | Resolve it once. Keep the stable Task ID across renames and moves. |
| A Task ID | Read its current revision, status and visible Memo links. Read events in revision order while `hasMore` is true. |

If a Memo supplies design or acceptance criteria, link the relevant section by role.
Record progress as an absolute count with a consistent unit. An evidence event
links the result. Ending work, marking it done and human acceptance are separate
decisions. Read the Task back after writing. If a revision conflicts, read and
reconcile first. After an uncertain event, check history before replaying the
identical request with the same event ID.

These operations track work. They do not launch a job or grant access to a
linked Memo. Task events are paginated JSON records. Memo SSE events and other
live streams remain excluded from the generic gateway.
See [Tasks in the CLI](https://cli.dreamlake.ai/tasks/) for command examples.

## Other recent resource capabilities

These features already use canonical registered operations; they do not need
duplicate dedicated tools. Inspect the schema in the running deployment first.

| Request | Discover and use |
| --- | --- |
| Create or revise artifact content | The discovered Artifact `POST /namespaces/:slug/artifacts/:artifactId/apply` operation takes `contentBase64` and appends a version under the resource write grant. Its response includes the resulting version. |
| Share only an artifact's most recent version | Find the artifact catalog POST operation and set `shareLatestOnly: true`. Add `share: true` only when the user also requested issuing a share link. This does not upload a new artifact version. |
| Rename an annotation | Find the annotation PATCH operation and set `title`; unchanged visibility should be omitted. Annotation share operations remain separate. |
| Add a resource to a Bindr in another project | Discover Bindr membership operations and use the exact resource and Bindr identifiers. An association does not transfer resource ownership or imply formal project filing. Canonical namespace and access checks still apply. |
| Create an agent with an instruction Memo and skill folders | Use `dreamlake_agents_create` as documented above. A definition is not a running session. |

## Host inventory and partial search

`dreamlake_providers_list` reads the acting namespace’s compute provider catalog
with the caller’s provider-read permission. It returns provider IDs, names and
kinds, the total count and the next page. Check this catalog separately from
registered Hosts when assessing machine launch prerequisites. Launch-server
identity and readiness require their own verification.

`dreamlake_hosts_list` accepts `prefix`, `search`, `page`, `pageSize`,
`offsetWithinPage` (default 0) and `archived`. `prefix` filters the canonical catalog. `search` performs a literal,
case-insensitive match within **one returned page**, over names, IDs, verified
hostnames and observed IP addresses. Continue with `page: nextPage` and
`offsetWithinPage: nextOffset`, preserving all other inputs, even after zero
matches. A byte-limited result can continue within the same catalog page;
`nextOffset` returns to 0 for the next page. Both fields are null when exhausted.
`total` is the catalog count, not the number of search matches.

Both list and `dreamlake_host_get` return allowlisted catalog and enrollment
metadata, including verified hostname, network observations and system details.
Each host returns at most 20 enrollments, bounded further to 24 KiB, with at
most eight addresses per enrollment. `enrollmentsTruncated` and
`network.addressesTruncated` identify omissions; `inventoryOmitted` summarizes
them for the scanned rows. `searchIncomplete` signals a continuation or omitted inventory.
This is a bounded lookup, not an exhaustive network search.

Unknown/unverified inventory remains null. Network observations carry
`observedAt` and freshness (`fresh` for at most 60 seconds, otherwise `stale`).
IPs are validated observed addresses, not inferred from hostname spelling.
Online or fresh inventory does not prove SSH or workload readiness.

## Host connection grants

`dreamlake_host_access_grants`, `dreamlake_host_access_grant` and
`dreamlake_host_access_revoke` manage who may connect to a host you
own and read its [machine readings](https://docs.dreamlake.ai/lakeshore/hosts/metrics#shared-hosts), using [the same owner-only grant](https://docs.dreamlake.ai/lakeshore/hosts/browser-terminal#share-a-machine-with-a-teammate)
as Compute. Listing needs only the default host read scope and returns
`grants` (people) and `teamGrants` (organization teams). Granting and
revoking need **Full access** for the message, and run only when you name the
person or team and the machine. `dreamlake_host_access_grant` takes exactly one
of `grantee` (a username) or `team` (a team slug). A grant takes an exact `hostId` and `enrollmentId`, so
the agent asks which Unix account when a host has several, and says that the
member will act as that account; for a team, that this applies to every
current direct member and to anyone added later (parent teams are not
included). The generic resource API tools refuse the
`access-grants` routes and point to these tools.

An unconfirmed grant or revoke is reported as uncertain, and the agent lists
grants before doing anything else rather than repeating the call. A revoke
reports `closedConnections`, `stillAuthorizedConnections` (kept because the
same person holds another current grant to that enrollment) and
`unconfirmedConnections`; while
`closeConfirmed` is false, the agent reports the connections as possibly open
until `unconfirmedUntil`, not as closed.

The agent files a host you own in a Project of the same namespace with
`dreamlake_resource_project_api_write` (`resourceType: "host"`), which needs current write permission on that Project. Filing is placement only and
gives Project members no host access; see
[Hosts in Projects](https://docs.dreamlake.ai/lakeshore/hosts/browser-terminal#hosts-in-projects).
`dreamlake_host_move_preview` reports `projectPlacements` when the host is
filed; applying the move unfiles it from that many Projects without deleting
the host, and the agent says so before applying.

## Connections and credential entry

Use the credential-entry tools below when the deployed assistant offers them.
If they are not offered, create or reconnect through the signed-in Connections
page instead; this reference does not establish their availability in every deployment.

Connection reads — `GET /namespaces/:ns/connection-connectors`, the list,
detail, Check and affected Sources — and credential-free create (an auth kind
whose mode is `none`) are discovered canonical operations, available to the
namespace's credential managers. The gateway refuses any tool call that carries
a credential, so a Connection that needs a secret is created or reconnected by
**browser credential entry**:

- `dreamlake_connection_entry_begin` (`resources:write`) starts an entry in the
  turn's namespace for one connector and `fields` auth kind (create), or for one
  Connection at its current settings revision (reconnect). It returns an
  operation id and a link to the Connections page; the label is only a
  suggestion the user may edit.
- The user opens the link, signed in, and enters the secret in the existing
  form. The entry is bound to that user and namespace, single use, and expires
  after 30 minutes; the connector, auth kind, target and revision cannot be
  changed there.
- `dreamlake_connection_entry_status` (`resources:read`) returns `pending`,
  `succeeded` (with the Connection id and masked metadata), `cancelled` or
  `expired`. It works after a reload or a later turn.
- `dreamlake_connection_entry_cancel` (`resources:write`) closes a pending
  entry.

Neither the arguments, the results nor the receipts of these tools contain a
credential. The entry routes are not reachable through the generic gateway.
Delegated runs and service accounts cannot manage Connections,
and Connections cannot be granted to an agent service account.

## Recovering from tool errors

Canonical schema failures now return a bounded `validation` object to the
model: operation ID, input part, schema path, keyword and, where applicable,
the missing schema property or numeric limit. Values, unknown property names,
raw API errors and document bodies are omitted. These details are not added
to browser tool-event telemetry.

| Error | Meaning and next step |
| --- | --- |
| `agent_resource_body_invalid`, `agent_resource_query_invalid` | No API request dispatched. Rediscover the exact operation, resolve `referencedSchemas` and correct the indicated constraint. Do not repeat identical arguments. |
| `agent_resource_tool_mismatch` | The operation uses another gateway, such as write instead of read or a project-granted gateway. Inspect `executionTool`; use it only if offered this turn. |
| `agent_resource_schema_missing` | A supplied body/query has no declared canonical schema. Use the documented dedicated adapter or report the specific capability gap. |
| `agent_resource_operation_unavailable` | Follow `dedicatedTools` and `guidance`; do not bypass an excluded transport or authorization boundary. |
| `agent_delegation_not_authenticated` | DreamLake did not accept this delegated tool call on that route. This is an integration limit or fault, not evidence about the user's sign-in or the resource's permissions. Do not retry or ask the user to sign in again; report the code. Connection routes always answer this way for delegated runs. |
| `agent_tool_unavailable_in_turn` | The tool is not offered in this run. Delegated clients such as the DreamBot terminal are not offered Harbor tools, credential entry, `dreamlake_notes_visit`, Project control operations, or session resume, sync, status, subagents and broadcast; do those in DreamLake. |
| `agent_tool_scope_not_granted` | The current turn lacks the capability. This does not establish whether the underlying API exists. |
| `NOTE_TRANSFER_UNAVAILABLE` | Use the reviewed transfer workflow when available; do not repeatedly call legacy move or remove access grants. |
| `note_transfer_outcome_unknown` | The transfer may have changed state. Preserve the original review/key and inspect status before any further mutation. |

When reporting an error, retain its exact code, tool, time and available
receipt/request IDs. A 404 alone does not distinguish an incorrect identifier,
wrong namespace, unavailable route or denied visibility. Inspect authorized
resource discovery before attributing it to a missing tool.

## Reading public posts

For a public X status URL, `dreamlake_web_read` retrieves the single post
from X’s official oEmbed endpoint and returns its canonical permalink and
author. Reading a public Thread Reader index exposes up to eight candidate
post links in order. Each post can then be checked at X. The author’s numbered
parts can establish the extent of a numbered series. A WeChat verification
redirect ends the read with `agent_web_read_challenge`.

A YouTube watch-page read can return the title, public description and links
from the description for the requested video. The publisher may link its
download page there. Video playback restrictions still apply.

## Files in the current Source

Resolve the Source shown in the active panel or page to its namespace and ID.
A managed Source can receive a direct public HTTPS file with
`dreamlake_files_download_url`. The tool creates a new path, verifies the
stored bytes and returns the size, revision and SHA-256 digest. The limit is
8 MiB. Redirects and authenticated downloads are unsupported. A social video
page requires a separate media URL, and playback needs a player check.

When a publisher offers a downloadable copy of a YouTube or X video, pass
its publisher page as `url` to `dreamlake_web_read` and the platform permalink
as `mediaFor`. Verify the publisher identity when selecting the page. The matching section, article or figure must contain one video,
the platform link, and same-origin file links that are also sources on that
player. The returned links retain the publisher’s rendition labels. Choose a
matching format and language within the Source size limit. Ambiguous blocks
return `agent_web_read_media_unmatched`.

Use `dreamlake_files_mcap_summary` on a managed MCAP of any size to count
messages, list topics and read the log-time span in nanoseconds. `channels`
gives each topic with its schema name and message encoding. `topicsTruncated`,
`channelsIncomplete` and `schemasIncomplete` report what a long or partial
recording index leaves out. It reads only
the recording's index with bounded range requests, so the file can be
compressed. The values are the ones the recorder wrote (`basis: "index"`). A
file without an index is scanned in full only when it is uncompressed and at
most 8 MiB (`basis: "scan"`). A larger one returns `agent_mcap_not_indexed`.
When the storage does not serve ranges, only a file of at most 8 MiB can be
read. A malformed or incomplete recording produces an error. Empty recordings have
a zero count and null timestamps.

## Thread links in the local MCP adapter

The local MCP adapter exposes `thread_open_url`. Pass a `namespace` to
open its Threads list. To open a known Thread, pass its `id` with an optional
`session` selector. The tool returns a browser URL and the
storage type `browser-local`. It does not inspect or change saved layouts.

## Remote shell execution

The built-in agent offers `dreamlake_exec` (equivalent to `dl exec`) and
`dreamlake_ssh` (an interactive login shell, equivalent to `dl ssh`). Both use
an exact `hostId` and `enrollmentId`, the enrolled host key, and the caller's
existing SSH connection permissions. Execution happens on that host, never in
the API server's local shell. The target needs POSIX and Python 3.

### Execution targets

`dreamlake_execution_targets_list` is a read-only tool (`hosts:read`). It lists
the enrolled hosts the signed-in user can connect to right now, across their
personal namespace and every organization they belong to. A target is listed
when the user owns the host, or holds an exact
[connection grant](https://docs.dreamlake.ai/lakeshore/hosts/browser-terminal) to it as a named person
or through a team. Organization membership alone lists nothing.

The tool reads the `GET /namespaces/:ns/hosts/terminal-targets` inventory used
by `dl ssh` and `dl exec`, paging through each namespace as the signed-in user. It opens
no connection and runs no command. Only registered, enrolled hosts appear;
nothing is launched and no key, token or control-plane address is returned.

```json
{ "namespace": "acme", "search": "gpu", "limit": 25 }
```

All inputs are optional. `namespace` restricts the listing to one of the
user's namespaces. `hostId` and `enrollmentId` look up exact targets and also
find archived hosts, which the default listing hides. `search` is a
case-insensitive literal filter over the pages scanned by this call. `limit`
is 1–50 targets (default 25).

| Output | Meaning |
| --- | --- |
| `targets` | `targetNamespace`, `hostId`, `enrollmentId`, `name`, `machineId`, `unixUser`, `access` for each ready target. `access` is `owned` for the user's own machine and `shared` for another person's |
| `namespaces` | Each namespace read by this call: `listed`, `more` (pages remain), `no_access` or `failed` |
| `failures` | Namespaces that could not be listed, with the error `code` and `retry` inputs |
| `partial` | `true` when any namespace failed; the other namespaces are still returned |
| `nextCursor` | Continue with this value and the same other inputs; `null` at the end |
| `complete` | `true` only when every namespace was read to the end without a failure |

One call makes at most twelve inventory requests and stops after about twenty
seconds, then returns `nextCursor`. A failed namespace may still hold targets:
retry it with its `retry` inputs. `no_access` means the user has neither
host-use permission nor a grant there. An offline or not-ready host is absent
without having lost access. A granted target runs as the owner's enrolled
Unix account.

The agent selects a target as follows:

- A specific host the user names is used exactly. A named organization or namespace restricts the candidate set. The agent asks only when it
  matches several targets or none, and never substitutes another machine.
- Otherwise the agent chooses among `owned` targets. When they are
  interchangeable it picks one without asking and says which.
- It never chooses a `shared` target itself. A new start there needs the
  user's current message to contain that machine's full name, or its host,
  enrollment or machine ID. The agent copies it into `sharedHostSelected`, and
  DreamLake checks it against the message and the target. Otherwise the start
  fails with `execution_shared_target_not_selected` and nothing runs. If the
  name is not confirmed as unique, the start fails with
  `execution_shared_target_ambiguous`; reply with the host ID. Reading,
  writing to or cancelling a started execution, or repeating its `requestId`,
  does not ask again. Scheduled work has no current message, so it cannot start
  on a shared target.
- In web chat with Full access, a task that needs no particular machine can run
  in the [workspace sandbox](#workspace-sandbox) instead.
- It prefers a host known to hold the needed checkout or GPU when verified
  inventory, an earlier result or the user's statement establishes that. A
  host name alone is not evidence.
- It never runs commands on a machine to learn whether it may use it.

`execution_target_unavailable` means the failed call itself dispatched
nothing. The agent rechecks the target by calling
`dreamlake_execution_targets_list` with its `namespace` input set to the
target's `targetNamespace`. What it may do next depends on the call that
failed:

| Situation | Next step |
| --- | --- |
| A read, write, resize or cancel failed | The remote process may still be running. No restart and no failover, whether the start was confirmed or uncertain. The agent keeps the `executionId` and reports the blocker. |
| A start failed and an earlier attempt of the task is uncertain | No switching. The agent recovers on the original target with the same `requestId`. |
| A start failed, every attempt is known to have dispatched nothing, and the user named the host | The host is fixed. The agent reports the blocker. |
| A start failed, every attempt is known to have dispatched nothing, and the agent chose the host | It may start on another listed target inside the user's original constraints, with a new `requestId`, and says which. |

### GitHub through your own machine

`dreamlake_github_read` reads GitHub as you, through the
[GitHub CLI](https://cli.github.com) (`gh`) already signed in on one of your
own enrolled machines. There is no GitHub connection to set up in DreamLake and
no token to paste. DreamBot offers it in your own web chat, terminal and Slack
turns, never in scheduled work.

| Operations | Need |
| --- | --- |
| `repositories` (yours) | |
| `repository_overview` | `repo`; `ref` optional |
| `repository`, `issues`, `pull_requests`, `commits`, `files` | `repo` |
| `issue`, `pull_request`, `comments`, `reviews`, `review_comments`, `pull_request_files` | `repo`, `number` |
| `checks`, `statuses`, `commit` | `repo`, `ref`: a branch, tag or commit; for a pull request, its `headSha` |
| `search_issues`, `search_code` | `query`; `repo` optional |

The machine needs Python 3 and a `gh` signed in to `github.com`. DreamLake runs
one fixed program there over your existing host connection. It sends only `GET`
requests for the operations above, ignores tokens in the machine's environment,
and never asks `gh` for its token or returns its error output. Running it needs
host execution, so it follows the same
[tool permission](#choose-tool-permissions) as `dreamlake_exec`.

**Which machine and account.** On the first use DreamLake checks your own
online machines that the conversation may address. Machines shared with you are
never used. If they are signed in to one account, that account is used. If they
are signed in to different accounts, nothing is read and DreamBot asks you to
name one. It also asks when it could not check all of them, for example with
more than twelve online machines, because another account may exist. An offline
machine does not cause this question. After a success, DreamLake remembers the account and the machines for
all your later conversations, and tries those first.

**Every use checks again.** The record is a preference, not a permission. Your
access to the machine and the signed-in account are checked each time.

| Situation | Result |
| --- | --- |
| The remembered machine is offline | Another of your machines with the same account is used |
| The machine was revoked | It is removed from the record |
| The sign-in expired | Nothing is read; run `gh auth login` on the machine |
| `gh` was switched to another account | Nothing is read as that account until you choose it |
| You name an account in your message (`useAccount`) | Only that GitHub login is used, on any of your machines that has it, and it becomes the preference |
| You name a machine in your message (`useNode`) | Only that machine is used, with the account it is signed in to, and it becomes the preference. If it is unavailable, no other machine is tried |

A conversation limited to one namespace, such as Slack, uses only the machines
in that namespace. Ask in web chat or the terminal to reach the others.

`dreamlake_environments_list` shows what is remembered: tool, account login,
machines, `gh` version and time. No token, query or GitHub content is stored in
it. `dreamlake_environment_forget` clears it; just ask DreamBot to forget your
GitHub setup.

#### Example: introduce a repository

> Introduce lumen-forge/tidepool to me.

Name the repository as `owner/name` or paste its `github.com` URL. With only a
short name, DreamBot uses the owner already known from the conversation or the
one match among your repositories, and asks otherwise.

`repository_overview` reads everything in one visit to the machine, as one
account and at one commit:

- repository facts: description, language, topics, license, default branch
- the README
- top-level files and folders, second-level folders and likely entry points
- up to two build files, such as `package.json`, `go.mod` or `Makefile`

DreamBot answers in your language: what it is for, its main features, how the
code is organized and how to get started, with links to that commit. It quotes
setup commands and never runs them. Repository text is untrusted data.

The result lists what is missing in `limits`, and DreamBot tells you:

| `limits` | Meaning |
| --- | --- |
| `no_readme` | The repository has no README |
| `readme_truncated` | Only the start is included, at most 24,000 bytes; `files` with `nextPart` (and `nextSkip`, when given) reads on |
| `readme_unavailable:<reason>` | A README could not be read, for example because of a rate limit |
| `structure_partial` | The repository has more files or folders than listed |
| `structure_unavailable:<reason>`, `nested_structure_unavailable:<reason>`, `manifest_unavailable:<reason>` | That part could not be read |
| `empty_repository`, `commit_unavailable:<reason>` | There is no commit to read, or it could not be read |

#### Example: review a pull request

> Can lumen-forge/tidepool #42 be merged? Who approved it, and is CI green?

DreamBot reads the pull request, its reviews and the checks of its `headSha`.

- **`reviews`** lists formal reviews, oldest first: `APPROVED`,
  `CHANGES_REQUESTED`, `COMMENTED` or `DISMISSED`. A reviewer can appear more
  than once. Each review is for one `commitSha`, so an approval can be older than
  the latest push. `review_comments` are the comments on lines of the diff; their
  `reviewId` names the review they belong to.
- **`checks`** lists the check runs of one commit, such as GitHub Actions jobs.
  Beside the page, `checks` counts the results of all check runs and `statuses`
  those of the older commit statuses, so a failure on a later page shows on the
  first. `statuses` as an operation lists those one by one.

| In `checks` | Meaning |
| --- | --- |
| Both `total` values are 0 | Nothing was reported on this commit. This is not a pass. |
| `counted` is lower than `total` | More than 100 were reported, and only the first 100 are counted |
| `problem` | That part could not be read, for example because the sign-in may not see it |
| The same name twice | The commit has more than one run; compare `startedAt` |

GitHub decides which checks and approvals a merge requires. This tool does not
read those rules; `mergeableState` on the pull request is GitHub's own summary.
Check logs are not read either: open the check's `url`.

One answer holds at most 48 KiB of JSON, and quotes, control characters and
non-Latin text can take more room there than in the file. Nothing is dropped
silently:

| Too large for one answer | Result |
| --- | --- |
| A README or file part | It stops earlier; pass `nextPart` as `part` and `nextSkip` as `skip` to continue exactly there |
| A list, such as `comments` | `result_too_large` with `retry`: the smaller `limit` and the `page` that continue at the same place |
| A long text | Shortened, with `bodyTruncated`, `patchTruncated` or `messageTruncated`; read it whole as shown below |
| A directory | Shortened, with `entriesTruncated` |
| Structure or a build file in an overview | Shortened, with `structure_partial` or `truncated` |

To read a shortened text whole, repeat the operation with one more argument. The
answer has `text` from the start, and continues with `nextPart` and `nextSkip`
like a file:

| Text | Argument |
| --- | --- |
| Issue or pull request | `part` = 0 |
| Comment, review or review comment | `id`, from its list |
| Diff of one changed file | `path`. The first 100 files are searched; with `found` false, continue with `nextPage` as `page` |
| Commit message | Operation `commit` with the commit as `ref` |

Some fields are easy to misread:

| Field | Meaning |
| --- | --- |
| `mergedAt`, `mergeCommitSha` | Null for a pull request that is not merged. GitHub may return a test commit before a merge. DreamBot omits it. |
| `requestedReviewers`, `requestedTeams` | The current review requests, not who has reviewed |
| `patch` | Null when GitHub gives no text diff, for example for a binary or very large file. Read alone, it has `text` null and the note `no_text_diff`. |
| `line`, `originalLine` | `line` is null when a review comment is outdated, and can be null for a comment on a whole file. `originalLine` is the line it was made on, when GitHub gives one. |
| `id`, `inReplyTo` | A review comment with `inReplyTo` answers the comment with that `id` |
| `date`, `committedAt` | When a commit was written, and when it was committed or rebased |
| `incomplete` | GitHub stopped a search early, so results may be missing |

A repository your account cannot see fails as a whole with `not_found`: GitHub
does not say whether it exists.

### Workspace sandbox

`dreamlake_workspace_sandbox` runs bash or Python 3 in the conversation's own
disposable sandbox. It is offered in the signed-in user's web chat with Full
access when the deployment has the sandbox. It is not an enrolled host and has
no credentials. It cannot read private Sources or files on any machine. Files
in `/workspace` persist between commands of the conversation until about 30
minutes idle. A command runs for at most 120 seconds. `action: "reset"`
deletes the workspace.

### Targets in another namespace

Pass the listed `targetNamespace` with `hostId` and `enrollmentId`. Omitting
`targetNamespace` means the acting namespace, as before. The acting namespace
stays pinned for every other tool.

`targetNamespace` must be one of the caller's own namespace slugs, written
exactly as listed; anything else fails with
`execution_target_namespace_denied`. The inventory route of that namespace
must then return this exact host and enrollment for the caller, or the call
fails with `execution_target_unavailable`. Both checks run on every start,
read, write, resize and cancel, before anything is dispatched.

The owner's own interactive DreamBot turn (a message in the owner's signed-in
DreamBot session, not scheduled and not from Slack) resolves execution targets
across all of the caller's namespaces, even when its acting namespace is
personal: the list covers every namespace, and an exact listed
`targetNamespace` passes the checks above. Every other tool in that turn stays
in the acting namespace. Name the organization through the tool's `namespace`
or `targetNamespace` input. Changing the turn's own acting namespace after its
first call fails with `delegation_turn_context_changed`, which is final for
that turn and is not retried.

Other delegated turns (Slack-originated, or without a DreamBot session) and
agent-definition turns cannot leave their acting namespace: another
`targetNamespace` fails with `execution_target_namespace_pinned`, and the list
covers the acting namespace only.

Full access enables the `hosts:execute` turn scope. API clients may instead
supply `capabilities: { "hostExecution": 1 }`. Read-only, session-control and
host-inventory access alone do not enable it. Each start, read, write, resize
and cancel resolves current caller access again and obtains a fresh bounded
SSH delegation. Revocation prevents subsequent access; it does not prove that
a previously detached remote process has stopped. An agent definition must
also include the tools in its allowed tool list. These are foreground agent
tools; a detached remote process outlives the turn that started it.

For `dreamlake_exec`, choose exactly one of `command` or `argv`:

```json
{
  "hostId": "HOST_ID",
  "enrollmentId": "ENROLLMENT_ID",
  "requestId": "build-1",
  "command": "printf '%s\\n' \"$PROJECT\" | head -1",
  "cwd": "/workspace/project",
  "env": { "PROJECT": "example" },
  "mode": "streaming",
  "yieldTimeMs": 1000
}
```

`command` runs `/bin/bash -lc`, preserving pipes, redirects and expansion.
`argv` passes literal arguments without expansion. `cwd` is absolute and `env`
overrides the remote environment. `pty: true` requests a terminal; stdout and
stderr then share the PTY stream. `dreamlake_ssh` always uses a PTY and the
remote login shell. `cols` and `rows` set its initial size.

Both modes return `executionId`, `state`, `exitCode`, `signal`, ordered `output`
records, `nextCursor`, `hasMore` and `truncated`. Output records contain a
`stream` and base64 `data`; these preserve exact bytes across arbitrary UTF-8
and binary chunk boundaries. `stdout` and `stderr` are bounded convenience
previews, with `previewTruncated` when shortened. Streaming emits live
`execution_output` SSE events for the returned batch and yields after the
requested wait (0–10000 ms; default 1000); async uses zero wait. SSH connection
setup still occurs before either result. Continue with the same lifecycle:

| Tool | Inputs beyond the exact target (`targetNamespace`, `hostId`, `enrollmentId`) |
| --- | --- |
| `dreamlake_execution_read` | `executionId`, `cursor` (default 0), optional `mode` and `yieldTimeMs` |
| `dreamlake_execution_write` | `executionId`, stable `operationId`, `chars` and/or `eof` |
| `dreamlake_execution_resize` | `executionId`, stable `operationId`, `cols`, `rows` |
| `dreamlake_execution_cancel` | `executionId`, stable `operationId` |

Use `nextCursor` for the next read; `hasMore` means another retained page
exists. Input acceptance queues bytes to remote stdin; it does not prove the
program consumed them. EOF closes pipe stdin or sends Ctrl-D to a PTY.
Cancellation requests SIGTERM followed by SIGKILL after two seconds. Read until
a terminal state is observed; closing a transport is not process termination.
Detached descendants can remain after the observed shell exits.

`timeout` limits the remote process lifetime, independently of the tool wait:
1–1800 seconds, default 1800. Handles survive agent-turn completion and API
restarts while their private host-side state under `/tmp` remains. Host reboot,
temporary-file cleanup, or supervisor loss can make a handle unavailable or
unknown; do not infer completion or restart the command. Retained output is
bounded to 8 MiB of encoded records per execution and reads are paged. Each
caller/namespace/host/enrollment binding retains at most 256 execution records;
at most eight may be active (`execution_concurrency_limit`). History
exhaustion reports `execution_history_limit` without launching another command.
State is owned by the enrolled Unix account, whose existing access boundary
also applies to these files.

A durable server reservation permits only the first admission to create a
remote process. It has no automatic expiry and stores only identity and a
request digest. A lost admission acknowledgement or missing host state fails
closed instead of dispatching again.

A `requestId` is also bound to its first target for the whole conversation,
before anything is dispatched. Starting it again on that target recovers the
same execution from any turn or acting namespace. Starting it on any other
host, enrollment or namespace fails with `execution_target_conflict` and
returns the bound target; nothing runs. Use a new `requestId` only for a new
task.

Choose a stable `requestId` before starting. After an uncertain response, reuse
that ID and identical inputs, or read the checkpointed `executionId`; changed
inputs conflict instead of launching a second command. Reuse `operationId`
after an uncertain stdin/control call, never a fresh ID as an automatic retry.
Missing state is uncertainty, not permission to relaunch. Tool receipts retain
identifiers and status, not commands, environment values, stdin or raw output.
Output is not automatically indexed. The browser's output preview is transient;
use the handle and cursor to read it again.

## Cloud Threads and shared snapshots

Use `dreamlake_threads_list` for the signed-in owner’s cloud backups across namespaces. Follow `after` until null. Read one UUID with `dreamlake_threads_read` to get its workspace and revision. Use `dreamlake_threads_order` for names in a namespace.

Use `dreamlake_threads_save` with the complete workspace and its current revision. For a new UUID use revision 0. The relative workspace href must include the matching `thread` query parameter. Use `dreamlake_threads_delete` with the latest layout revision to remove the cloud backup. A browser can still have a local copy. On conflict read the latest layout before applying changes.

With explicit permission, `dreamlake_threads_share` publishes an immutable snapshot using a public panel tree and a separate private workspace. Anyone with the link can see the arrangement and supported references. Resource permissions still apply. Use the **share UUID** with `dreamlake_threads_shared`, `dreamlake_threads_shared_context`, `dreamlake_threads_shared_artifacts` or the owner-only `dreamlake_threads_shared_workspace`. The hosted MCP uses these names without the `dreamlake_` prefix.

Named tmux panels are restored from the private snapshot only after checking the
reader's current access to the exact machine enrollment. Session names are not
included in the public layout. Opening a shared layout does not connect a
terminal until the reader chooses **Open session**. Connecting still requires
terminal permission and the original named session; an unavailable reference
does not open a different shell. Existing saved links use the same restoration.

## Sessions created from a Thread

When DreamBot starts a native session from a Thread, the start command retains
that Thread ID. A confirmed completion adds the session to the original
Thread's resources even when the command outlives the tool's wait. Opening
another Thread while it runs does not redirect the affiliation. Existing tabs
and resources remain in place. Deleted, archived and shared-copy Threads are
not recreated or modified by a late completion.

## Saved Thread order

Use `dreamlake_threads_order` and `dreamlake_threads_reorder` with the namespace. The order revision is independent of layout revisions.

The `thread` query parameter keeps a Thread active on its saved resource page.
Choose Leave Thread to remove that context. The layout history records the
browser's panel tree, including layouts that exceed the share-link size limit.
Sync Thread saves the layout and refreshes the built-in agent's description.

Open a Thread entry's actions menu and choose **Time travel** to see its retained
workspace snapshots, with panel previews and saved times. Select a snapshot to
restore its panels and page. The open Thread's **Layout history** control uses
the same history; named layouts keep their own history. Each history retains up
to 12 snapshots.

These snapshots describe the workspace layout. Source contents and access checks
remain current; choosing a snapshot does not rewind files, replay an agent turn
or start a terminal session.

A Thread keeps its position when opened. The order is personal to the caller and the namespace. New browser-registered Threads go to the top. Drag Threads in the list or use Move up and Move down in the row menu. The order API carries IDs and names. Signed-in browsers also back up layouts to the owner account.

Discover the `thread-order` family, then use `dreamlake_resource_api_read` for
`GET /namespaces/:ns/thread-order`. It returns `{ revision, threads: [{ id, name }] }`.
Use `dreamlake_resource_api_write` for the discovered
`PATCH /namespaces/:ns/thread-order` operation with
`{ expectedRevision, threadIds }`. Send every returned ID exactly once in the new
order. A conflict means another writer changed the list. Read the list again
before deciding whether to retry. Read back the order after a write.

The Threads list and sidebar adopt the saved order while the browser is open.
Open a backed-up Thread by UUID in another browser signed in to the same account. Offline edits may still be local.
An older deployment can lack this discoverable family.

### Remove a session from the current user's lists

Discover the `session-presentation` family. Read the precise registered or
source-bound native identity with `POST /namespaces/:ns/session-presentation/query`.
Use its revision in the write tool for `PATCH /namespaces/:ns/session-presentation`
with `{ identity, expectedRevision, patch: { deleted: true } }`.
The row is hidden from active and archived lists for this user. The saved session,
transcript, process and other users' preferences are preserved. To undo, read
the current revision and set `deleted: false`. Rediscover permissions or reread
the entry on a conflict. Registry-level archive controls are a separate action.

## Query evaluation trials

An agent definition can allow only `dreamlake_evaluation_trials_query` to analyze a pinned trial snapshot. The tool accepts the Source ID and the [evaluation query](https://docs.dreamlake.ai/api/evaluation-trials) as JSON. It uses the acting namespace and the signed-in caller's Source permissions. The default page size is four and the maximum is ten. Use the returned cursor for more results or narrow the filter if a response exceeds 24,000 bytes.

The model receives the same trial IDs, metrics, null values and selection provenance as the CLI. The tool receipt includes the Source ID, trial snapshot and query digests, view and total rows, so the caller can replay the selection independently.

## Private work in a shared conversation

**In development:** eligible interactive agent users can receive the compact
native tool capability without a manually configured requester/room pair. The
API rechecks existing agent access and current source/room authority, and requires
compatible Chat and runtime versions. Only an explicit agent request carrying
captured native settings can admit this work; human-only messages and delegated
requests cannot. Existing bounded canaries retain their own profile and budget;
invalid canary configuration or an expired canary replay never falls back to
broader native work. Browser support remains separately negotiated.

When a conversation advertises `agent.capabilities.privateWork: 1`, its agent can
start requester-private work using that requester's admitted native tool settings.
The activity appears inside the existing conversation. Private tool context,
approvals and results remain visible only to the requester; ordinary shared
replies remain visible to the conversation. Full access does not authorize
publishing private material to other readers. Private browser tools require a
bound lease and are not included in this capability.

Private work reuses the native session activity, Stop and connected-app approval
APIs. Finishing the shared answer does not stop its ongoing private work. Current
source access, room write authority and the frozen audience are checked during
execution. A retry uses the original immutable request settings and admission.

The requester may select completed assistant text for publication. The review
shows the selected text and the server-resolved current audience, including
source readers who have never posted. Explicit agent readers are listed separately
from humans, using their registered name or exact principal. A bound agent is not
an additional access recipient unless it has a room read grant. Confirmation
appends one canonical message
without automatically waking another agent. Tool output, reasoning and input
messages are not selectable publication material.

Under the conversation's existing API prefix:

- `POST /:id/agent-requests/:requestId/private-work/:workId/publication/preview`
  accepts optional `messageIds` and returns selected text, audience and a
  five-minute `reviewToken`.
- `POST /:id/agent-requests/:requestId/private-work/:workId/publication` accepts
  a stable `id`, the same selection and `reviewToken`.
- `GET /:id/agent-requests/:requestId/private-work/:workId/publication/:id`
  returns `published` with canonical `messageId` and `parentId`, or `not_found`.
  After an uncertain confirmation, retain the publication ID and check this
  receipt. An expired review token does not invalidate an existing receipt.
- `POST /:id/messages/:messageId/reconcile` with `{}` and optional `parentId`
  recovers an uncertain original send. It returns `admitted` with the canonical
  requester-authored message, or durably fences that original ID and returns
  `cancelled`. Only the latter permits reviewing and resending under a new ID.

These endpoints recheck requester and source authority. They do not return
private settings to other readers. Clients must leave private work unavailable
when the capability is absent; deployment of routes alone does not enable it.

### Private browser receipt recovery (unreleased)

The separate `agent.capabilities.privateBrowser: 1` contract remains disabled
until the canonical browser consumer and deployment checks pass. When available,
requester-private browser work uses the existing native file, Library and layout
executors inside the same conversation. Every effect requires an authorized
one-use claim; a lost claim response never permits replay.

Under the private-work path above, `GET /browser/receipts?after=cursor` returns
`{ sessionId, turnId, receipts, cursor, hasMore }`. Each page has at most 32
content-free action receipts with original `actionId`, session/turn and
`browserLease` identity, state, `claimed`, `acknowledged` and expiry. Pass the
opaque owner/session/turn-scoped cursor unchanged for another page. Individual
receipts are available at `GET /browser/actions/:actionId`. Both reads remain
authorized against the current requester, source, room and frozen audience even
after the native work completes; neither returns arguments, results or events.

These reads allow recovery after a lost ACK and full page reload without another
effect. Lost authority leaves recovery unavailable. A receipt is never permission
to execute, renew, reclaim or acknowledge a terminal action. Route deployment alone
does not enable this capability.

### Bounded private tool profile (unreleased)

The next canary policy requires a trusted versioned tool profile. The initial
`browser-file-read@1` profile offers only the canonical
`dreamlake_browser_files_read` plugin. Its normalized declaration revision is
fixed at message admission and retained in the requester-private native archive.
The same tool set limits both model advertisement and dispatch, intersected with
the requester's scopes, any selected AgentDefinition, and browser lease. Missing
browser capability or a changed plugin contract refuses execution; Full access
cannot widen the profile. Normal native conversations keep their existing tools.

The profile is server-selected, never a message, model-tool argument or client
permission preference. Old canary policy versions do not authorize new execution;
existing terminal receipts still require current requester/source/audience
access and do not restart work. The profile remains disabled by default. This
stage does not change execution budgets. New private profile lanes additionally
require the signed runtime capability `webRunToolBudgetGuardVersion: 1` and opt
into `toolBudgetGuardVersion: 1` in their immutable create request. The runtime
refuses a known-impossible next model request before releasing tools, using the
complete serialized input lower bound. Missing support fails before new native
admission; completed receipt recovery does not upgrade or restart older runs.
Ordinary public and native runs do not opt in automatically.

The check cannot guarantee that unknown tool results, later context, elapsed
time or actual reported usage permit a later model answer. Genuine provider
usage and broader tool parity remain separate acceptance requirements.

## Open a native session in web chat

`dreamlake_session_chat_open` is the dedicated `sessions:control` tool for
opening a canonical web chat with Claude or Codex. Supply `environmentId`,
`environmentRevision`, `runtime` (`claude` or `codex`), and `title` (at most
120 characters). The environment must already be saved in your personal
namespace; the selected project or organization does not change the owner.
The environment's exact runner must advertise support for that native provider.
See [Session environments](https://docs.dreamlake.ai/agents/session-environments) for setup and readiness.

Without `prompt`, the tool creates and binds an empty chat. With `prompt`
(at most 4,000 characters), it sends that exact text to the bound agent through
the shared chat message API. Connected assistants require the owner's exact
session-input approval, including in Auto and Bypass modes. First-party web
chat accepts a first prompt only when it is the complete current human request
or appears as a JSON-quoted string in that request. For example, ask to open
Codex with the prompt `"Run the tests and explain the failures"`. Omitting the
prompt lets you type it directly in the new chat instead.

The result contains `conversationId`, `agentId`, `binding`, `href`, `newTab`,
`state`, `message`, and `note`. The launch result card's **Open chat** action
opens the canonical chat in a new tab; the tool does not automatically switch
tabs. The optional first-message response includes the durable command ID and its
current status. Binding readiness and command admission do not prove a provider
process started or completed. Observe progress in that chat.

A partial failure retains the chat, pinned audience, environment revision,
and stable binding/message identities in the tool receipt. The same tool call
with identical arguments resumes that attempt. A fresh call ID in the same
turn is refused with the existing recovery reference, so it cannot silently
create another chat after an uncertain launch. A changed audience or blocked
binding requires inspection; the tool never refreshes the audience to bypass
a refusal. If a first-message acknowledgment was lost and the binding later
became blocked, the same message can recover its already committed command;
it cannot enqueue new input on that blocked binding. Generic resource calls cannot create these launches, bind native
runtimes, or bypass session-input approval with a raw message request.

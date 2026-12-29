<!-- generated from https://cli.dreamlake.ai/projects.md at 0.218.0 0c23ee7f; do not edit -->

# Projects & data

[Upload a project folder](https://cli.dreamlake.ai/project-upload) with a preview and Git-style ignore rules.

## Link sessions and agents to folders and Bindrs

Keep a review session and the agent that reviewed it alongside your project files.
You can link each one to several folders and Bindrs. A link leaves ownership,
sharing, project attachments and the underlying resources unchanged.

Use a CLI with `dl associations --help` and a server with the associations API.
To change a link, own the saved session or have edit access to the agent, and
have write access to the destination. You need read access to both sides to see
a link. A project grant alone gives no access to a linked session or agent.

### Find the IDs

In this example, the saved session belongs to `alex`. The agent, folder and
Bindr belong to `lab`. Use the returned 24-character `id` for each. Use the
saved session ID in `sessions` even when a native conversation UUID is present.

```bash cli-help="associations"
dl sessions list --namespace alex --json
dl agents list --namespace lab --json
dl folders list --project review --namespace lab --json
dl list bindr --project review@lab --json
```

To find a nested folder, continue with `dl folders list --parent-id FOLDER_ID --json`.
Choose a folder node, excluding project roots, files and episodes.

### Add a link

Replace the uppercase placeholders with those IDs. Supply the session or agent first.
Include `--target-namespace` when the folder or Bindr belongs to another namespace.

```bash cli-help="associations add"
dl associations add session SESSION_ID folder FOLDER_ID --namespace alex --target-namespace lab
dl associations add agent AGENT_ID bindr BINDR_ID --namespace lab
```

Either kind of subject can link to either destination. For an extra check on
adds and removals, pass `--project-id PROJECT_ID` with the destination project's
ID. The server refuses the change if the target belongs to another project.

Adding a link again keeps one reference. With `--json`, a successful add returns `{"linked":true}`.

### Check both directions

```bash cli-help="associations list"
dl associations list folder FOLDER_ID --namespace lab
dl associations list session SESSION_ID --namespace alex
dl associations list bindr BINDR_ID --namespace lab --page-size 10 --json
dl associations list agent AGENT_ID --namespace lab --json
```

Look for the matching ID and namespace in each direction. Use `--same-namespace`
to exclude links outside the selected namespace. The default page
has up to 25 visible items. Set `--page-size` from 1 to 50. When `hasMore` is
true, pass the same kind, ID and namespace with `--cursor` and the previous
`nextCursor`. The top-level `canManageLinks` describes the item you listed.
Each row's `canManageLinks` accounts for both endpoints.

### Remove a link

```bash cli-help="associations remove"
dl associations remove session SESSION_ID folder FOLDER_ID --namespace alex --target-namespace lab
dl associations remove agent AGENT_ID bindr BINDR_ID --namespace lab --json
```

You can safely repeat a removal. The JSON result is `{"linked":false}`.
Other links remain. No operation here opens a terminal, uploads history,
runs an agent or changes who can use it.

If a request fails, check the IDs, namespaces and your permissions. An
unreadable or missing item can return 404. A refused request is different
from a successful empty page. If a write returns 409 or the request ends
before you receive a result, list both sides. Retry only if the change is still needed.

### TypeScript

With an authenticated `createClient` from `@dreamlake/dreamlake-cli/api`, use
the same IDs and namespaces. The SDK reads one page per call.

```ts
const session = {kind: 'session', id: sessionId, namespaceSlug: 'alex'} as const
const folder = {kind: 'folder', id: folderId, namespaceSlug: 'lab'} as const
await client.associations.add(session, folder)
const page = await client.associations.list(folder, {pageSize: 10})
await client.associations.remove(session, folder)
```

To find **all** folders linked to an agent, read each page in the agent's
namespace. Keep the subject and filters the same and pass `nextCursor` as the
next request's `cursor` until it returns `null`.

```ts
const agent = {kind: 'agent', id: agentId, namespaceSlug: 'lab'} as const
const folders = []
let cursor: string | undefined
do {
  const page = await client.associations.list(agent, {pageSize: 10, cursor})
  folders.push(...page.items.filter(item => item.kind === 'folder'))
  cursor = page.nextCursor ?? undefined
} while (cursor)
```

## Streaming is the default for new Project moves

New `project move` requests use streaming metadata transfer and preserve eligible
access and external filings by default. The `--stream` flag remains a compatibility
alias. Unsupported server capabilities or access/resource policies stop the move;
there is no fixed-manifest fallback. Keep the exact saved review/key, and confirm
with `--request-file`. A saved streaming review is recognized without `--stream`.
Existing legacy saved reviews still use their original protocol for exact replay;
new legacy admission is rejected by current servers. Existing operations retain
status, decisions, and recovery. These changes apply after this CLI release; an
older installed client may need explicit `--stream`.

DreamLake organizes assets in a hierarchy: a **project** contains
**folders**, **files**, **episodes** and mounted resources. **Bindrs** group
project nodes. A Bindr may belong to a **dataset**.

## Projects

```bash file="terminal"
dl create project my-robots --description "robot captures"   # private
dl create project product-demo --visibility unlisted          # anyone with the link
dl create project shared-set --public                        # public
dl update project my-robots --public                         # flip visibility
dl list project
dl delete project my-robots                                  # soft delete; the slug becomes free
```

Projects are **private by default**; `--public` / `--visibility public`
shares them publicly. `--visibility unlisted` allows anyone with the direct Project
link to read without listing it on public profiles, catalogs or namespace search.
Use `dl update project product-demo --visibility private` to revoke link-only
access. Mounted resources keep their own permissions; share the intended Memos,
Artifacts and other items separately. Restricted Projects must remain private.
`update project` also changes `--name`, `--description`, `--tags`.

> **Warning:** `delete project` is a soft delete with no restore. Everything filed in the
> project (Memos, artifacts, workflows, annotations, envs, Sources) is unfiled
> and kept; its files and episodes stay stored but can no longer be opened; every
> user, team and service-account grant on it is removed; and its slug becomes
> free, so a new project can take it with a new ID. It is refused while a job
> submitted to the project is still queued, running or being cancelled.
> This needs a server with the project deletion contract (issue #1340); before
> it, the endpoint this command uses hard-deleted the project's whole subtree.
> 
> `delete episode` / `delete file` permanently remove the node and its subtree
> (including the underlying storage objects). Every delete prompts for
> confirmation unless you pass `--yes`.

## Move a whole Project and its supported resources

New Project moves use streaming metadata transfer. They retain stable resource
IDs, Memo RTC bindings, content/history and eligible existing access. Membership
is discovered by the server while people continue working; content and media
bytes are not copied by this workflow. Resource support and access policy are
established by the compatible server's explicit streaming capability and preview,
not by installing a newer CLI. Unsupported resource/audience policies stop the
whole request; there is no fixed-manifest fallback or per-Memo move loop.

```bash cli-help="project move"
# Save a read-only streaming review with its stable request/key.
dl project move research --namespace personal --to acme --dry-run --out project-move-review.json
# Confirm that exact saved review; the recipient must accept separately.
dl project move research --namespace personal --to acme --confirm --request-file project-move-review.json
# Accept only with verified destination namespace authority, then wait a bounded time.
dl project move research --namespace personal --to acme --confirm --request-file project-move-review.json --accept-if-authorized --wait
```

Eligible access and external filings are preserved by default. Explicit flags
remain accepted, but saved policies and keys cannot be overridden on replay.
Review server blockers instead of changing access, dropping resources or silently
using the older restrictive RTC checkpoint/room-rotation implementation. The
streaming root Project name stays unchanged; explicit supported Memo renames
must be reviewed and hash-bound before submission. An authorized source namespace member requests and an authorized destination
namespace member accepts. Personal namespaces require their own actor; active
organization members can act for their organization. Project ADMIN alone does
not grant source namespace transfer authority. `--accept-if-authorized` never accepts for another
recipient. `--wait-timeout` remains bounded to 0–60 seconds.

`--stream` remains a compatibility alias. `project transfer-preview` likewise
reviews the complete streaming Project and never submits; its old `--include-note`
partial selection is rejected. Older clients may require explicit `--stream`;
inspect installed help and server readiness independently.

On a lost response, preserve the exact saved review and idempotency key. Use the
known operation's status/progress before retrying; do not create replacement keys
or clear claims/leases. Streaming counters and the final watermark establish
completion. Existing legacy saved reviews retain their original protocol for
exact authorized replay and existing operations keep status, decisions and
recovery. Current servers reject new fixed-manifest Project admission with
`PROJECT_STREAM_REQUIRED`; their deprecated read-only plan cannot authorize new
execution. Individual resource and same-workspace filing commands are unchanged.

## Bindrs

A **bindr** tags nodes in a project's file tree. Episode selectors match a glob
over their name or node path. An exact folder path also works with `--add`;
`--add-folder` selects a folder explicitly, even when its name matches an episode.
Folder tagging tags that node, without moving its children.
Update and delete accept a Bindr name or stable ID;
ambiguous names are refused before writing. Listing the project reveals the IDs.

Create a child with `--parent <name-or-ID>`. Update with `--parent` to reparent,
or `--top-level` to remove its parent. Parent resolution stays inside `--project`;
the server rejects cycles and invalid nesting.

`--add-note` prefers an existing filing in the destination project. Otherwise it
can reference a readable source node in another project in the same workspace;
use `--from-project <slug>` when several source filings match. A retained memo
owned elsewhere is resolved through its canonical owner and can be tagged only
through a currently authorized filing. Tagging never moves or copies the memo,
creates a project filing, or grants access to its readers.

Creating with `--episode` asks for confirmation (`--yes` skips it). Episode tags
are applied one at a time after creation. If a tag request fails, the command
returns an error with the created Bindr ID and the number of confirmed requests;
the Bindr and earlier tags remain. Inspect it before retrying. Update also reports
partial progress when a later membership request fails.

```bash file="terminal"
dl create bindr front-cam --project my-robots --episode "camera/front/*"
dl update bindr front-cam --project my-robots --add "2026/04/*"
dl update bindr front-cam --project my-robots --remove "run-bad"
dl update bindr front-cam --project my-robots --add-note MEMO_ID   # CLI 0.87.0+
dl create bindr planning --project my-robots --parent front-cam
dl update bindr planning --project my-robots --top-level
dl update bindr front-cam --project my-robots --add-folder reports/2026
dl update bindr front-cam --project my-robots --add-note MEMO_ID --from-project research
dl list bindr --project my-robots --json
dl delete bindr front-cam --project my-robots
```

```bash cli-help="create bindr"
# Seed a Bindr with matching episodes without an interactive prompt.
dl create bindr front-cam --project my-robots --episode "camera/front/*" --yes
```

## Datasets

A **dataset** groups bindrs (matched by a glob over their name).

```bash file="terminal"
dl create dataset train-v1 --project my-robots --tags robotics,training
dl update dataset train-v1 --project my-robots --add "front-*"
dl list dataset --project my-robots
dl delete dataset train-v1 --project my-robots
```

## Episodes & files

```bash file="terminal"
dl list episode --project my-robots
dl delete episode run-001 --project my-robots                 # hard-delete episode + its files
dl delete file /camera/front/clip.mp4 --episode my-robots:run-001
```

`delete file` also accepts a folder path to remove a whole subtree.

## Inspect access (CLI 0.45.1)

`project inspect` shows the project's server-computed `permissions`, including
its effective role and `manageGrants`. `project grants` lists direct user/team grants and, on matching servers,
service-account grant IDs, account IDs and roles. It requires the server's current grant-management authority. Grant rows
alone do not describe effective access: organization members retain baseline
Read on organization projects. Project ADMIN is not ownership-transfer authority.
Neither command changes membership or grants.

```bash cli-help="project inspect"
dl project inspect research --namespace acme
```

```bash cli-help="project grants"
dl project grants research --namespace acme
```

In a terminal, inspect shows your role and whether you can manage grants; grants
shows a compact recipient/role table and inherited access. Use `--json` for the
complete server response. Piped output remains JSON for scripts. Both commands
use an explicit owning namespace. A 401/403/404 is a
failure, not an empty access list. They never retry in another namespace. These
CLI additions require 0.45.1 or later; verify installed help after updating. Grant writes below require the updated grant-list contract shipped in backend
#896, including viewerRole, baseline and teams. An older server fails before
POST/DELETE. The server rechecks current ADMIN authority, active membership and
team scope; no command changes membership.

Deleting a project removes its filing relationships. Independently owned Memos
and Sources retain their namespace ownership; their lifecycle is separate from
the project's data subtree. No recoverable project deletion snapshot is promised
by this CLI. Source deletion is terminal; source disable/enable is reversible.

## Workspace or restricted project access

`project access` inspects or changes the workspace-member baseline through the
same Project access endpoint as the product. This requires the companion server
contract; older servers return an error rather than an inferred access policy.
Project IDs and slugs are accepted within an explicit owning namespace.
`--ns` is an alias of `--namespace` for this command; supplying both with different
values is rejected. These flags identify the source workspace, not a destination.

```bash cli-help="project access"
# Inspect current baseline, visibility and your effective authority.
dl project access research --ns acme --json
# Remove the workspace-member Read baseline; explicit grants remain.
dl project access research --ns acme --mode restricted
# A public or unlisted Project must become private atomically when restricted.
dl project access research --ns acme --mode restricted --visibility private
# Restore the workspace-member baseline; this does not make the Project public.
dl project access research --ns acme --mode workspace
# Share by link while keeping the Project out of public discovery.
dl project access research --ns acme --mode workspace --visibility unlisted
```

`workspace` preserves the existing workspace-member Read baseline. `restricted`
removes only that baseline; active namespace owners retain Admin, and existing
user/team grants retain their roles. Independent resource access and other
Project filings remain in effect. Restricted is not an isolation guarantee for
resources that remain independently shared or namespace-readable.

Restricted access can also be selected at creation, without an intermediate
workspace-readable Project:

```bash cli-help="create project"
dl create project "Private review" --namespace acme --access-mode restricted
```

```typescript
const project = await client.projects('acme').create({
  name: 'Private review', accessMode: 'restricted', visibility: 'private',
})
```

Restricted creation first checks the list endpoint's advertised
`accessPolicy` (`apiVersion: 1`, supported modes and `atomicCreate: true`), then
sends one atomic POST. An old server that cannot confirm this capability receives
no creation request. Never create and then PATCH to simulate restricted creation.
A missing/mismatched creation acknowledgment is an unknown outcome; retain any
returned Project ID and inspect before retrying. Omitted access mode keeps the
existing creation payload and default workspace behavior unchanged.

`restricted` with final public or unlisted visibility is refused. `--visibility private`
explicitly authorizes the atomic change to private; omitting it must not
silently hide a public Project. The command does not change recipients, team
membership, resource ownership, or file/Memo content. Use the existing grant and
revoke commands below for recipient access.

Inspect requires Project read access; changes require current Project Admin.
The server checks authority at mutation time. A 404 denial is not an empty
Project. Responses return stable `projectId`, resolved namespace/slug,
`accessMode`, `visibility`, inherited `baseline`, `viewerRole` and
`manageGrants`. JSON is automatic when stdout is piped; diagnostics go to stderr.
A failed or unconfirmed change is never automatically retried in another mode
or namespace. Inspect the same Project to reconcile uncertain outcomes.

TypeScript uses named input fields on the existing namespace-bound API:

```typescript
const projects = client.projects('acme')
const access = await projects.access({ project: projectId })
const updated = await projects.setAccess({
  project: projectId,
  accessMode: 'restricted',
  visibility: 'private',
})
```

The namespace remains explicit; this change does not add a new global default or
replace existing `get`, `grants`, `grant` and `revoke` methods. Client source,
server deployment, published CLI version and installed binary are separate
release states.

## Manage supported project grants (CLI 0.45.1)

The product equivalent is **Projects → Project access** at
`https://dreamlake.ai/acme/projects`. Sign in as a project administrator.
Use an existing active organization member or an active team in that organization.
Team access does not make organization Memos private from other members.

```bash cli-help="project grant"
dl project grant research --namespace acme --user teammate --role WRITE
dl project grant research --namespace acme --team TEAM_ID --role READ
```

```bash cli-help="project revoke"
dl project grants research --namespace acme
dl project revoke research GRANT_ID --namespace acme
```

Use the exact grant ID from the list. Removing a grant preserves other inherited
permissions, including organization baseline Read and namespace-owner Admin.
Denied or uncertain responses are failures; inspect current grants before retrying.
Verify installation and matching server deployment separately. No ownership adapter
is enabled by granting project access.

## Share a Project with another namespace

A Project ADMIN can share a Project with another namespace, personal or
organization. The recipient namespace's OWNER accepts or declines. Once
accepted, members of that namespace get the shared role on the Project. The
role is `READ` or `WRITE`; `ADMIN` cannot be shared, and a share never lets the
recipient run anything as the owning namespace. A Project cannot be shared with
its own namespace. User and team grants are separate and stay as they are.

These commands need a server with cross-namespace Project sharing. `--namespace`
is the owning namespace for `shares`, `share` and `unshare`, and the receiving
namespace for `shared`, `accept-share` and `leave-share`.

```bash cli-help="project share"
# Invite a namespace with READ; nothing is shared until one of its owners accepts.
dl project share research --namespace acme --to partner-lab
# Propose an upgrade; READ stays in effect until the recipient accepts.
dl project share research --namespace acme --to partner-lab --role WRITE
# Downgrade; READ applies immediately, with nothing for the recipient to accept.
dl project share research --namespace acme --to partner-lab --role READ
```

```bash cli-help="project shares"
dl project shares research --namespace acme
```

```bash cli-help="project unshare"
# Use the exact share ID from the list.
dl project shares research --namespace acme
dl project unshare research SHARE_ID --namespace acme
```

`--role` defaults to `READ`. Running `share` again for the same recipient
changes the role. An invitation or an upgrade is a proposal: it gets a new
`revision` and waits for the recipient, and a pending upgrade keeps the current
role in effect. A downgrade needs no acceptance and applies immediately.
`unshare` withdraws a pending invitation or ends an active share.

The recipient side works from the receiving namespace:

```bash cli-help="project shared"
dl project shared --namespace partner-lab
```

```bash cli-help="project accept-share"
# Accept exactly the revision you reviewed in the list.
dl project shared --namespace partner-lab
dl project accept-share SHARE_ID --namespace partner-lab --revision 3
```

```bash cli-help="project leave-share"
# Decline a pending invitation, or leave a Project already shared with you.
dl project leave-share SHARE_ID --namespace partner-lab
```

`shared` lists active shares, pending invitations and upgrades for every member
of the namespace, and every member may accept them. Only an owner may decline or
leave. `accept-share` requires `--revision`. If the owning side changed the proposal after you listed it, the
server refuses the stale revision; list again and review the new one.
`leave-share` always ends the whole share. On an active share with a pending
upgrade it removes the current role as well as the proposal; to keep the
current role, leave the upgrade unaccepted.

Each share has `id`, `projectId`, `projectSlug`, `sourceNamespace`,
`targetNamespace`, `role`, `proposedRole` and `revision`. `role` is `null` while
an invitation is pending, and `proposedRole` is `null` when nothing is waiting.
`projectId` and `sourceNamespace` stay stable when the Project is renamed, so use
them to address a shared Project. In a terminal, lists print a table and changes
print one summary line; `--json` or piped output is the server's JSON, and
`unshare` and `leave-share` print `{ "shareId", "revoked": true }` and
`{ "shareId", "removed": true }`.

Each change sends one request and is never retried. The CLI checks that the
returned share names the same Project, namespaces and role it asked for. If that
check fails, or the request fails without a clear refusal, the outcome is
unknown: list the shares before trying again. A 401, 403 or 404 is a failure,
not an empty list.

TypeScript uses the same namespace-bound API:

```typescript
// Sending side: propose, then list. Role defaults to READ when omitted.
const source = client.projects('acme')
const proposed = await source.shareWithNamespace({
  project: projectId, targetNamespace: 'partner-lab', role: 'WRITE',
})
const { shares } = await source.namespaceShares({ project: projectId })

// Receiving side: list, then accept the exact revision that was reviewed.
const recipient = client.projects('partner-lab')
const { shares: incoming } = await recipient.sharedProjects()
const invitation = incoming.find(share => share.id === proposed.id)!
await recipient.acceptSharedProject({ shareId: invitation.id, revision: invitation.revision })

// Later, end the share from either side. These are alternatives; either one ends the whole share.
await recipient.leaveSharedProject({ shareId: invitation.id })
// await source.revokeNamespaceShare({ project: projectId, shareId: proposed.id })
```

`shareWithNamespace` uses `READ` when `role` is omitted. Mutations that the
server answers with an unexpected share throw `ApiError` with
code `project_namespace_share_unconfirmed`. Types: `ProjectNamespaceShare`,
`ProjectNamespaceShareList` and `ProjectNamespaceShareRole`.

## Project attachment access (CLI 0.62.0)

Independent resource share links remain available. Explicit Project user/team
READ grants add read access to all current and future attached resources; WRITE
and ADMIN add supported content editing. They do not grant resource sharing
management, deletion, ownership transfer, infrastructure credentials or any
access to a filed Host (see [Hosts in Projects](#hosts-in-projects)). Public Project visibility
alone never exposes private attached resources. Resource-own access and all live
Project grants are combined at the canonical resource URL.

Detaching a resource, revoking a Project grant, or leaving its granted team
removes only that source of access. A resource attached to several Projects keeps
access through the others. No resource share links or acceptance records are
created, copied or revoked by Project sharing. Attach requires the target
Project's content-create permission and the resource's own sharing-management
permission; readable content cannot be redistributed by a reader.

Available in CLI 0.62.0 with the companion Project-sharing backend release.
Ownership transfer remains separately execution-gated. Check installed help
and server support before relying on attachment commands.

File a registered Repo from the same namespace under `sources/`. The Project tab shows its remote and snapshots. Project filing preserves the Repo’s existing namespace access. Use `--parent` to select another Project folder.

```bash
dl project attach research --namespace acme --type repo --resource "$REPO_ID"
```

**CLI 0.142.0+:** the `dash` attachment files the current Project’s live experiment browser under
`experiments/Dash`. Click the node to browse folders, runs and their data in the
Project’s right panel. The Project ID is resolved automatically. Pass `--parent`
with a folder node ID to choose another location on the first attach. Repeating an
attach keeps the original placement. Detaching removes only the tree entry.

```bash
dl project attach research --namespace acme --type dash
dl project detach research --namespace acme --type dash
```

Attach other resources by database ID (Artifact uses its database ID, not its artifactId):

```bash cli-help="project attach"
dl project attach research --namespace acme --type note --resource "$MEMO_ID"
dl project attach research --namespace acme --type host --resource "$HOST_ID" --bindr robots
```

`--bindr <name-or-id>` (CLI 0.132.0+) also adds the filed node to one Bindr in the
same Project. It applies to every type except `source`, whose Project reference
is not a tree node. The CLI resolves the Bindr before filing, so an unknown or
ambiguous name changes nothing. It then files the resource and adds the
returned `nodeId` with the same request as `POST /bindrs/:id/members`. If that
add fails, the filing is kept: the command exits 1 and prints (or, with
`--json`, emits `status: "partial"` with) the `nodeId`, the Bindr and the
reason. Run the same command again to finish. Filing is idempotent and returns
the same node, and adding a node that is already a member is idempotent (the
server still answers `added: true` with an unchanged `memberCount`). Nothing is
unfiled automatically.

```bash cli-help="project detach"
dl project detach research --namespace acme --type note --resource "$MEMO_ID"
```

Supported types are `note` (Memo), `artifact`, `annotation`, `workflow`, `env`,
`source` and (CLI 0.132.0+) `host`. Source uses the existing whole-Source Project reference. A Source name
can be read through a Project grant without namespace listing authority; the
client resolves its exact name with current authorization rather than enumerating
other Sources. A denial is a failure, never an empty list or successful mutation.

Project content writers may obtain temporary upload credentials only when the
backend can restrict them to that resource. Custom S3/MinIO static credentials
and an unscoped STS fallback are never issued through Project-only authority;
these configurations return `DELEGATED_UPLOAD_UNSUPPORTED` (403) rather than
exposing the server identity. Existing namespace-member upload behavior remains
separate from Project inheritance.

### Hosts in Projects

**CLI 0.132.0+; requires a server that supports Host filing.** A Host's owner can file it in
a Project in the same namespace where they have content-create (WRITE)
permission:

```bash
dl project attach research --namespace acme --type host --resource "$HOST_ID"
dl project attach research --namespace acme --type host --resource "$HOST_ID" --bindr robots
dl project detach research --namespace acme --type host --resource "$HOST_ID"
```

To tag an already filed Host into a Bindr, run the attach again with `--bindr`
(it returns the same node), or use the returned `nodeId` with
`bindrs(ns, project).addMember(bindr, nodeId)` in TypeScript. A Bindr tag is
placement too and grants no host access.

Filing is placement only. Organization members who can read the Project, now
and later, see the Host's name, ID and who filed it; public-Project viewers,
external grantees and service accounts do not. They see no enrollments, Unix
users, machine IDs or status. No Project role, Project share or bindr tag
confers SSH, terminals, lifecycle, metrics, checks or jobs on a Host: connecting
still needs an explicit [host connection grant](https://cli.dreamlake.ai/host-enrollment#share-connection-access)
from its owner. Unfiling needs Project content-delete permission, or being the
Host's owner; the CLI then leaves the decision to the server. Unfiling and
revoking Project grants leave host connection grants unchanged.

Moving the Host to another namespace removes its Project placements:
`dl hosts move --dry-run` shows `Project placements: N will be removed`
(`projectPlacements` in `--json`). A whole-Project move to another namespace is
refused while a Host is filed in the Project, through the existing move
blockers (`PROJECT_RESOURCE_TRANSFER_UNSUPPORTED`, `UNSUPPORTED_PROJECT_CONTENT`
or `PROJECT_STREAM_RESOURCE_UNSUPPORTED`, "remove this attachment"). Unfile the
Hosts first with `dl project detach --type host`, then move the Project.

`--accept-if-owner` remains a compatibility alias for `--accept-if-authorized`.
Both use current server action capabilities; neither bypasses source or destination
authorization or unsupported access-preservation blockers.

## Interactive permissions

**CLI 0.117.0+.** Interactive permissions require the compatible backend
audience and access-policy endpoints. Earlier clients retain their existing
direct-grant commands.

```bash cli-help="project permissions"
# Choose organization and Project with the keyboard.
dl project permissions
# Or select the owning namespace and exact Project up front.
dl project permissions research --namespace acme
```

Use arrows and Enter to select, type to filter people, and Ctrl-C to cancel.
The screen shows exact namespace/Project ID, effective named users and why each
has access, membership/public baselines and namespace-owner recovery. It also
shows organization members who have no Project access. Anonymous/public visitors
are an open audience; direct grants are not an exhaustive list of people.

Choose a person or team and READ/WRITE/ADMIN, revoke one grant, or switch between
Workspace and Restricted. Every write has a preview and confirmation defaulting
to No. Revocation previews the highest surviving source for each affected person.
Access is refreshed before submission; a changed snapshot requires another
review. Cancellation before confirmation submits no writes. A lost or invalid
mutation receipt stops the flow with an unknown-outcome message; read current
state before retrying. Changes to other access sources may occur after review.

```bash cli-help="project audience"
dl project audience research --namespace acme --json
```

`project audience` and TypeScript `projects(namespace).audience({project})` use
the server's ADMIN-only, consistent human-audience snapshot. Unsupported or
incomplete responses fail closed. The server refuses an inventory above 1,000
rows in a grant/member source or 1,000 candidate users with
`PROJECT_AUDIENCE_TOO_LARGE`, rather than pretending a partial list is complete.
The established `grant`, `grants`, `revoke`, `inspect` and JSON commands remain
available for scripts. Independent attached-resource shares remain separate.

A Project with no accepted namespace share returns the same `apiVersion: 1`,
`complete: true` snapshot as before. Once a share is accepted, the response is
`apiVersion: 2` with `complete: false` and a `namespaceAudience` list of
`{ kind: "namespace", shareId, namespace, role, membersListed: false }`. Members
of a shared namespace are not listed, so `people` and their sources describe
only independently named access paths: grants, membership, owners and public.
Someone listed with no named path, or whose last named path a revocation would
remove, may still have access through a shared namespace. The terminal view and
revoke and mode previews show the shared namespaces and say so instead of
claiming "no Project access". Any other version, a v2 response without a
shared namespace, or a list longer than its `limit` fails closed. In TypeScript,
`ProjectAudience` is `ProjectAudienceV1 | ProjectAudienceV2`; check `apiVersion`
before reading `namespaceAudience`.

## Rename and project addresses

New projects created without an explicit slug follow their display name. A
custom slug remains fixed on later name changes. Older projects preserve their
existing address until you explicitly enable automatic updates.

```bash cli-help="project rename"
dl project rename research "Research Results" --namespace my-team
dl project rename research --namespace my-team --slug stable-research
dl project rename stable-research --namespace my-team --auto-slug
```

The command reads the project, then submits its stable ID and observed address
revision. It requires Project ADMIN. A stale edit or occupied address fails
without changing the name or slug; it never chooses a numbered fallback.
`--slug` and `--auto-slug` cannot be combined. The JSON result contains the
canonical `slug`, `slugMode`, `slugRevision`, and stable project `id`.

Previous browser links still locate the project under its current permissions.
Historical slugs are reserved for that project and cannot be claimed by another
project. Use stable IDs in integrations; the canonical-location API resolves old
browser addresses without redirecting a write. After a timeout, inspect the
project ID before retrying.

The TypeScript API follows the same contract:

```ts
await client.projects('my-team').update(projectId, { name: 'Research Results' });
await client.projects('my-team').update(projectId, { slug: 'stable-research' });
await client.projects('my-team').update(projectId, { slugMode: 'auto' });
```

## Folder and Bindr visibility

`Private` limits access to existing Project collaborators. `Unlisted` allows a
direct link while hiding the item from public discovery. `Public` appears in
accessible project listings. Existing unset visibility retains inherited behavior.
Changing visibility requires Project ADMIN.

```bash cli-help="folders visibility"
# Read the current folder visibility and version.
dl folders visibility FOLDER_ID --json
# Share this folder by link without listing it publicly.
dl folders visibility FOLDER_ID unlisted
```

```bash cli-help="bindrs visibility"
dl bindrs visibility BINDR_ID --json
dl bindrs visibility BINDR_ID unlisted
```

```bash cli-help="update bindr"
dl update bindr research --project my-robots --visibility unlisted
```

Creation also accepts `dl create bindr research --project my-robots --visibility
unlisted`. The CLI reads the current timestamp before visibility updates and
sends one guarded write. `--expected-updated-at` on the direct-ID commands adds
a caller-supplied version check. If a response cannot be confirmed, read the
current visibility before deciding whether to retry.

Ordinary files inherit their folder's visibility; explicitly private subfolders
and independently private resources remain private. A Bindr shares its grouping
and grants no new access to its members or its Project. Native runs still require
a signed-in Project reader. See the [folder visibility contract](https://docs.dreamlake.ai/workspaces/folder-visibility/).

## Saved URLs

Use [Links](https://cli.dreamlake.ai/links) to save web and DreamLake URLs as ordinary files in Projects, Sources, and Bindrs. The guide
covers list, add, read, update and remove commands, immutable resource IDs,
creation recovery, version conflicts, and the TypeScript API.

## Mount and list Sources

Mount an existing Source in a Project folder by Node ID or in a Bindr by its
name or ID. Choose a directory inside the Source with `--source-path`.

```sh
dl project attach research --namespace acme --type source --resource "$SOURCE_ID" --parent "$FOLDER_ID" --source-path datasets/train
dl project attach research --namespace acme --type source --resource "$SOURCE_ID" --bindr "Training" --source-path datasets/train
dl project sources research --namespace acme --parent "$FOLDER_ID"
dl project sources research --namespace acme --bindr "Training"
```

Without a destination, listing shows the Project's Sources. Use `--json` to
read the page and pass its `nextCursor` to `--cursor` for the next page. Pass
`--source-path ''` to open the whole Source. Omitting the flag preserves an
existing mount's directory. A Bindr mount first establishes the Project
binding. If the Bindr request fails, the CLI reports the confirmed Project
binding and exits with status 1. The server still applies access rules to the
whole Source.

The TypeScript SDK exposes the same operations. Use the exact Bindr name.

```ts
const projects = client.projects("acme");
await projects.mountSource("research", sourceId, {
  folderId,
  sourcePath: "datasets/train",
});
const page = await projects.listSources("research", { bindrName: "Training" });
```

Pass `bindrName` to `mountSource` for a Bindr mount. If its second request
fails, `SourceBindrMountError.projectMount` carries the confirmed Project
receipt. Folder placements and subtree paths require compatible server support.

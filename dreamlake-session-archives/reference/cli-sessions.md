<!-- generated from https://cli.dreamlake.ai/sessions.md at 0.225.0 98d0e33f; do not edit -->

# Terminal sessions

## Choose how to collect a session

| Goal | Command |
| --- | --- |
| Browse saved sessions | `dl sessions list`, `show` or `search` |
| Register remote metadata | `dl sessions sync --target TARGET_ID` or `dl sessions sync --all` |
| Upload a deliberately selected conversation file | `dl sessions upload-conversation` |
| Scan local history without uploading | [`dl ss scan`](https://cli.dreamlake.ai/session-sync#scan-locally) |
| Continuously sync approved local directories | [`dl ss setup` and `dl ss start`](https://cli.dreamlake.ai/session-sync) |

Linking an existing session to a resource does not authorize collection.
Remote discovery remains metadata-only. A local sync can include conversations
only within an approved source's scope.

Use [folder and Bindr links](https://cli.dreamlake.ai/projects#link-sessions-and-agents-to-folders-and-bindrs)
to file a reference to a saved session without opening it or sharing history.

CLI **0.74.1 or later** provides `dl sessions`, which shares saved terminal
descriptors with the DreamLake Sessions page. The matching `terminal-sessions`
API and terminal gateway Codex launch support are required. Updating the CLI
does not deploy those server capabilities.

Use **0.74.1 or later** for native and npm installations. Version 0.74.0 omitted
the required WebSocket Origin header in its compiled client and could not attach
to the production terminal gateway. Saved descriptors from 0.74.0 remain usable.

A descriptor binds the selected target, host enrollment, Unix user, working
directory, and exact Codex session UUID. It contains no credentials or transcript.
The remote host must already have that conversation under the selected user's
Codex state, the requested directory, and `codex` installed. Persistent terminals
use `tmux`; CLI **0.81.0+** with a matching gateway can connect directly when
tmux is unavailable. A session
UUID does not move a conversation between computers or users.

The [canonical AGY runner](https://cli.dreamlake.ai/sessions/control#canonical-agy-runner-cli-02028),
available in CLI 0.202.8, uses the same chat thread, composer and history with an
opaque native identity. Its explicit opt-in requires matching server admission;
installing the CLI does not enable the backend, Studio or GUI gates. It remains
separate from the native UUID registration and terminal-opening commands below.

## Open Threads in the browser

Use the **Threads** sidebar entry for the selected organization. The **Sessions**
entry at the bottom opens native sessions. A Thread restores the saved layout
in a browser signed in to the account that backed it up. Unsynced edits may remain local.

```bash cli-help="threads"
dl threads --namespace example-org
dl threads 01a00000-0000-7000-8000-000000000002 --session saved-session
```

In the browser command palette, use `/new thread Launch review` to save the current panels and `/thread Launch review` to reopen them.

These commands print links. Create, edit, archive, and restore saved Threads
in the signed-in browser. A link preserves the existing resource permissions
and opens the layout without starting a runtime.

The TypeScript SDK exports `threadsUrl(namespace)` and
`threadUrl(id, { session })` from
`@dreamlake/dreamlake-cli/api`. Both return strings without making API calls.

## Registration and visibility (0.82.0+)

New sessions in a personal namespace default to public unless the creating
command selects private visibility. Organization namespaces require private
sessions, and native registration there defaults to private. A registered
Antigravity (AGY) session is private by default everywhere.
Public uses DreamLake PUBLIC read semantics: anyone can read session metadata and
an uploaded, redacted conversation. It does not grant terminal execution, resource
editing, or access to linked private Memos/artifacts. Private and team sessions
retain their existing access rules. Existing records without a visibility field
remain private/team; synchronization never resets an existing sharing choice.

Use `--visibility private` when creating/registering/syncing new sessions. This
option affects new records only. To change an existing session explicitly:

```bash cli-help="sessions visibility"
dl sessions visibility <saved-id> --namespace <personal-namespace> --visibility private
```

Register a native Codex, Claude or AGY UUID without a host, gateway, or terminal process:

```bash cli-help="sessions register"
dl sessions register --provider codex --session <native-uuid> --cwd /absolute/repository --json
# Explicit private override for a new registration:
dl sessions register --provider claude --session <native-uuid> --cwd /absolute/repository --visibility private --json
# From inside a Claude Code session: register it, print the saved ID and the control send recipe,
# and write an env file other shells can source so their note/artifact writes link to it:
dl sessions register --provider claude --session "${CLAUDE_SESSION_ID:-$CLAUDE_CODE_SESSION_ID}" --cwd "$PWD" --visibility private --write-env "$HOME/.dreamlake/sessions/current.env"
# From inside an Antigravity (AGY) session:
dl sessions register --provider agy --session "$ANTIGRAVITY_CONVERSATION_ID" --cwd "$PWD"
```

An AGY registration saves metadata only. It appears in `sessions list`, and Memo
and Artifact writes link to it. DreamLake cannot open it in a terminal, send it
messages or store its transcript; continue it with `agy --conversation <uuid>` on
its own machine. It needs a server release that accepts AGY registration; an older
one answers HTTP 400.

This returns a **saved descriptor ID**, distinct from the native UUID. In **CLI
and TypeScript 0.141.0+** with the matching server release, registration
uses the effective CLI namespace, including repository, profile, and opted-in
[remote-managed defaults](https://cli.dreamlake.ai/auth#remote-managed-namespace-defaults). An explicit
`--namespace` overrides that destination. Registration is idempotent for the
namespace/owner/provider/native ID: registering the same provider and UUID again
in that namespace returns the existing saved session. It reuses an unambiguous existing
registration; conflicting saved identities require explicit selection. Without
`--json` the command prints the saved ID, the recipe that lets a runner message
it (one `control restart --permission … --raise` that records the level — a
registered session has none, and a runner refuses a turn for a session
without one, `--permission` on `send` notwithstanding — then plain
`control send` / `control status`) and, with `--write-env <path>`, the file it wrote:
`export DREAMLAKE_TERMINAL_SESSION_ID='…'` and `export
DREAMLAKE_SESSION_NAMESPACE='…'` (exported, so `source`-ing it hands the pair to
every `dl` process that shell starts), mode 600, the explicit
saved-session context described below. The
[`/dreamlake` Claude Code skill](https://cli.dreamlake.ai/dev/claude-code-skill) wraps exactly this
command.
Changing the default does not move or duplicate a previously registered native
conversation. If it exists only in another namespace, registration stops with a
conflict. Creating a separate registration requires an explicit destination and
copy opt-in:

```bash
dl sessions register --provider codex --session <native-uuid> --cwd /absolute/repository --namespace fortyfive --allow-copy --json
```

A 409 `OPERATION_CONFLICT` means another update was in progress. `sessions register`,
the wrappers and the SDK's `register` retry it, with at most four requests within
30 seconds. Other conflicts and conversation uploads are not retried.

`--allow-copy` creates metadata only; it does not transfer the existing transcript or links.
Upload the transcript to the returned saved ID explicitly. Re-uploading identical
content to the same saved ID is idempotent; changes update its revision with a
concurrency check. `upload-conversation` takes a saved ID and never creates a new
session. To update an older session after changing your default, pass its original
`--namespace`. Explicit saved-session environment context remains pinned to its
existing namespace.

A Codex or Claude JSONL upload (`upload-conversation`, the `dl codex`/`dl claude`
upload on exit and runner `sync`) also sends the transcript's token usage records:
call ids, model names, timestamps, token counts and whether a call finished or was
interrupted, never message text. An interrupted call's usage shows as partial or
unknown, not as complete. The
server counts each model call once, so re-uploading or resuming a session does not
count it twice. A server that does not accept usage records receives the
conversation alone.

The TypeScript `client.sessions(namespace).register(...)` also uses that scope,
including `dl claude`/`dl codex` and runner-created registrations. The SDK's optional
`allowCopy: true` is the same explicit cross-namespace opt-in.

A metadata-only session has `archiveOnly: true`, null `launch`, and no host
binding. It can be linked and read but cannot open a terminal. A later verified
host registration with the same owner/provider/UUID and exact cwd can bind the
same descriptor, preserving privacy and resource links.

CLI 0.82.0+ automatically registers metadata after an acknowledged Memo/artifact
content write when `CODEX_THREAD_ID`, `CLAUDE_SESSION_ID` or AGY's
`ANTIGRAVITY_CONVERSATION_ID` supplies an exact native UUID. When the ids of two
agents are set, one was started inside the other and neither is used. `CLAUDE_CODE_SESSION_ID`, which Claude Code exports to every command it
runs, is accepted as the Claude fallback, so writes made from inside a Claude
Code session link without any setup; an explicit `CLAUDE_SESSION_ID` wins when
both are set. Set `DREAMLAKE_SESSION_VISIBILITY=private` for a private new registration,
or `DREAMLAKE_SESSION_AFFILIATION=0` to disable affiliation. Explicit saved context
uses `DREAMLAKE_TERMINAL_SESSION_ID` with `DREAMLAKE_SESSION_NAMESPACE`.
No transcript is uploaded unless an export is explicitly selected.

If the CLI says **Content saved; optional session metadata was not fully recorded**,
do not repeat the content write. A `terminal_session_copy_requires_explicit_namespace`
conflict means that the native session is already saved in another namespace. Select
that existing saved ID and use `sessions link` with its session namespace and the
resource namespace; changing the working directory does not resolve this conflict.
For `terminal_session_identity_ambiguous`, identify the exact saved session before
linking. Do not enable `--allow-copy` merely to repair a missing resource link.
For other registration failures, check identity and namespace before retrying
`sessions register`; retry `upload-conversation` separately if needed.
`terminal_access_denied` from `sessions targets` is an execution/discovery authority
failure, not evidence that the Memo save failed. Metadata registration does not
need target discovery. Do not change enrollment credentials to repair attribution.

Conversation upload redacts recognized credential assignments, authorization
headers, common provider tokens, JWTs, private keys and signed URL parameters in
all message roles. The API repeats redaction and sanitizes historical archive
reads, including archives made public later. Pattern detection cannot recognize
every arbitrary secret: review a selected export and remove custom secrets before
publishing. Private reasoning and binary attachments are omitted by native import.

Public session unlock icons appear on hover or keyboard focus. Private sessions
keep an orange lock visible in lists, details and session navigation.

## Start Claude Code or Codex under DreamLake

```bash cli-help="claude"
# Interactive Claude Code, registered private before it starts, acceptEdits (workspace-write):
dl claude
# One headless turn at plan level; everything after the wrapper's flags goes to claude unchanged:
dl claude --permission read-only -p "Summarize the open PRs" --model opus
```

```bash cli-help="codex"
dl codex --permission full-access "Fix the failing test"
```

`dl claude …` mints the native session UUID, registers it
(`sessions register`, idempotent, private by default) **before** Claude Code
starts, writes the env file `~/.dreamlake/sessions/<uuid>.env`, and runs
`claude --session-id <uuid> --permission-mode <mode> …` with
`DREAMLAKE_TERMINAL_SESSION_ID` / `DREAMLAKE_SESSION_NAMESPACE` exported, so
every `dl` call the session makes links to it and the
[hook relay](https://cli.dreamlake.ai/dev/claude-code-hooks) finds it without a lookup. `--permission`
maps `read-only` / `workspace-write` (default) / `full-access` onto `plan` /
`acceptEdits` / `bypassPermissions` (Codex: `--sandbox read-only` /
`workspace-write` / `danger-full-access`). Every provider flag that would make
the process run under something other than the recorded level is refused with
the wrapper flag to use instead: Claude `--session-id`, `--permission-mode`,
`--dangerously-skip-permissions`, `--permission-prompt-tool`,
`--allowedTools` / `--disallowedTools`; Codex `--sandbox` / `-s`,
`--ask-for-approval` / `-a`, `--full-auto`,
`--dangerously-bypass-approvals-and-sandbox` and `-c` / `--config` overrides
of `sandbox_mode`, `approval_policy` or `sandbox_*`. Anything after `--` goes
to the provider literally. The terminal
is handed over untouched; Ctrl-C reaches the provider, not the wrapper. When
the provider exits the wrapper beats `stopped`, uploads the transcript
(`--no-upload` skips it; a failure names the `upload-conversation` command to
retry) and exits with the provider's exit code. Before the launch, stderr
names the saved session and the recipe that lets a runner message it (below).

`dl codex …` cannot register first: Codex has no `--session-id` and
names its thread only in its own rollout file. The wrapper runs
`codex -C <cwd> --sandbox <mode> …`, then adopts the **one** rollout created in
this directory at or after the moment the launch began (a rollout from before
it, however recent, is another session's; rollouts of the session's own subagents
are not counted), registers it, writes its env file
and uploads the transcript; with none it reports `no rollout created`, with
several it names them, and in both cases registers nothing and prints the
`sessions register --provider codex --session <thread-id>` line to run by
hand. Unless `--no-upload` is set, it reads the rollout first: a refused file registers
nothing, and the wrapper prints the reason and the `sessions register` command that
saves the session without its transcript. Inside the session, `dl` calls link through the
`CODEX_THREAD_ID` Codex sets. Both wrappers start the provider in a clean
environment: an inherited `DREAMLAKE_TERMINAL_SESSION_ID` /
`DREAMLAKE_SESSION_NAMESPACE` pair (a sourced env file, a parent agent
session) and inherited provider identities are dropped, so a child's writes
never link to its parent's session.

Registration records no permission level (the route takes none), and a runner
refuses a turn for a session without one (`permission_level_unknown`) —
`--permission` on `control send` does not help. The recipe both wrappers
print is therefore one `sessions control restart <id> --permission <level>
--raise --namespace <ns>` (a raise from "unrecorded": confirmed on a terminal,
on a runner started with `--max-human-permission <level>`), which records the
level the wrapper launched with, followed by plain `control send`. The same
recipe is printed by `sessions register`.

## Claude Code and observed states

Provider-aware clients also list and open Claude Code sessions registered by a
compatible machine collector. Use `--provider claude --session <uuid>` when
saving one explicitly, and `--claude-config-dir <absolute-path>` if it uses a
custom Claude configuration root. `--codex-session` remains the Codex-compatible
UUID option. The default provider is Codex.

```bash
dl sessions create --provider claude --session <uuid> --target <target-id> --cwd /absolute/repository --namespace bob
```

The descriptor reports the agent tool separately from `modelProvider`. Its
`runState` and `runStateObservedAt` describe the latest machine observation;
stale observations become `unknown`. `running` confirms a matching process,
not active model work. Supported native Codex daemons additionally report
`working`, `waiting`, `idle`, or `error` through metadata-only status reads. Listing does not open terminals or SSH-poll each row.
Use `sessions status` for the selected managed terminal's current lifecycle.
Claude resumes with its existing permissions and login; the CLI adds no bypass.
These additions require matching provider-aware API, gateway and collector releases.

## Link memos and artifacts (0.78.0+)

With the matching resource-session API deployed, a saved session can be linked
to multiple memos, artifacts and annotations, including resources in another namespace.
Annotation links require CLI 0.133.0+ and the companion resource-relationships API release.
Linking requires resource write access and session read access. Every list checks
both permissions again; sharing a resource does not share its terminal.

```bash cli-help="sessions link"
dl sessions link SESSION_ID --namespace bob \
  --resource-namespace fortyfive --note MEMO_ID --json
dl sessions link SESSION_ID --namespace bob \
  --resource-namespace fortyfive --artifact loss-plot --json
dl sessions link SESSION_ID --namespace bob \
  --resource-namespace fortyfive --annotation training-run --json
```

```bash cli-help="sessions unlink"
dl sessions unlink SESSION_ID --namespace bob \
  --resource-namespace fortyfive --artifact loss-plot --json
```

```bash cli-help="sessions resources"
dl sessions resources SESSION_ID --namespace bob --page-size 25 --json
```

`resources` returns bounded pages (maximum 50); continue with its `nextCursor`.
These commands only change or read affiliations. They never open, start or stop
terminals and never modify Memo, Artifact or Annotation content. A manual link
is an association, not proof that the session authored the resource.

For an annotation, use its current/old slug or immutable storage name. For an
artifact, use its logical ID. `--note` uses the stable 24-hex Memo ID. The saved
terminal session ID is 24 hex characters and is scoped by `--namespace`.

Memo creation and confirmed body/section changes are attributed by the Memo server,
using the same optional identity as [Memo presence](https://cli.dreamlake.ai/notes/collaboration).
`DREAMLAKE_TERMINAL_SESSION_ID` selects an exact owned saved session; native
`CODEX_THREAD_ID`, `CLAUDE_SESSION_ID`, `CLAUDE_CODE_SESSION_ID` or
`ANTIGRAVITY_CONVERSATION_ID` supplies a typed
session identity. Explicit `DREAMLAKE_SESSION_ID` plus
`DREAMLAKE_SESSION_PROVIDER=codex|claude|agy` is also supported. Ambiguous native
identities are not guessed. New attribution-only records start private, with no
launch target or transcript upload. Existing session visibility is preserved.

Use `dl memos contributors NOTE --json` to distinguish server-observed
`created`/`edited` evidence from a manually linked session (`contribution: null`).
No-op and failed edits, reads and presence announcements do not become contributions.
The new CLI does not issue a second Memo link request after content writes.

Sessions and source are separate, optional context. Inside a GitHub checkout, CLI
0.203.0+ also sends the repository, directory and `HEAD` commit with Memo writes
and artifact pushes. The server records them as the resource's source (per version
for artifacts, with the saved session when it can be resolved). Missing provenance
never fails a write. To recover context, read both: `dl memos contributors MEMO --json`
and `dl memos source MEMO --json` for a Memo, and `dl artifact meta show ID --json`
plus the per-version `source` for an artifact. See [Memo source](https://cli.dreamlake.ai/notes/source) and
[Artifact source](https://cli.dreamlake.ai/artifacts#artifact-source-optional-provenance).
`DREAMLAKE_SOURCE_DETECTION=0` stops automatic source detection.

Artifact pushes retain the client-side registration/link path: at most one lookup
and one idempotent metadata write, a three-second combined deadline and no retry.
Missing or ambiguous registration warns without changing the successful content
result. Retry only metadata operations, never the content write.
`DREAMLAKE_SESSION_AFFILIATION=0` disables automatic attribution and affiliation.
Historical resources require exact evidence or an explicit link; they are not
assigned by guessing authorship.

## Resource relationships and history

These commands require CLI 0.133.0+ and the companion resource-relationships API release.
The Memo editor and Artifact/Annotation side panels read the same records.
They keep content edits, relationships and saved-session associations separate.

```bash cli-help="resources relationships"
dl resources relationships note MEMO_ID --json
dl resources relationships artifact ARTIFACT_CATALOG_ID --json
dl resources relationships annotation ANNOTATION_CATALOG_ID --json
dl resources relationships annotation ANNOTATION_CATALOG_ID --cursor NEXT_CURSOR --json
```

```bash cli-help="resources link"
dl resources link note MEMO_ID artifact ARTIFACT_CATALOG_ID --description "Supporting chart" --json
dl resources link note MEMO_ID annotation ANNOTATION_CATALOG_ID --json
```

```bash cli-help="resources unlink"
dl resources unlink RELATIONSHIP_ID --json
```

```bash cli-help="resources history"
dl resources history annotation ANNOTATION_CATALOG_ID --json
dl resources history artifact ARTIFACT_CATALOG_ID --before NEXT_CURSOR --json
```

`relationships`, `link` and `history` use stable resource catalog IDs: 24 hex
characters for `note`, `artifact`, `annotation` and `repo`, a UUID for
`infra_stack`, or a 64-hex attribution context ID for `session`. An artifact's
logical ID, annotation slug, title or native session UUID is not a catalog ID.
Use `id` from `dl annotation get NAME --namespace NAMESPACE`.
`dl artifact list --namespace NAMESPACE --json` returns artifact catalog rows
containing `resourceId`; the logical
`artifactId` remains the identifier for artifact publication and saved-session links.

`link` records `related_to`, requires write access to the source and read access
to the target, and is idempotent for the same source, target and relation.
Its optional description has a 1,000-character limit. Re-linking replaces the
relationship properties; omitting the description clears the previous one.
Read back `relationships`
to verify the saved record and its returned 64-hex ID. `unlink` uses that ID,
requires source write access and succeeds if already absent. It removes only
the relationship. Neither operation grants access, changes sharing or edits
content. On an uncertain response, read back before retrying; never repeat a
content write to repair a relationship.

Relationships are filtered by current access to both ends. Each page scans up
to 100 records; pass its exact `nextCursor` as `--cursor` to continue. History
reads at most 50 scanned events per page; use its `nextCursor` as `--before`.
Continue even if a permission-filtered page is empty but has a cursor. No command
automatically follows pages.
Activity is best-effort server-recorded `read`, `view` and `edit` evidence with
90-day retention, not a complete audit log. Relationship creation/removal does
not create an activity event. There is no command to fabricate events.

```bash cli-help="resources sessions"
dl resources sessions annotation training-run --namespace fortyfive --page-size 25 --json
dl resources sessions artifact loss-plot --namespace fortyfive --json
```

`sessions` uses the namespace plus Memo ID, artifact logical ID or annotation
name/slug, just like `sessions link`. It returns at most 50 saved sessions and
accepts `--cursor NEXT_CURSOR`. Use `sessions resources SESSION_ID --namespace
SESSION_NAMESPACE` for the reverse lookup. A saved terminal session (24 hex)
is separate from a self-reported attribution context (`session`, 64 hex).
Attribution context is not authentication, a conversation archive or permission
to open a terminal.

### TypeScript resource relationships

```ts
import {createClient} from '@dreamlake/dreamlake-cli/api'
const client = createClient({remote: 'https://api.dreamlake.ai', token})
const memo = {kind: 'note' as const, id: memoId}
const annotation = {kind: 'annotation' as const, id: annotationCatalogId}
const receipt = await client.resources.link(memo, annotation, 'Training evidence')
await client.resources.relationships(annotation) // optional nextCursor as second argument
await client.resources.history(annotation) // optional nextCursor as second argument
await client.resources.unlink(receipt.id)
await client.resources.sessions({namespace: 'team', type: 'annotation', id: 'training-run'})
await client.sessions('owner').link(savedSessionId, {namespace: 'team', type: 'annotation', id: 'training-run'})
```

The SDK uses the same paths and permissions with explicit credentials. Link and
history operations do not upload transcripts or run terminal commands. See the
[product activity contract](https://docs.dreamlake.ai/notes/activity).

## Select the host

Authenticate with your intended personal account and select the environment.
Machine identity cannot open personal terminal sessions; use `--identity user`
explicitly when a machine identity is configured. Target discovery uses the same
existing enrolled-host terminal access as the web page; it creates no machines,
enrollments, or permissions.

```bash cli-help="sessions"
dl sessions targets --namespace bob
dl sessions list --namespace bob
```

```bash cli-help="sessions targets"
dl sessions targets --namespace bob --json
```

Choose `--target` from the returned inventory. Its exact enrollment is discovered
automatically; no first-target default is used. Optionally pin `--enrollment` from
that same row; the gateway verifies the binding when opening. A target with no enrollment ID cannot
be saved as a session. Re-enrollment does not silently retarget saved sessions.

## Resume from the command line

This is the terminal equivalent of selecting a saved session in the web page:

```bash cli-help="sessions resume"
dl sessions resume 01a00000-0000-7000-8000-000000000001 \
  --namespace bob --target TARGET_ID \
  --cwd /home/ubuntu/workspace-3
```

It saves or finds the matching descriptor, obtains a short-lived gateway ticket,
and attaches an interactive terminal. On the **selected remote host**, the gateway
negotiates the available runtime. With tmux, it starts `codex resume` in the
requested directory under a deterministic tmux session, or attaches to that same
session if it exists. Repeated persistent opens share the same process; existing
agent processes outside that managed session are not adopted.

A gateway with the Codex native-writer guard refuses a **new** managed or direct
process when it positively observes a writable handle to that exact conversation's
local rollout file. CLI **0.84.1+** preserves the `native_session_active` error and
recovery guidance; older clients may show only HTTP 409. Continue in the existing
Codex chat. If a managed terminal is already running, `sessions reconnect` attaches
without creating another process. Do not retry automatically or terminate the
original chat to clear the error.

This guard is Codex-only and reads file/process metadata, not conversation content.
It does not block attachment to an existing managed tmux session. Missing,
unsupported or inconclusive observations retain the previous behavior; the absence
of an error does **not** prove there is no other writer. The guard does not adopt
native app sessions or provide a global exclusive-writer lock.

With CLI **0.81.0+** and a compatible gateway, a host without tmux uses a direct
foreground connection for the session owner. The CLI reports this before
connecting. The process starts only when the authorized terminal ticket is
consumed, and **disconnecting may end it**. Use `sessions open` explicitly to
resume again; `reconnect` never starts a replacement. Direct mode has no detached
start, managed stop, or team viewer attachment. Only one direct connection can
use a saved session at a time; close it before opening another. It installs no
packages.
Only tmux and direct mode are currently supported; screen is not an adapter yet.

With tmux, press **Ctrl-]** to detach while leaving the remote session running. Ctrl-C goes
to the remote program. Terminal resizing is forwarded. Exiting Codex ends its
remote process; closing the connection keeps a running tmux session available.
If access expires or the connection breaks, run `sessions open` with the same
saved ID. There is no automatic retry or process restart in the CLI client.

Interactive `resume` and `open` require stdin and stdout to be terminals. A pipe
or redirected invocation fails before writing a descriptor or requesting a
ticket. `resume --json` explicitly **saves only** and reports `executed: false`.

## Save and reopen

```bash cli-help="sessions create"
dl sessions create --namespace bob \
  --target TARGET_ID \
  --cwd /home/ubuntu/workspace-3 \
  --codex-session 01a00000-0000-7000-8000-000000000001 \
  --name 'Workspace 3' --json
```

`create` never starts a remote process. Save the returned `session.id`; identical
target/enrollment, working directory, and conversation inputs resolve to the
existing descriptor. A successful registration alone is not execution proof.

```bash cli-help="sessions list"
dl sessions list --namespace bob --json
# Your sessions by title prefix (0.199.0+).
dl sessions --prefix rel --namespace bob
dl sessions --prefix release --archived include --page-size 10 --json
```

```bash cli-help="sessions show"
dl sessions show SESSION_ID --namespace bob --json
```

```bash cli-help="sessions open"
dl sessions open SESSION_ID --namespace bob
```

`list` and `show` read saved metadata, not live process state. The terminal service
rechecks authorization and the enrollment binding when opening. `open` does not
accept `--json` because it is interactive.

`--prefix TEXT` (CLI 0.199.0+, with a server that provides it) lists your own
sessions whose title starts with TEXT, then those with a later title word that
does, ignoring case and spacing. It prints ID, title and last activity;
`--archived include` adds archived sessions and an ARCHIVED column, and
`--page-size` is 1–50 (default 20). `--json` prints the server response. It
reads titles only and returns one page, so it cannot be combined with
`--query`, `--search-in`, `--scope available`, `--owner`, `--team`,
`--machine`, `--sort`, `--cursor` or `--archived only`.

## Managed runtime lifecycle (0.75.0+)

The following commands require CLI **0.75.0 or later** and the matching
managed-session gateway. CLI 0.74.3 and earlier do not provide them.

```bash cli-help="sessions status"
dl sessions status SESSION_ID --namespace bob --json
```

`status` reads the saved descriptor first (`/terminal-sessions/:id/metadata`)
and prints what the session itself last reported: its **live state**
(`running`, `waiting-for-user`, … from its hooks or runner, see
[live state](https://cli.dreamlake.ai/sessions/control#live-state-and-subagent-events)), the current
tool and prompt head, the recorded permission level (and the level the runner
last ran under when they differ), its runner, and the Nymph `runState`. A
session registered without a host (`sessions register`, a runner start)
answers from that alone, instead of the 503 / 409 the gateway used to return
for it. For a gateway-saved descriptor (one with a target) `status` then also
performs the bounded observation on the exact enrolled host — tmux runtime,
pane identity, viewer count, dependencies — without starting Codex or reading
terminal contents; a gateway that cannot answer is reported inline as
`Runtime: unavailable (…)` (`runtimeError` in JSON) and the command still
succeeds. `list` and `show` remain saved metadata only. A status response is a
timestamped observation; `sessions watch` is the continuous view.

```bash cli-help="sessions start"
dl sessions start SESSION_ID --namespace bob --json
```

When tmux is available, `start` explicitly starts the agent in detached, managed
tmux, keeps an already
running process, or resumes the saved conversation after an owned pane exits.
Unlike `resume --json`, **`start --json` can execute** a persistent process; JSON
does not suppress that action. With CLI 0.81.0+ and direct-mode gateway support,
a missing tmux instead returns `kind: direct`, `status: ready`, and
`executed: false`. This is a dependency preflight, not a running process. Use
`open` to connect and launch it. Managed tmux attachment cannot create another
process; an authorized direct ticket starts its foreground process on connection.
If Codex exits immediately, `start` reports its observed state and exits nonzero;
`open` declines the attachment. Use `status` to inspect the retained pane state.

```bash cli-help="sessions reconnect"
dl sessions reconnect SESSION_ID --namespace bob
```

`reconnect` requires a terminal and attaches only to an existing live runtime.
It fails if that runtime has ended; it never starts or restarts Codex. Ctrl-]
detaches while keeping the process running. If a start or stop request loses
its response, inspect `status` before retrying.

```bash cli-help="sessions stop"
dl sessions stop SESSION_ID --namespace bob --yes --json
```

`stop` ends the managed remote program and disconnects all its viewers. It first
reads fresh status and submits the exact generation and pane identity; a changed
runtime is rejected instead of stopping its replacement. An absent runtime is
already stopped. Closing a browser tab or pressing Ctrl-] only detaches; neither
operation is `stop` for tmux. In direct mode, disconnection may end the process
and managed `stop` is unavailable. The saved descriptor and Codex conversation remain, and a
later explicit `start` or `open` can resume them.

Older, unmarked tmux sessions report `legacy`. A live legacy session can still
be attached without replacing it, but cannot be stopped or restarted through
managed lifecycle commands because ownership is unverified. Older gateways report
missing tmux as `dependency_missing`; direct-capable gateways negotiate direct
readiness on `start` instead. Missing agent executables still block opening.
These commands install no packages
and adopt no unrelated process. Unavailable hosts are reported separately from
absent runtimes.

## Discover sessions created directly in Codex (0.75.0+)

Saving a session and discovering one on a machine are separate operations.
`list` reads the registry; it cannot see a conversation that has not been saved.
Use explicit `sync` to discover and register recent conversations without opening
a terminal or sending any input to Codex:

```bash cli-help="sessions sync"
dl sessions sync --namespace bob --target TARGET_ID --json
dl sessions sync --namespace bob --all --json
```

Choose exactly one `--target` or `--all`. One invocation reads at most one page
of 25 candidates per selected enrolled machine, with at most two machines in
flight. It queries the selected Unix user's default `~/.codex` SQLite index for
unarchived root conversations updated within seven days. It excludes subagents,
reads no transcripts, and does not recursively scan files. Python 3 must already
exist on the machine; missing Python, missing indexes, unsupported schemas, and
unavailable hosts are reported separately. Custom `CODEX_HOME` directories are
not scanned.

Repeated syncs reuse saved descriptors and preserve existing human names. New
rows receive the discovered title through `nameIfNew`. Actual Git/activity
observations are updated only when collected within the bounded probe; newer
saved observations are preserved. The command reports partial saves if an
operation fails, and never deletes registry rows or installs dependencies.
`sync --json` still performs metadata discovery and registration.
Discovery also reports skipped candidates (for example, missing directories or
rollout files) and omitted Git observations. Activity is available from the index
even when Git probing is omitted, but that candidate's complete registry metadata
remains prior or unknown until a full observation can be saved. Partial results
must not be treated as a complete machine inventory.

For additional results, pass that target's returned `nextCursor` to
`sync --target TARGET_ID --cursor CURSOR`. Discovery cursors expire after ten
minutes and retain the original seven-day snapshot; begin a new explicit sync
to see conversations created since then. Metadata observations may be reused
for fifteen seconds, with authorization checked on every request. Registry
refresh, search, and listing never trigger discovery.

The matching registry supports bounded pagination and saved-metadata filtering:

```bash
dl sessions list --namespace bob --sort recent --page-size 50 --json
dl sessions list --namespace bob --sort recent --page-size 50 --cursor CURSOR --json
dl sessions list --namespace bob --query workspace --machine MACHINE_ID --json
```

Registry and discovery cursors are different. Continue registry pages with the
same filters and sort; recent ordering uses observed activity, not registration
time. These options and `sync` require CLI **0.75.0 or later** and the matching
registry/discovery gateway, and are unavailable in CLI 0.74.3 and earlier.

## Custom deployments

For the production API, terminal requests use `https://term.dreamlake.ai` with
the allowed origin `https://dreamlake.ai`. A custom API environment requires both
`--gateway` and `--origin` for `targets`, `open`, interactive `resume`, and
managed `status`, `start`, `reconnect`, `stop`, or `sync`, and
for `create` or `resume --json` when discovering an omitted enrollment. They
must identify a trusted gateway and its configured allowed web origin. Custom
environment tokens are never sent to the production gateway implicitly.

```bash
dl sessions targets --namespace alice \
  --gateway https://terminal.example.com --origin https://app.example.com
dl sessions open SESSION_ID --namespace alice \
  --gateway https://terminal.example.com --origin https://app.example.com
```

Endpoints must be HTTPS origins; HTTP is accepted only on loopback for local
development. Redirects are refused. Tickets travel in the initial WebSocket
message, never the URL or command output. No local scientific workload, direct
SSH alternative, shell command evaluation, or ambient credential substitution
is used by these commands.

## Optional conversation upload (0.79.0+)

CLI 0.79.0 adds conversation archives to the session affiliations introduced in
0.78.0. The matching conversation API is required.

Select an exact export to upload its readable conversation text:

```bash cli-help="sessions upload-conversation"
dl sessions upload-conversation SESSION_ID --namespace bob \
  --file /absolute/path/to/conversation.jsonl --json
```

The file can be a native Codex rollout, Claude Code JSONL export, or version 1
DreamLake conversation JSON. Its native session identity must match the saved
session. User/assistant text and tool calls/results are included; binary images,
attachments and private reasoning blocks are not imported. No home-directory
scan or credential/configuration upload occurs. Review the selected file: its
text becomes readable to people who can already read that saved session.

**From CLI 0.225.0, linking a resource sends metadata only.** An inherited
`DREAMLAKE_CONVERSATION_FILE` is ignored. Scripts that previously sent a
snapshot after a Memo or Artifact write must use the explicit command above
with the approved session and file. A file export grants no authority to
collect other conversations. `DREAMLAKE_SESSION_AFFILIATION=0` still
disables automatic affiliation.

If a link fails after a successful write, retry only `dl sessions link`.
For an interrupted, separately authorized export check the current revision
before retrying `dl sessions upload-conversation`. Preserve the successful
content write. Archive replacement requires owner access and concurrent
replacements fail with a revision conflict.

Exports are limited to a 256 MiB file, 32 MiB for one record (or a whole DreamLake
JSON file), and 8 MiB of extracted conversation with at most 20,000 messages.
Oversized or mismatched files, and files that change while being read, are rejected
without truncation.

A Codex subagent's rollout can start with a copy of its parent's history. Only the
subagent's own messages and token usage are uploaded, starting at the row the rollout
marks as its own. If that row cannot be determined, or the file contains any session
other than the declared parent, the upload is refused.

With `--json`, a refused file prints `error` (text), `code` and `hint`:

| Code | Meaning |
| --- | --- |
| `session_export_identity_mismatch` | The file belongs to another session, or contains one |
| `session_export_identity_missing` | The native session ID is missing where it is expected |
| `session_export_history_boundary_missing` | The start of the subagent's own history is unclear |
| `session_export_not_a_file`, `session_export_unreadable` | The path is not a regular file, or cannot be opened |
| `session_export_too_large`, `session_export_record_too_large` | The file or one record is over its limit |
| `session_export_invalid` | Not valid JSONL or DreamLake conversation JSON |
| `session_export_changed` | The file changed while it was read; try again when the session is idle |
| `session_conversation_empty`, `session_conversation_too_many_messages`, `session_conversation_too_large` | The extracted conversation is empty or over a limit |

A new upload replaces the snapshot; there is no background transcript watcher.
Memo and artifact operations continue normally if metadata is missing or wrong.

The Memo activity panel shows contributing sessions before related resources.
Select a Codex or Claude row to open its saved terminal in the panel to the right.
No conversation upload is required; reading uploaded history is a separate action.
The gateway uses the supported persistent or direct terminal runtime and rechecks
execution authority. If the saved descriptor has no verified host binding, the
terminal panel explains the missing connection; **Check connection again** reloads that
descriptor without selecting a host or uploading content.

An archive remains readable without a live host, but cannot recreate missing
native Codex/Claude state or move a conversation between hosts. Resource links
and transcript text never select a new execution target or grant terminal
permission. Standalone Sessions conversation reading remains available.

## Optional resource activity context (0.79.0+)

Resource activity attribution is separate from managed Terminal sessions. On a
server supporting the resource activity API, CLI reads/edits of Memos, Repo
records and InfraStack state can carry a conversation identity:

```bash
export DREAMLAKE_SESSION_PROVIDER=codex
export DREAMLAKE_SESSION_ID=YOUR_CONVERSATION_ID
export DREAMLAKE_SESSION_NAME="Launch API work"
```

When no explicit ID is supplied, `CODEX_THREAD_ID` supplies Codex context if
present. Missing or malformed optional context is ignored; it cannot block a
memo read or save. Legacy `DREAMLAKE_AGENT_ID` still supplies Memos presence and
agent attribution. Session context does not change permissions or create a
managed terminal session, and it is sent only to supported resource routes.
This capability requires the companion resource activity backend release.

## Command aliases and search (0.114.0+)

`dl sessions`, `dl session`, and `dl sess` are interchangeable. Commands that
accept `--session` also accept `--sess`, including registration, creation,
heartbeat/events, watching, and command filtering or broadcast. The identifier
retains its existing meaning: native UUID for register/create, saved session ID
for watch/control. Aliases do not change permissions or launch behavior.

```bash cli-help="sessions search"
dl sess search "tmux"
dl session search "release" --machine MACHINE_ID --sort recent
dl sess search "release" --search-in title
dl sessions search "RTC" --owner bob --page-size 25 --json
dl sessions search "how did we fix the gripper calibration" --semantic
```

`search "query"` is the explicit form of `list --query "query"`. It accepts the
same namespace, scope, owner/team, machine, sort, archive, and pagination filters.
Continue with the returned `--cursor` and the same query and filters. Searching
never starts, resumes, or attaches to a session and does not scan remote files.
When the match is in uploaded conversation text, up to three excerpts print under
the row with each search term in bold (plain when piped or with `NO_COLOR`; set
`FORCE_COLOR` to keep bold in a pipe). `--json` includes the same `match` object.
The existing `dl sessions --query "query"` form remains supported.

Use `--search-in title` to search session titles only, or `--search-in all` for
metadata and uploaded conversation text (the default). The TypeScript SDK accepts
`sessions(namespace).list({ q: "release", searchIn: "title" })`; `available()`
accepts the same search fields alongside owner/team filters. Keep `searchIn`
unchanged when continuing with a cursor. Title-only search requires the companion
API release.

List/search and metadata reads preserve the session's provider/native ID and
host/enrollment/machine/user binding. `runStateObservedAt` and
`metadataObservedAt` date the observations; `lastActivityAt` dates activity.
When current state becomes unknown, `lastRunState` preserves the last observation
and `attention` retains `needs_input` or `error` until a newer observation clears
it. CLI text output shows that attention alongside the last observed state;
JSON and the TypeScript SDK retain the fields. These fields do not report the
health of the local collector. Watch backlog and retry diagnostics remain Nymph
log events.

## Search by meaning (0.203.0+)

To find what you asked, use `dl sessions search "swap the solver" --semantic --user-only --archived include`.
This requires a server with user-turn search enabled. It ranks individual messages
recorded with the user role, so later assistant summaries cannot displace them.
A user turn can still contain pasted material. Access and archive filters still apply.
Omit `--user-only` to include assistant replies and surrounding context.

`dl sessions search "QUESTION" --semantic` finds sessions by what was discussed,
also when the words differ, and prints each session's best passage with a link
that opens the session in the web app scrolled to that passage and highlighted.

```bash
dl sessions search "how did we fix the gripper calibration" --semantic
dl sessions search "why did the staging deploy fail" --semantic --scope available --page-size 5
dl sessions search "grasp failures" --semantic --owner acme-robotics --json
```

- The question is 1–200 characters; `--page-size` returns 1–25 sessions (default 10).
- It searches the sessions keyword search reads (uploaded conversation text you
  may read) with the same `--namespace`, `--scope`, `--owner`/`--team`,
  `--machine` and `--archived` filters. `--search-in`, `--sort` and `--cursor`
  do not apply.
- A row shows the title, relevance (`high` or `medium`), the namespace when it
  differs and the session ID. Up to three passages are found per session: text
  output prints the best one, `--json` lists each with its `url` (agents: pass
  these links on). `--json` also names the `query` and adds a `hint` when
  results may be incomplete.
- A link opens at its passage while that text is unchanged; otherwise the
  session opens at the top.
- A note says when sessions are not indexed yet (new ones are within minutes) or
  could not be searched this time; search without `--semantic` still finds
  them by exact words.
- `semantic search is unavailable` means the search service is starting or busy;
  a server without the feature answers 404.

The TypeScript SDK exposes the same search as
`sessions(namespace).semanticSearch({ q, limit, scope, owner, team, archived, machineId })`.

## Codex root binding (0.115.0+)

With CLI/TypeScript **0.115.0+** and the companion API root-binding release,
Codex descriptors may include
`codexHome`, the canonical absolute state directory on the enrolled host. The
TypeScript SDK exposes it on `Session` and accepts it in `terminal(namespace).create()`.
The saved session and its launch descriptor must name the same root; reopening
that session preserves it. The host checks that the root belongs to the enrolled
Unix user. A missing root keeps legacy behavior. It does not select another host
or user, and the CLI does not substitute its local `CODEX_HOME`. Root selection
does not add a CLI flag or change terminal interaction.

## Search scope and access

Session list/search defaults to your personal namespace. Scope never widens
merely because a query has no matches. Explicit examples:

```bash
dl sessions list --query RTC
dl sessions list --owner bob --query RTC
dl sessions list --team fortyfive --query RTC
dl sessions list --scope available --query RTC
```

`--scope mine` cannot combine with `--owner` or `--team`. Owner is an exact personal
namespace; team is the organization slug/id used by session sharing. A team
filter selects sessions explicitly shared with that organization, not every
member's private conversations. Available scope includes your sessions and
sessions you are currently allowed to read. Metadata and uploaded redacted
human conversation text are searchable; unsynced machine transcripts are not.
The TypeScript `sessions(namespace).available({ owner, team, q })` uses the same
filters. A named person/team grants no access; revoked membership applies on
the next request. Built-in agent chats remain owner-only. Public Codex/Claude
sessions can be read anonymously; current registration defaults new records to
public unless explicitly private. Search does not change that visibility or
grant permission to message or execute a session.

Broad available transcript searches return `terminal_search_scope_too_large` above 64
owner/namespace groups or 256 owner/team policy-check units (at most 768 policy database calls). Narrow the request
with `--owner` or `--team`; the server never silently drops owners. Anonymous
searches without an explicit owner match metadata only. Team slugs accept `@` prefixes.
Historical built-in agent conversations are indexed on their next turn.

The deterministic scope limit returns HTTP 422; narrow the query instead of
retrying it. Listings with no keyword keep their existing pagination and do not
enumerate all owner groups.

## Unreleased memo native-result adapter

The source adapter for memo-linked Codex tmux commands retains a transcript cursor
before delivery and waits for the matching prompt and native terminal turn event.
Browser disconnect does not resend the prompt. Retained cursors can reconcile
late results without replay; missing or ambiguous terminal evidence remains
unresolved. This adapter requires the companion memo-command backend and an
explicitly owned runner/pane. It does not adopt an unbound managed terminal or
infer its permission level. Claude tmux memo result collection is unsupported.
This is unreleased integration work, not a live acceptance claim.

## Saved URLs

Use [Links](https://cli.dreamlake.ai/links) to save web and DreamLake URLs as ordinary files in Projects, Sources, and Bindrs. The guide
covers list, add, read, update and remove commands, immutable resource IDs,
creation recovery, version conflicts, and the TypeScript API.

## Cloud Thread layouts and shared snapshots

List the current account's cloud backups across namespaces. Each page contains up to 50 IDs and layout revisions. Pass the returned `after` UUID to `--after` until it is null. Use `threads order` for the names registered in one namespace.

```bash cli-help="threads list"
dl threads list
dl threads list --after "$cursor"
```

```bash cli-help="threads read"
dl threads read "$uuid" > thread.json
```

Edit the workspace in the saved JSON. Keep its name and relative href with the matching `thread` query parameter. Save the complete workspace using the layout revision from the read. Revision 0 creates a new backup. A conflict requires a fresh read and review of concurrent changes.

```bash cli-help="threads save"
dl threads save "$uuid" --revision "$revision" --file thread.json
```

Deleting a backup leaves any local browser copy and immutable shares separate.

```bash cli-help="threads delete"
dl threads delete "$uuid" --revision "$revision"
```

Publishing creates an immutable link. Anyone with the link can see the public layout and supported resource references. Resource access checks still apply. Supply a JSON object with a public panel tree in `layout` and the separate private workspace in `workspace`. For example, a single Sessions panel uses `["panel","sessions"]`. The result includes the share UUID and URL.

```bash cli-help="threads share"
dl threads share --file snapshot.json
```

```bash cli-help="threads shared"
dl threads shared "$shareId" --view public
dl threads shared "$shareId" --view context
dl threads shared "$shareId" --view artifacts
dl threads shared "$shareId" --view owner
```

The owner view requires the publishing account. The TypeScript client exposes `client.threadLayouts` with `list`, `read`, `save`, `delete`, `share`, `shared`, `context`, `artifacts` and `owner`.

## Saved Thread order

Threads keep a personal order in each namespace. Use these commands with IDs
from the order response. The browser registers saved Thread IDs and names.
The order revision belongs to the namespace list. Cloud layouts have independent revisions.

```bash cli-help="threads order"
dl threads order --namespace fortyfive --json
```

```bash cli-help="threads reorder"
dl threads reorder --namespace fortyfive --expected-revision "$revision" "$second" "$first"
```

Provide every returned ID once. After a revision conflict, read the order again
before retrying. These commands require a client and server that support Thread
order.

TypeScript exports the same operations from `@dreamlake/dreamlake-cli/api`:

```ts
const threads = client.threads("fortyfive");
const order = await threads.order();
await threads.reorder(order.revision, order.threads.map((thread) => thread.id).reverse());
```

## Delete from my list

Read the personal list revision, then use it to delete or restore the row. The
operation hides the row in both active and archived lists for the caller and
preserves the saved descriptor, transcript and runtime.

```bash
dl sessions presentation "$SESSION_ID" --namespace fortyfive --json
dl sessions delete-from-list "$SESSION_ID" --namespace fortyfive --expected-revision "$REVISION"
```

To restore, reread the preference and use the current revision with `--undo`.
The CLI also accepts the exact native identity as a JSON argument for uploaded sessions.

```ts
const sessions = client.sessions('fortyfive')
const identity = { kind: 'registered', sessionId } as const
const [entry] = await sessions.presentation([identity])
await sessions.deleteFromList(identity, entry.revision)
```

Pass `false` as the third argument with the current revision to restore.

<!-- generated from https://cli.dreamlake.ai/sessions/control.md at 0.229.0 ca54989a; do not edit -->

# Session control plane

The session control plane connects durable commands with a runner on your machine. A **command**
is a durable intent stored by dreamlake-server ("send this text to that
session", "start Claude in a worktree of this repo"). A **runner**,
`dl sessions serve`, is a process on your own machine that claims
commands under a lease, executes them with the Codex or Claude CLI and posts
one receipt. The server never executes anything and never reaches into the
machine; the runner only talks outwards with your token.

The same commands are exposed three ways with identical permissions, inputs
and error codes: the `dl sessions control` CLI, the TypeScript API
(`@dreamlake/dreamlake-cli/api`, see [TypeScript API](https://cli.dreamlake.ai/dev/typescript-api))
and the built-in agent's tools (`dreamlake_session_*`), which call the same
HTTP routes as the signed-in user.

## Canonical AGY runner (CLI 0.202.8)

CLI 0.202.8 adds the `--agy` opt-in for AGY on a thread in the same canonical
web chat. It is off by default and exclusive with the other runner modes.
The matching backend, Studio and GUI admission gates must be enabled separately;
installing this CLI does not enable them. It does not add AGY to generic
`sessions control start`. To save an AGY session you started yourself, use
[`sessions register`](cli-sessions.md#registration-and-visibility-0820).

```bash
# CLI 0.202.8+: a separate AGY runner, explicit namespace and trusted local repository:
dl sessions serve --agy --namespace my-team --state-dir /home/me/.dreamlake/runners/agy --allow-repo /home/me/project --max-agent-permission full-access
```

The state directory must be absolute and private; the repository must exist.
AGY accepts only canonical headless, repository, full-access commands. Existing
permission ceilings still apply: `--agy` never raises them, and the example's
explicit `--max-agent-permission full-access` authorizes that ceiling for built-in
agent requests. Lower permission modes are refused. Writer ownership is
cooperative; this does not provide OS isolation against another process running
as the same Unix user.

The runner needs Linux x64 and AGY 1.6.3 or newer. When it starts, it asks AGY
for its version and checks that AGY can resume sessions. It sends no prompt and
needs no sign-in for this. An older AGY, or one that fails the check, is refused.

AGY updates itself when you use it outside the runner. The runner notices this,
repeats the check and uses the new version from the next message. While the
installed AGY cannot be used, the runner takes no messages. It turns AGY's own
update off for its turns.

CLI 0.215.4 and earlier accept only the reviewed 1.6.3 executable.

The default location is the current Unix user's `~/.local/bin/agy`;
`--agy-binary /absolute/path` changes its location, never the check.
The runner uses that user's ordinary signed-in profile, fixed ACP arguments,
disabled default customizations and an allowlisted environment. It does not
install AGY, sign in, copy tokens or change account settings. Passing the check
does not prove that a turn or the sign-in will succeed.

AGY keeps a sign-in made over SSH in a file, and any other sign-in in the desktop
keyring. It chooses by `SSH_CONNECTION`, `SSH_CLIENT` and `SSH_TTY`, which the
runner passes on when they are set. Start the runner from the same kind of
session you signed in from. If you signed in over SSH and start the runner from a
service or another background process, set `SSH_TTY` for it. Otherwise AGY reports
that authentication is required and the turn is refused.

Each turn retains its opaque native identity, canonical binding and journal.
Unknown registration, delivery or finish outcomes quarantine that state; they
are not automatically resent or treated as no effect. Preserve the state
folder for recovery. Output currently has a bounded, uncoalesced event stream:
at most 4095 worker events plus the final end, 256 KiB of text and 64 tools.
Exceeding a bound may quarantine the turn; splitting the same text into many
small events can reach the event limit first. An unjoined drain exits with an
error and retains uncertainty rather than admitting another command.

If AGY ends before it opens a session, for example because it is not signed in,
that turn fails and the runner takes the next message. A chat whose first message
failed this way takes no more messages, so start a new chat. CLI 0.215.4 and
earlier stop the runner instead and cannot use that state folder again.

The runner also refuses some messages before it starts AGY: when it is already
stopping, when the message was cancelled, when the folder cannot be opened, when
too little time is left, or when `--allow-repo` or `--max-agent-permission` does
not permit a message of the built-in agent. Only that message fails, or is
cancelled. An existing chat goes on; a chat whose first message was refused needs
a new chat. CLI 0.216.1 and earlier stop the runner in these cases and cannot use
that state folder again.

## Internal DSH managed caller (unreleased, disabled)

The published CLI 0.207.0 contains an internal DSH consumer and v2 child-aware
reader for the managed command controller. It is not a public runner option or
an activated provider; both public launch pins remain unset. Generated installed
fixtures cover the managed consumer with the default profile, but do not qualify
a real provider or server admission. Public package installation is verified
separately; public DSH admission remains disabled and no real-account qualification
is claimed. Existing released commands and runtime pins are unchanged.

A new managed command binds its exact canonical command, native session, request,
attempt and original launch, then confirms registration before opening input once.
Model, tool, job and activation permits each recheck current ownership, cancellation,
lease and the server's fixed deadline. A lost open, permit or stop reply never
causes an automatic resend or an ordinary prompt/cancel fallback.

An early root turn end is insufficient. The caller requires the runtime's current
child-aware durable cut and matching full root history. It projects attributed
root text and tool events in order, waits for their acknowledgments, and only then
reports the terminal result. Direct child identities are accounting evidence;
their private transcripts are not fabricated as extra chat threads. A cut covers
tracked work, not arbitrary detached descendants or operating-system containment.

Private managed session metadata and `dsh-command-v4` records distinguish this
path from ordinary v3 attempts. Preserve the state directory. Old readers refuse
the new format; new readers do not convert or replay an unresolved ordinary
attempt. Recovery checks status and retained evidence only. A cold unknown status,
changed history, unjoined observer, or incomplete child evidence remains unknown.
The existing ordered outbox can reconcile acknowledgments without executing input
again. Controller cleanup and provider completion are reported separately.

## Runner

```bash cli-help="sessions serve"
dl sessions serve
# Handle one command and exit (useful in scripts and tests):
dl sessions serve --once --json
# Let a person raise sessions on this runner up to full access (control restart --raise):
dl sessions serve --max-human-permission full-access
# Run a separate runner with its own identity, and host its Codex tmux sessions outside the shared app-server:
dl sessions serve --state-dir /home/me/.dreamlake/runners/codex --codex-standalone
# CLI 0.202.2+: bind to an already enrolled host with an existing local signer:
dl sessions serve --state-dir /home/me/.dreamlake/runners/host-bound --sandbox-host my-team/my-user/my-host
# CLI 0.202.5+, off by default: also carry out target commands through retained workers:
dl sessions serve --state-dir /home/me/.dreamlake/runners/host-bound --sandbox-host my-team/my-user/my-host --target-worker-relay
# CLI 0.202.8+: exclusive canonical AGY runner; full-access ceiling is explicit:
dl sessions serve --agy --namespace my-team --state-dir /home/me/.dreamlake/runners/agy --allow-repo /home/me/project --max-agent-permission full-access
# Source-only local Claude mode; requires a separately reviewed executable tuple.
dl sessions serve --local-claude --namespace owner --state-dir /private/new-worker --allow-repo /workspace/repo
# Source checkout only, off by default: web Chat with approvals through this user's signed-in Codex and Claude Code CLIs, on your own enrolled host. Restart after a sign-in:
DL_NATIVE_CHAT_INTERACTIVE=1 dl sessions serve --state-dir /home/me/.dreamlake/runners/host-bound --sandbox-host my-team/my-user/my-host --allow-repo /home/me/project
```

The runner registers itself under your personal namespace with a stable key
kept in `~/.dreamlake/session-runner.json` (not a credential). With `tmux` on
the machine it starts sessions as detached tmux sessions (named like the
DreamLake terminal gateway's, and marked with this runner's ownership); attach
to one locally with `tmux attach -t <name>`. Attaching through the browser
terminal or `dl sessions open` still requires an enrolled host and a
gateway-saved descriptor; a runner-started session is registered as metadata
only. Without tmux it runs **headless**: `start` and `send` execute one
provider turn (`claude -p`, `codex exec`) and the receipt carries the reply.

Claude Code keeps its login in `<config dir>/.claude.json`, and the default
profile is `~/.claude.json`, not `~/.claude/.claude.json`. A session whose
recorded `claudeConfigDir` is the runner's default directory (what Nymph
records for an ordinary session) therefore runs **without** `CLAUDE_CONFIG_DIR`
exported; exporting it made Claude create an empty profile and answer "Not
logged in". The variable is exported only for a different directory that is
the user's own — owned by the runner's Unix user, or inside its home, judged
on the path with symlinks resolved; a session descriptor can name any readable
path, and another user's profile is not this user's login — and whose
`.claude.json` holds a login: a non-empty
`oauthAccount` or a non-empty `primaryApiKey`. Anything else runs without the
variable. Every receipt of a Claude turn says what was done:
`claudeConfig: { dir, exported, reason }` with `reason` one of `inherited` (no
directory recorded), `default_config_dir`, `profile_missing`,
`profile_not_owned`, `profile_logged_out` or `exported`.

Prompts and messages reach a provider on stdin, or behind a `--` boundary
for an interactive launch, never as an argument that could parse as an
option. The permission level recorded at `start` is re-applied to every later
provider process (`resume`, headless `send`); a session without a recorded
level needs `--permission` on those commands. A headless `send` is refused
(`native_session_active`) while another process wrote the conversation in
the last minute. The runner's own previous turn is not another process: it
remembers the exact transcript state each of its turns left behind, per
native session id, and only a change made since then counts as a writer. The
check runs again once the turn holds a provider slot, and a turn whose
provider never ran (cancelled while queued, refused, or the CLI did not
start) remembers nothing, so a write made meanwhile stays another process's.

```bash cli-help="sessions runners"
dl sessions runners
```

Lifecycle commands are routed to an explicit `--runner`, to the runner that
started the session, or to the single online runner; with none or several
online the command is refused (`session_runner_offline`,
`session_runner_ambiguous`) rather than queued blindly. A runner is online
while it keeps claiming and renewing. On Ctrl-C, SIGTERM, `--once` or a fatal
error the ordinary runner abandons its long poll, posts the receipts of commands in flight and
then deregisters itself (`DELETE /namespaces/:ns/session-runners/:id`,
`sessions(ns).runners.deregister`) so it is listed offline at once. A server
without that route answers 404; the runner logs it and the server lists it
offline once its 90 s heartbeat window passes.

### Native toolbox and retained target workers (CLI 0.202.3)

CLI 0.202.3 includes internal support for a run-bound native toolbox and
retained target workers.
They do not create another chat: native execution remains bound to the same
canonical conversation and thread. A provider's native child tree is separate
from that thread hierarchy.

`--native-toolbox` is an explicit opt-in and requires a private `--state-dir`.
It is also gated by a release-qualified provider/version table covering every
provider that the runner advertises. **That table is currently empty**, so the
flag refuses with `native_toolbox_unavailable`; it does not enable a capability,
run a paid startup probe or accept a user override as qualification. An already
retained unresolved toolbox call can receive an exact owner-authorized,
GET-only status observation under the state-directory lock before that refusal.
A fresh unqualified start does not register, set up a sandbox or launch a provider.

When supported, the parent runner keeps the DreamLake bearer and the provider
receives a private, run-bound tool channel. This is a cooperative same-Unix-user
boundary, not operating-system isolation. Unknown tool outcomes remain in the
journal and are inspected by call identity; the runner never repeats a tool
POST to resolve uncertainty. Provider completion and tool uncertainty are
separate. Local work that has not ended retains the state lock; settled but
unknown remote effects still prevent clean retirement or new work through
retained state.

The CLI also contains an internal retained-worker installer and a separate
no-model probe. Installation reports `workerProtocol: null`: it proves retained
bytes, version, checksum and Unix owner, not provider authentication or protocol
readiness. A successful separate protocol-1 probe reports `auth: not_checked`.
These internal selectors are not a public remote-setup command.

Target environment and command records can be decoded by this SDK. **By
default** the runner does not advertise target relay support. A valid target
command is then refused as `target_execution_unavailable` before local
workspace, journal or provider execution; the runner stops admission without
inventing a terminal receipt or clean host-bound retirement. A malformed
returned target command is a request-sent uncertainty, not proof that the claim
had no effect.

#### Opt in to the target relay

`--target-worker-relay` requires CLI 0.202.5 or later. It is off by default and
needs both `--sandbox-host` and a private, absolute `--state-dir`:

```bash
dl sessions serve --state-dir /home/me/.dreamlake/runners/host-bound --sandbox-host my-team/my-user/my-host --target-worker-relay
```

The runner then advertises `targetWorkerRelayVersion: 1` and headless native
chat, whether or not this machine has a provider CLI. `nativeChatProviders`
still names only the providers found here and is absent when there are none; it
says nothing about the target. The runner relays one target command at a time,
in the same conversation and thread. It never runs one locally. An issued
command start is not retried after an unknown result. This relies on retaining
the command records; missing or deleted records cannot prove prior dispatch.
When an outcome is unknown it stops, keeps its records and
does not retire its binding. A later start with the same flag only reads that
command's state with GET requests. Without the flag, a state directory that holds target records
is refused unchanged. If work does not end within the shutdown limit, the
runner exits with an error and leaves the directory locked for inspection.

A server that does not know the capability can refuse the registration. The
runner does not try again without it. `--native-toolbox` still refuses to start,
with or without this flag.

The host selected by `--sandbox-host` identifies this relay runner. A target
command uses the host and worker path saved in its environment; the two hosts
need not be the same. The caller and worker versions are separate: this relay
requires CLI 0.202.5; the published native Linux worker 0.202.3 was independently
verified, including cancellation. The npm 0.202.3 launcher failed its cancellation
check; that result does not invalidate the native worker's separate evidence.

Worker 0.202.9 adds [user-local provider discovery](https://cli.dreamlake.ai/sandboxes#retained-workers-and-target-execution-cli-02023): absolute `PATH` first, then absolute `HOME/.local/bin`. The relay does not change the target’s PATH, install a provider or infer authentication from this lookup. An older retained worker is not silently upgraded.

The flag alone does not set up a target. Manual execution needs an exact
published worker version and a matching saved environment. Automatic shared
setup and end-to-end execution with a real provider remain unverified. An
installation receipt with `workerProtocol: null` and a probe with
`auth: not_checked` do not prove that a provider is signed in.

### Separate runner state

By default a runner keeps its identity in `~/.dreamlake/session-runner.json`
and its journal in `~/.dreamlake/session-command-journal`. `--state-dir
<directory>` selects another place for both, and so another runner: it
registers under its own ID and never reads the journal, or claims the
commands, of a different one. With several runners online, pass `--runner`.

- The path must be absolute, and its parent must exist. A missing or empty
  directory gets a new identity; a used one keeps its identity and recovers
  its own retained commands.
- The directory and what is in it must belong to your Unix user and be closed
  to others (mode `0700`). Links and `~/.dreamlake` itself are refused.
- Incomplete or malformed state is refused (`runner_state_refused`) before the
  runner registers, and left as it is. That covers a journal without
  `session-runner.json`, even an empty one, a journal entry with invalid
  fields, and any file the runner does not know. No new identity is created,
  because retained commands and tmux sessions may belong to the old one.
  Inspect the directory and restore what is missing, or choose an empty one.
- A leftover `<command-id>.json.<uuid>.tmp` in the journal is a write that was
  cut short. The runner ignores its content and leaves it in place; the last
  complete entry, if there is one, still counts.
- One runner at a time owns the directory, through `session-runner.lock` in
  it. A second one is refused (`runner_state_in_use`). The default layout has no
  such lock.

An ordinary runner that exits normally removes its lock. For a host-bound
runner, follow the stricter setup recovery rules below. After an ordinary runner crash or `kill -9` the
lock stays, and the next start is refused, because a process ID alone does not
prove that the old runner is gone. Check that the process named in the message
has ended, delete `session-runner.lock`, and start again; keep the other files.
Inspect the journal of such a runner with `dl sessions runner-journal
--directory <directory>/session-command-journal`.

Only the runner's own state is separate. Provider logins and transcripts, the
tmux server and `~/.dreamlake/worktrees` are still those of your Unix user. A
tmux session started by one runner is foreign to every other.

### Bind this runner to its enrolled host

Available in CLI 0.202.2 and later, on a server with the guarded setup protocol:

```bash
dl sessions serve --state-dir /home/me/.dreamlake/runners/host-bound --sandbox-host my-team/my-user/my-host
```

Run this on the selected host as its enrolled Unix user. The host must be owned
by your signed-in DreamLake account and have exactly one matching enrollment.
Linux and macOS use the existing private Nymph enrollment in that user's home;
setup neither enrolls a machine nor copies credentials. The runner belongs to
your personal namespace. The host's namespace can be different; an explicit
`--namespace` must still match your personal namespace.

Setup acquires the private state-directory lock first, freezes the configured
server and login, and checks the server's complete guarded-registration
protocol before inspecting the local signer. Only a successfully admitted
signer advertises `sandboxBindingVersion: 1`. A server without that protocol
is refused; there is no downgrade to ordinary registration. Provider readiness
is checked without a model prompt: with help commands and, for
[interactive native chat](#interactive-native-chat-preview), each CLI's own
sign-in check.

Registration, binding creation and proof each have a durable intent and are
sent once within one 60-second setup window. Work and retained-command recovery
start only after the verified receipt is saved and current authority is read
back. An aborted request, lost response or invalid response may have changed
remote state: its intent is retained and is never automatically resent.
Synchronous filesystem and key operations cannot be interrupted; the time
budget is checked around them.

On a signal, fatal error, or claim refusal, one 60-second drain starts
immediately. A normal `--once` command keeps its existing execution deadline;
its drain starts after execution settles, before event and receipt delivery.
The issued long poll is allowed to answer; a command received after shutdown
is not executed. The runner waits for started renewals,
heartbeats and receipts. At the deadline it aborts its owned executions, leaves
the lock and unclosed record, and exits unsuccessfully. No clean closure is
claimed from a rejected or merely settled request with an unknown outcome.
Claim contention, an expired lease or proof, a later long-poll refusal, and
reconciliation refusals can follow remote writes. These require inspection
instead of an automatic clean restart. This initial path also conservatively
refuses clean retirement after a stale heartbeat (`accepted: false`), even though that is a valid
server response; it does not treat it as confirmation for retirement.

After a known drain, the runner sends one retirement request guarded by its
registration epoch and binding, with a separate five-second timeout. It saves
the confirmed offline receipt before releasing the lock. Restart with the same
flags and directory checks that exact offline state, account, server, host,
enrollment and key fingerprint, then creates a new generation with the same
runner identity. It retains the previous closed record unchanged. Up to 1,024
generations are supported; archives are never restored, elected or pruned.

Only a confirmed closed record can restart. Retained intent, unknown outcome,
changed key, stale runner state or interrupted archive writes stop setup.
Removing the lock, changing flags, using `runner-journal --acknowledge`, or
creating another identity is not a supported repair. Keep the directory for
inspection; do not delete its records to bypass a refusal. A directory with
setup history is also refused without `--sandbox-host`.

### First idle target-runner recovery (CLI 0.202.10+)

The `recover-runner` command is a first-recovery-only, target-relay operation.
It requires the matching recovery protocol on the DreamLake server, and has not
yet been qualified against a retained live runner. It preserves the old
private state directory and lock, uses the same runner key and existing sandbox,
and takes a separate private directory for its own lock and durable record.

```bash cli-help="sessions recover-runner"
dl sessions recover-runner --namespace my-user --from-state-dir /home/me/.dreamlake/runners/old --state-dir /home/me/.dreamlake/runners/recovered --sandbox my-team/0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123
# Read only: report a retained operation without removing its lock or resuming it
dl sessions recover-runner --namespace my-user --from-state-dir /home/me/.dreamlake/runners/old --state-dir /home/me/.dreamlake/runners/recovered --sandbox my-team/0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123 --reconcile-only
```

Both state paths must be absolute, private and separate. The predecessor must be
an unclosed verified target-relay setup with a readable closed-generation history
and an empty local command journal. A known live predecessor process refuses
recovery. Empty local state does not establish server idleness: one atomic server
operation checks retained work and advances the exact registration epoch. This
fences old target requests, not arbitrary activity by an old process or its
children. It does not prove that the old process ended or provide OS isolation.

The command durably records its operation before its sole recovery POST. Once an
intent exists, a lost or invalid response is reconciled only with the exact
operation GET; a 404 never permits another POST. Normal host binding and proof
use the new epoch and the same enrolled host. A lost binding-create response
without a retained binding ID remains unknown; a known proof can be observed by
GET. No sandbox, setup, environment, chat binding or provider turn is replayed.
After exact binding readback, the foreground relay negotiates that epoch on
claim, renewal, result and target start/register. Ordinary registration cannot
remove this fence or substitute a new runner identity.

Any failed or uncertain dispatch retains the new lock. `--reconcile-only` reads
the existing record and server operation without acquiring or deleting a lock,
changing a record, binding, claiming or resuming. Its observed server result is
separate from `localStage`, `lockRetained` and `resumable: false`. A crashed or
uncertain generation cannot automatically resume in this slice. A clean run
releases only its new lock after joined work and confirmed guarded retirement;
closed generations also refuse restart. Ordinary `serve`, including the
published 0.202.9 reader, refuses the recovery marker before registration.

This setup is not OS isolation or proof of process placement. It does not
change provider authentication, permission levels or canonical-chat writer
fences. Two setup generations passed on one selected Linux host using the
reviewed candidate, with the same runner identity, confirmed retirement and
no provider commands. This is not acceptance for every host or provider. An
earlier uncertain attempt remains preserved; do not treat a later success as
recovery of its unknown outcome. See [runner bindings](https://cli.dreamlake.ai/sandboxes#bind-a-runner-to-a-host).

### Closed-recovery succession (CLI 0.203.0+)

CLI 0.203.0 adds an explicit `--continue-closed` mode to `dl sessions recover-runner`.
It starts a fresh private generation from a confirmed **closed recovery directory**,
using the existing server's exact retired-runner registration condition. It does
not repeat the first-recovery POST, create another sandbox or change the saved
chat, root, environment, provider profile or predecessor directories. This mode
is published; fresh native and npm installation checks passed. Real-provider
acceptance remains open.

Pass the closed recovery directory as `--from-state-dir`, a distinct new private
`--state-dir`, and the same explicit `--namespace` and `--sandbox`. Both the closed
recovery and its original setup ancestry remain immutable. The chain is bounded
to 16 recovery directories and must be acyclic. Every preceding recovery journal
must be empty: even a nonempty journal containing apparently completed work is
refused. This is not general settled-work or crash recovery.

The mode checks the current owner, namespace, host, sandbox and exact retired
runner tuple, plus bounded complete pending/running/uncertain command lists.
These command reads are a preflight, not an atomic idle or queue reservation:
normal registration compares only the retired runner tuple. A concurrent command
may arrive after the reads. Existing target-only admission and current-epoch
claim fences still apply; the new foreground relay may accept newly admitted
work. Coordinate exclusive dispatch when a task requires a dedicated runner.
Only a confirmed normal registration response permits binding proof and the
foreground relay. Normal registration has no operation-ID readback: after a lost
or failed reply, even a matching observed epoch does not prove this invocation
won. The state stays nonresumable and permits `--reconcile-only` GETs, never another
registration, binding adoption or claim. Binding proof is reconciled only by its
exact retained binding ID; an unknown create result is never recreated.

The new local record uses version 2. Older clients and ordinary `serve` continue
to refuse it. Never remove a marker, copy a runner key or edit a record/lock to
work around that refusal. Source tests do not prove package publication or live
provider acceptance.

### Codex outside the shared app-server

Codex normally hosts an interactive session in a background app-server shared
by all its clients. With `--codex-standalone` the runner launches Codex tmux
sessions as `codex … resume --no-daemon <id>`, so that each is hosted in its own
pane. This covers `start`, `resume`, `restart`, and the relaunch after a
permission change. Permission levels, the Codex login and headless turns are
unchanged, and without the flag nothing changes.

- The runner needs tmux and a Codex CLI whose `codex resume --help` lists
  `--no-daemon`. It checks this at startup and before each launch, and refuses
  with `codex_standalone_unsupported` before anything runs.
- A live session of this runner that was launched without the flag is refused
  (`codex_standalone_incompatible_session`) by `send`, `resume` and tmux
  `restart`. It is neither used nor replaced. End it with `control stop`, then
  `control resume` it.

The [Codex native inbox](#codex-native-inbox) needs a session hosted this way,
but the flag alone does not make a session ready for it.

## Native chat adapter

A thread bound by the matching chat backend can stream Claude Code and Codex
through this runner into the same web conversation. The backend supplies a
versioned `nativeChatContext` on `start` and `send` commands; ordinary control
commands and environment launches alone do not create that chat binding.
Bound commands require `headless` mode. Claude uses `-p --output-format
stream-json --verbose --include-partial-messages`; Codex uses `exec --json`.
Later sends resume the exact recorded native session ID. This adapter uses no
provider SDK and no Codex app-server; the
[interactive preview](#interactive-native-chat-preview) does use the app-server.

With CLI 0.201.0 or newer and the matching backend:

1. Install Claude Code and/or Codex on the runner machine and complete the
   provider's normal login as the Unix user that will run `dl sessions serve`.
   Existing authentication is inherited; DreamLake does not copy credentials.
2. Check `claude --help`, `codex exec --help`, and `codex exec resume --help`
   for the streaming/resume flags above. The runner performs those bounded,
   help-only checks on startup. They make no model request and do not prove
   that the login, quota, selected model, repository or container is usable.
3. Start `dl sessions serve` under that user and inspect `dl sessions runners
   --json`. `nativeChatProviders` lists only providers whose host CLI flags
   were verified; `nativeChatVersion: 1` is present when that list is nonempty.
   The selected provider is checked again on the actual execution target before
   each native turn, including inside a pod. Host capability reporting remains
   conservative for providers installed only inside a pod image.
   Startup logs distinguish `cli_unavailable` and `stream_flags_missing`.
   Install/update the affected CLI and restart the runner to repeat the probe.
4. Select a headless environment and the verified provider through the matching
   chat launch flow. Completion still requires a successful provider turn.
   The CLI does not publish that GUI or provision a machine.

Only assistant text and tool names/statuses are forwarded. Provider reasoning,
tool arguments, tool results and raw stdout/stderr are excluded, including
failure receipts. Child-agent streams are not flattened into the root thread.
Native child-tree discovery remains separate from chat thread binding.

Each public event is fsynced locally before posting to
`POST /namespaces/:ns/session-commands/:id/native-events`
(`sessions(ns).commands.nativeEvents`). Sequences are contiguous and retries
reuse the identical event. An acknowledgment means the server durably stored
it; downstream chat delivery may still be pending. A terminal event is stored
before the command receipt. A lost lease stops the provider process. Delivery
failures retain an uncertain journal rather than starting another turn.

After a runner restart, recovery may resend journaled observations, never the
provider prompt. Events already accepted by the backend can be acknowledged
again with their original lease; unseen events require a live lease and remain
quarantined after expiry. Inspect the retained command and native session
before explicitly resolving uncertainty. Do not launch a replacement merely
because a streaming response was lost.

The adapters follow the providers' documented
[Claude headless stream](https://code.claude.com/docs/en/headless) and
[Codex non-interactive event stream](https://learn.chatgpt.com/docs/non-interactive-mode).

### Claude context forks (source implementation; not activated)

The canonical runner contains a host-callable Claude context-fork adapter, but
ordinary `dl sessions serve` does **not** advertise `nativeClaudeForkVersion`.
Help flags, a version string or an executable on PATH do not qualify this
boundary. Production activation still needs a reviewed exact provider binary
and profile boundary plus real provider qualification; generated process tests
are not provider or account acceptance. There is no public qualification override.

The matching backend selects an existing completed source cut and a different,
unused thread in the same private chat. This is a new native conversation bound
to that thread, not a native child Agent or a copy of the web chat. The initial
turn uses `--resume <source UUID> --fork-session` without `--session-id` and must
observe a distinct new UUID. Subsequent turns resume that new identity. The first
slice requires the same runner epoch, local repository, headless mode and exact
permission level. Toolbox, attention, target relay, pod and worktree modes are
incompatible with a fork.

Only a qualified producer emits an opaque effective-profile receipt for its
initial start and later completed cuts. Legacy starts are not adopted. Profile
identity uses the exact inherited `CLAUDE_CONFIG_DIR`, or absolute `HOME/.claude`
when that variable is absent, together with directory ownership and filesystem
identity. It reads directory metadata, not credentials or provider history.
This proves location and Unix ownership, not account or model equivalence;
credential changes inside that directory are outside that claim.

The new private journal marker is durable before launch and is refused by old
ordinary readers. A restarted process cannot replay it or reconstruct a joined
outcome from checkpoints. Replacement of the held record or profile closes
admission. An unknown launch, terminal, registration or delivery stays retained;
no replacement prompt is sent. Only observed process/stream closure and an exact
terminal, followed by event ACKs and authenticated finish, can report settlement.
The directory lock and inode checks are cooperative writer fences, not OS
isolation or proof against hostile same-user processes.

### Claude child activity (CLI 0.202.7)

Supported Claude `task_started`, `task_updated`, `task_progress` and
`task_notification` lifecycle messages are mapped to a bounded
`claude_native_child` activity. A valid root native session, task ID and run ID
are required; only a matching completed notification closes that activity.
Repeated lifecycle messages preserve one row. A changed root identity or
malformed lifecycle cannot be used as evidence for a different child.

The parent Agent/Task tool call may have its own activity row. It is separate
from the child lifecycle. Child text, arguments, results, summaries and private
history are not forwarded. Native children do not create chat reply threads,
and this metadata does not establish a complete native child tree. Codex child
lifecycle mapping is not supported by this increment.

An open or unsupported child lifecycle does not become successful merely
because the parent finishes. The runner retains uncertainty instead of
fabricating completion. Ordinary native-event acknowledgement and recovery
rules above still apply; a displayed activity is not proof of a new canonical
thread, remote placement or provider authentication.

### Interactive native chat (preview)

> Available only from a source checkout, together with a matching backend. No
> released CLI has it, and it is off by default.

An interactive chat turn can ask you, the owner of the conversation, to allow or
deny one command or file change. Only a runner
[bound to its enrolled host](#bind-this-runner-to-its-enrolled-host) offers it.

An installed `dl` release ignores the setting below. You need the source checkout
and a matching development backend on which your personal account is enabled for
this pilot. Ask whoever runs that backend to confirm this before you start the
runner. If the server answers `403` with `native_chat_interactive_disabled`, the
service has not enabled interactive chat for your account. The runner may not
show that code: it can report only that the outcome of its setup is unknown, and
it then keeps the state directory for inspection. Team permissions and the
selected namespace do not enable an account, so you do not need to change team
access.

On that machine, as the Unix user that will run the runner, sign in to the agent
CLIs you want with their own login: `codex login`, `claude auth login`. One is
enough. The runner uses the `codex` and `claude` on its `PATH` with that user's
ordinary profile, and never asks for or stores their credentials. Then start it:

```bash
DL_NATIVE_CHAT_INTERACTIVE=1 dl sessions serve --state-dir /home/me/.dreamlake/runners/host-bound --sandbox-host my-team/my-user/my-host --allow-repo /home/me/project
```

You must own the host, and it must be enrolled on this machine for your Unix
user. The runner proves this with the host's enrollment key before it accepts
work. It removes the DreamLake login that it started with from the environment
of the agent CLI.

One runner offers both CLIs. Up to four agent turns run at the same time, and a
turn that waits for your answer counts as one; further turns queue. A stop or an
answer reaches only its own turn. Each machine needs its own runner, with its own
state directory.

The runner then also registers `nativeChatInteractive` with the providers it can
offer. A CLI that is missing, or lacks a feature this chat needs, is left out:
the runner logs it as `unavailable with this installation` or does not name it.
If neither CLI can be offered, the runner does not start and registers nothing
(`native_interactive_unavailable`). It never becomes an ordinary runner, which
could take your other commands. Install or update one of the CLIs, or start it
without `DL_NATIVE_CHAT_INTERACTIVE`.

Each offered provider has the sign-in state that its CLI reported at the start:

- `ready`: the CLI says that it is signed in. No model request checks this.
- `required`: the CLI says that a sign-in is needed. Until then its turns fail
  with `native_auth_required`.
- `unknown`: the CLI cannot tell, for example with another API provider. A turn
  is still tried.

After you sign in, restart the runner to update that state. A backend that does
not know the field may refuse the registration.

The registration also contains `reservationVersion: 1`. Before the first message
of a new conversation goes to the provider, the runner sends the exact native
session ID to the backend and waits. Otherwise automatic session listing on the
same host could save that session in another namespace first. Only a valid `ok`
lets the message go on. After a refusal, a lost answer or an unknown one, the turn
fails with `native_session_unavailable`. The first message is not sent, and the
runner does not ask again by itself.
Later turns of a saved session reserve nothing.

Once a runner has saved `reservationVersion: 1` in its state directory, only a
version that supports it can reopen that state. Keep the state directory as it is.
Do not delete or change it to go back to an older version.

Each request for work then names the exact host binding that this runner proved
at its start (`expectedActiveBindingId`), and never a later one. The backend gives
interactive turns only to such a request. If the binding is no longer active, for
example because the runner was set up again, the backend answers
`native_chat_compute_access_changed`. The runner then takes no more work, does not
retry or retire the newer registration, and ends with `sandbox_claim_superseded`.
Its state directory is kept for inspection. Runners that do not offer interactive
chat ask for work as before.

Without `--sandbox-host`, or together with a target relay, native toolbox, pods,
`--agy` or `--local-claude`, the runner does not offer interactive chat. It logs
why, keeps its other functions, and refuses interactive turns. It never runs them
another way.

- Only conversations that chose interactive chat use it, in a headless `repo`
  session at `workspace-write`, or at `full-access` where the runner's operator
  [chose that](#full-access-and-the-native-console). Anything else is refused,
  never run as an ordinary turn. Other conversations keep the adapter above.
- Every turn, the first and each later one, must be in a repository that this
  runner trusts. The default is the directory where you started the runner. To
  name others, repeat `--allow-repo <absolute-path>`; the default then no longer
  applies. Each must exist and match exactly: a subfolder does not count.
  Otherwise the turn fails with `agent_repository_not_configured`.
- `--max-agent-permission` (default `workspace-write`) and, if set,
  `--max-human-permission` must both allow `workspace-write`. Otherwise the turn
  fails with `agent_permission_ceiling`. A higher limit alone gives interactive
  chat no more than `workspace-write`.
- An answer covers one request. Silence, a lost lease, a stop or an unexpected
  answer never allows anything.
- The runner declines without asking when a request needs more access, reaches
  outside the workspace, or cannot be shown in full (over 4096 bytes, hidden
  characters, or a recognized secret). The tool shows the reason.
- The chat backend receives tool inputs and outputs, up to 4096 bytes each, with
  recognized secrets removed. Redaction can miss a secret.
- A turn ends after 15 minutes, including the time it waits for you.

**Codex** runs as `codex app-server` with approval policy `untrusted` in its
workspace-write sandbox. The turn is refused if Codex reports network access or
extra writable folders outside the workspace, for example from your
`config.toml`. With Codex 0.180.0, a request to run a command outside the sandbox
can look exactly like an ordinary one. The runner therefore reads the call of the
current turn in the session file (JSONL) that Codex writes on this machine, and
asks you only if that call requested no extra access. The file must be readable
and must not be in the workspace or a temporary folder; if it is missing or
unclear, the request is declined. The file is not uploaded.

Some models make Codex wrap commands in a script. The runner then cannot tell from
the record which permissions a command requests, so it declines the command. With
stable Codex 0.180.x, the runner avoids this: it asks Codex to offer its own tools
directly (`features.code_mode.direct_only_tool_namespaces`), for that conversation
only. Your existing Codex settings stay in effect, and your `config.toml` is not
changed. If you exclude `functions` there, wrapped commands are still declined.

**Claude Code** is started in `acceptEdits` mode, where it edits workspace files
without asking. It can report the stricter `default` mode instead, as 2.1.358 does
when `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` is set. The turn then stays in `default`,
and the chat also shows the file edits that Claude Code asks about.

If the first reply from Claude Code already names any other mode, your message is
not sent. Older versions name no mode there, and a mode can also change later. If
the runner only then sees a mode it does not accept, it stops the turn, but Claude
Code may already have acted on your message. Check the session and your files
before you send it again.

The command sandbox of Claude Code is required. On Linux that needs `bwrap` and
`socat`, and without them the runner does not offer Claude Code.
Checked with 2.1.358, that sandbox covers shell commands only. File tools, MCP
servers and hooks run outside it, under Claude Code's own permission rules.

For both providers, your own allow rules, MCP servers and hooks on this machine
still apply, and what they allow is not asked in the chat. This is not isolation
of the whole agent.

#### Idle wait (pilot)

The setting `DL_NATIVE_CHAT_IDLE_WAIT=1` is off by default and needs a server with
the matching route. Without it, each long poll is itself a claim, so one lost
answer ends the runner, and it cannot start again from that state directory. With
it, the runner waits with a request that claims nothing. It sends one claim only
after the server reports work.

When there is no work, the runner just waits again. It also waits again after a
lost connection, a timeout or an HTTP 408, 429 or 5xx answer, with pauses that
grow from 1 to 30 seconds. This covers a network that is not back yet, for
example right after a laptop wakes. Any other failure ends the runner without a
claim. Examples are a refusal, a redirect, an invalid answer, a certificate error
and a server without the route. A claim with a lost answer still ends the runner
and is never repeated.

The setting needs everything that interactive chat needs. Without that, the
runner does not start.

#### Slash commands in the chat (pilot)

The setting `DL_NATIVE_CHAT_SLASH=codex,claude` is off by default. It names the
providers whose slash commands you, the owner, can run in the chat itself. It
needs everything that interactive chat needs and a server with the matching
route. For `claude` it also needs `DL_NATIVE_CHAT_CLAUDE_EXECUTABLE`. It opens no
terminal in the browser, and it does not turn on the native console below.

```bash
DL_NATIVE_CHAT_INTERACTIVE=1 DL_NATIVE_CHAT_SLASH=codex,claude DL_NATIVE_CHAT_CLAUDE_EXECUTABLE=/home/me/.local/bin/claude dl sessions serve --state-dir /home/me/.dreamlake/runners/host-bound --sandbox-host my-team/my-user/my-host --allow-repo /home/me/project
```

The list comes from the CLI on the host, with your own commands and skills for
Claude Code. For Codex, the runner reads the menu of a new, empty Codex session in
a private tmux server, so Codex also needs tmux. It types only `/` and the down
arrow there. Each command is one of these:

- **It runs or shows something.** Examples are `/model`, `/status`, `/compact` and
  `/review`. Choices appear as labeled options.
- **The chat does it.** `/help` lists these too. `/new` and `/clear` start another chat, `/resume` opens the
  history, `/copy` and `/export` use the visible messages, and `/exit` closes the
  tab. Nothing is sent to the CLI. Your own command with one of these names runs
  instead.
- **It is not available**, and the list says why. Examples are commands that change
  global settings, sign-in or permissions.

While a command runs, no chat turn runs in that conversation. Approvals work as in
a chat turn: each one is a question, and only your answer allows it. A command or
skill that somebody wrote asks you before it starts, because its file can run
shell commands and allow tools without asking. The runner checks it again right
before it runs. If it changed in between, nothing is sent.

While the agent writes, the chat shows whole lines, and finished sentences and
clauses of plain prose. Anything else, such as a link or a possible secret, waits for the end of its
line.

If the agent used tools, the final text lists them below its answer, also when the
command failed or was stopped. Each has a name and an outcome: `done`, `failed`,
`denied` if you refused it, or `unconfirmed` if the CLI did not report how it ended.
What a tool was given or returned is not shown there.

- **Messages.** If the first word starts with `/` and has no other slash, the
  message is never sent to the agent. A path such as `/usr/bin` is ordinary text.
- **`/model`** applies to this conversation only and writes no configuration. Codex
  keeps the choice with its session. For Claude Code, the runner keeps it in its
  state directory and applies it before each message. If Claude Code no longer
  accepts it, your message is not sent.
- **`/goal`** for Codex shows, pauses or clears a goal. Codex goes on with an active
  goal as soon as its session is opened. Commands that would open the session are
  therefore refused until you pause or clear the goal. They are also refused if
  Codex does not confirm that there is no active goal.
- **`/plan`** for Codex turns Plan mode on or off, and Codex confirms the setting.
  With a task, as in `/plan <task>`, the agent also works on a plan in that mode.
  Plan mode then stays on until you turn it off.
- **`/mention <file name>`** for Codex offers up to 20 tracked files of the folder
  whose path contains that text. The one that you choose is added to your message by
  name. Its content is not read, and nothing is sent. Files that Git does not track,
  links, files with more than one hard link, and names that suggest secrets or hold
  unusual characters are not offered.
- **`/fast`** for Codex appears only if Codex lists it. It asks first, because Fast
  can cost more. It applies to this conversation until you turn it off.
- **`/warnings`** and **`/subagents`** for Codex show counts only. The warnings are
  those that Codex reports when it opens the session.
- **`/plan <task>`** for Claude Code asks first, and then gets one plan as text. That
  one process runs in Plan mode with tools and MCP servers turned off. The task is sent
  only after Claude Code confirms that mode and its sandbox settings, and the process
  ends if a tool appears anyway. Your hooks and `@` file references still apply, and a
  hook can have effects of its own. Later messages use the original permissions of the
  chat. With full access, this also runs `DL_NATIVE_CHAT_CLAUDE_EXECUTABLE`. If that
  program does not accept these options, or the sandbox cannot start, nothing is sent
  and no other program is tried.
- **`/config`** and **`/sandbox`** for Claude Code only show a few settings that it
  reports, and change none. Paths, hooks, addresses and other values that could be
  private are left out. They do not test whether the system enforces the sandbox.
- **`/usage`** for Claude Code shows the context tokens of this session. It does not
  show the cost or the limits of your account.
- **`/diff`** for Codex compares tracked files in the folder with the last commit.
  New files and submodules are not shown. Files whose names suggest secrets are left
  out, and the answer says how many. Git runs in the read-only sandbox of Codex
  without a network, and runs no hooks, filters or external diff programs. If that
  sandbox cannot start, for example because the runner is in another macOS sandbox
  itself, `/diff` and `/mention` fail. They never run Git without it.

A command ends after ten minutes without an answer from you, when you stop it, or
when the runner stops or loses contact with the server for 20 seconds. If the
runner cannot prove that the process has ended, the conversation stays locked, as
with the native console.

#### Full access and the native console

Both are off by default, and you choose each one per provider when you start the
runner. They need everything above, and are offered only to you, the owner.

| Setting | What it allows |
| --- | --- |
| `DL_NATIVE_CHAT_CONSOLE=codex,claude` | Open the provider's own terminal interface for a conversation, for example for its slash commands. |
| `DL_NATIVE_CHAT_FULL_ACCESS=codex,claude` | Start new conversations at `full-access`. Needs `--max-human-permission full-access`. |
| `DL_NATIVE_CHAT_CLAUDE_EXECUTABLE=<absolute-path>` | The program that both of these run for Claude Code. Required if either of them, or `DL_NATIVE_CHAT_SLASH`, names `claude`. Ordinary restricted turns still use `claude` from the `PATH`. |

```bash
DL_NATIVE_CHAT_INTERACTIVE=1 DL_NATIVE_CHAT_CONSOLE=codex,claude DL_NATIVE_CHAT_FULL_ACCESS=codex DL_NATIVE_CHAT_CLAUDE_EXECUTABLE=/home/me/.local/bin/claude dl sessions serve --state-dir /home/me/.dreamlake/runners/host-bound --sandbox-host my-team/my-user/my-host --allow-repo /home/me/project --max-human-permission full-access
```

A setting that cannot be honoured stops the start with
`native_interactive_refused`. The runner asks the installed program for its help
text, and leaves out what that program does not support. The program for Claude
Code must belong to you or root, and no other user may be able to change it. It
must also report its own sign-in. If it is signed out, the runner offers neither
setting for Claude Code, even when `claude` on the `PATH` is signed in. Restricted
chat with `claude` goes on. Sign in and restart the runner to change that.

**Full access** asks the provider to run without its sandbox and without asking
for approval. Expect the agent to be able to change any file and run any command
that your Unix user can. The setting covers only new conversations that you start
at that level. It raises no existing session and gives other agents nothing more.
Leave `--max-agent-permission` as it is, because that limit belongs to the
built-in agent.

| Provider | Chat turn | Console |
| --- | --- | --- |
| Codex | sandbox `danger-full-access`, approval policy `never` | `codex --yolo resume --no-daemon <id>` |
| Claude Code | `--dangerously-skip-permissions` | `--dangerously-skip-permissions` |

Managed policies and the provider's own controls still apply, so it can still
refuse something or ask you to confirm its first use. If a chat turn starts in
another mode than the one requested, your message is not sent. If Claude Code
reports another mode only later, the turn stops, but it may already have acted on
your message. Claude Code 2.1.358 stays in a stricter mode while
`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` is set. Full-access chat turns are then
refused, and the console shows `manual mode on`.

**The native console** runs `codex resume` or `claude` in a tmux server of its
own on the host. It needs tmux 3.2 or later in `/opt/homebrew/bin`,
`/usr/local/bin`, `/usr/bin` or `/bin`. What you type and see there does not go
through the chat.

- The console and the chat take turns. While a console is open, no chat turn runs
  in that conversation.
- On an empty prompt that it recognizes, the runner types one `/` and nothing
  else. It never confirms anything. A sign-in, a question whether you trust the
  folder, or a warning waits for you.
- For a new conversation, the runner reserves the session ID before it opens the
  console. Codex creates that ID through its app server. The ID for Claude Code is
  always the same for one conversation on one runner. If you close Claude Code
  before you say anything, it saves no session, and your first chat message then
  begins one with that same ID.
- On exit, a new session is saved as private. If you move to another session
  inside the console, for example with `/new`, the chat stays with the first one.
- The console ends when you close it, when the provider exits, when the runner
  stops, or after 20 seconds without contact to the server. The runner first
  closes its terminal, and then stops the process if it can prove that it is the
  one it started.

If the runner cannot prove that the process has ended, it reports
`native_console_unconfirmed`. The conversation then stays locked and the state
directory keeps its record. Find that process on the host and end it yourself. The
next start with the same state directory reports the end again, and a runner that
was stopped this way may still refuse to start with `sandbox_state_unfinished`.

## Commands and receipts

### Reusable execution environments

The environment API is available in CLI 0.201.0 and requires the matching
backend. An environment saves an explicit runner, absolute repository path,
isolation and permission policy. It is not a running sandbox or a conversation.
Creating or updating one executes nothing. A launch snapshots its selected
revision into the existing durable command queue; later configuration changes
cannot reroute that command.

Save a configuration as `review-environment.json`, using an owned runner ID
from `dl sessions runners` and a path on that runner:

```json
{
  "runnerId": "0123456789abcdef01234567",
  "isolation": { "kind": "worktree", "repo": "/srv/project" },
  "permissionLevel": "read-only",
  "mode": "headless"
}
```

```bash cli-help="sessions environments create"
dl sessions environments create "Remote review" --config review-environment.json --request-id env-review-1 --namespace bob --json
```

```bash cli-help="sessions environments list"
dl sessions environments list --namespace bob --json
```

```bash cli-help="sessions environments show"
dl sessions environments show <environment-id> --namespace bob --json
```

```bash cli-help="sessions environments launch"
dl sessions environments launch <environment-id> --revision 1 --request-id review-launch-1 --provider claude --prompt "Review this checkout" --namespace bob --json
```

Keep the request ID and exact input after a lost response. Repeating them returns
the admitted command; changed input with the same ID conflicts. `--wait` defaults
to zero, returning the command immediately. Poll using `dl sessions control wait`
or `sessions(namespace).commands.wait`; a waiting timeout does not cancel the
execution. Pending, running and uncertain receipts are not evidence of completion.
The launch currently requires the pinned runner to be online and advertise the
requested capabilities. It does not provision a machine or install a provider.
An omitted mode is saved as `headless`; this runs provider turns and is not proof
of a persistent native chat connection. Native chat and browser navigation
acceptance are separate from these environment operations.

```bash cli-help="sessions environments update"
dl sessions environments update <environment-id> --revision 1 --name "Code review" --namespace bob --json
```

```bash cli-help="sessions environments archive"
dl sessions environments archive <environment-id> --revision 2 --namespace bob --json
```

```bash cli-help="sessions environments unarchive"
dl sessions environments unarchive <environment-id> --revision 3 --namespace bob --json
```

Updates use an expected revision and replace the complete configuration when
`--config` is supplied. Archiving prevents new launches; it leaves already
admitted commands, running sessions, files and history alone. List returns at
most 100 entries and reports `truncated` when more exist; `show` still reads an
exact known ID. Configurations accept no arbitrary shell setup or credentials.

The TypeScript operations are `sessions(namespace).environments.create`,
`list`, `get`, `update`, `archive` and `launch`. Launch returns `{ command,
created }`; the command includes the immutable environment provenance and uses
the existing command observation/cancellation methods.

```ts
const api = dl.sessions('bob');
const env = await api.environments.get(environmentId);
const { command } = await api.environments.launch(env.id, {
  requestId: 'review-launch-1', environmentRevision: env.revision,
  provider: 'claude', prompt: 'Review this checkout'
});
// Retain the submitted revision/body with requestId before attempting a retry.
const receipt = await api.commands.wait(command.id, 25);
```

Every command moves through `pending → running → completed | failed`, or
`cancelled` (owner, while pending) or `uncertain`: the runner stopped renewing
its lease, the command was interrupted, or a side effect may have started
before a failure (for example the agent process exists but registration was
refused). An uncertain receipt carries a `result.checkpoint` with what is
known (native session id, tmux session, working directory) and must be
inspected, never retried blindly. A failed or uncertain receipt also carries
`result.error`: the runner's error code and message, and for a provider that
ran, its exit code, signal and bounded, credential-redacted stderr/stdout
tails (`stderrTail`, `stdoutTail`), so "Not logged in" or a stack trace is
readable from `sessions control list` instead of a bare `claude_failed`. The
top-level `error` stays the short code callers branch on. `--wait` polls for
the receipt; `--wait 0` returns the pending command for later
`sessions control wait`.

```bash cli-help="sessions control start"
dl sessions control start --provider claude --repo /abs/repo --isolation worktree --branch feat/x --permission workspace-write --prompt "Run the tests and report" --name "Test runner"
# Reuse the checkout as is, headless:
dl sessions control start --provider codex --repo /abs/repo --isolation repo --permission read-only --mode headless --prompt "Summarize open TODOs"
```

A Codex session's identity is only known from its own launch (`codex exec
--json` reports the thread id), so an interactive Codex start runs one
headless first turn with the prompt and then resumes that thread in tmux;
Claude sessions start directly with a chosen session id. The runner never
guesses an identity from transcripts that appear in the directory.

`--isolation worktree` creates `~/.dreamlake/worktrees/<repo>-<branch>` with
`git worktree add`; `repo` uses the checkout as is. A start that fails or is
cancelled before its session exists removes the worktree it created and the
branch it created for it, and only those: once `git worktree add` returns, the
runner writes this creation's identity into the worktree's git admin directory
(`dreamlake-session`) and records the branch's tip, and it removes the
worktree only while it carries exactly that identity, checked out on that
branch at that tip. Removal is never `--force`, so a worktree the provider
edited is kept; a branch the provider committed to is kept with its worktree;
a worktree moved away, replaced or re-created at the same path is not touched;
a worktree whose `git worktree add` was itself cancelled or timed out has no
identity yet and is kept (`identity_missing`), its path in the checkpoint;
the branch is deleted only if it still points where it started and no worktree
has it checked out. The receipt's `checkpoint.worktree` reports `removed`,
`branchDeleted` and, for anything kept, the `reason`. A worktree is also kept
when a tmux teardown could not be verified (a process may still run there) or
when the agent process exists and only its registration failed
(`registration_failed`; the checkpoint carries the native session id and cwd
to register by hand). `pod` is part of the
contract and requires explicit `sessions serve --pod-config /abs/config.json`.
Without that configuration it returns `pod_not_configured`; pod mode is headless only. `--permission` maps to `claude --permission-mode`
(`plan`, `acceptEdits`, `bypassPermissions`) and `codex --sandbox`
(`read-only`, `workspace-write`, `danger-full-access`).

```bash cli-help="sessions control send"
dl sessions control send <session-id> "Please rebase on main and rerun CI"
# A turn under a lower ceiling than the recorded level, for this turn only:
dl sessions control send <session-id> "Summarize your state" --permission read-only
# A session registered without a level (sessions register, dl claude) is refused until one is recorded:
dl sessions control restart <session-id> --permission workspace-write --raise
```

A session that was registered rather than started by a runner has **no
recorded permission level**, and a runner refuses every turn for it
(`permission_level_unknown`) — `--permission` on `send` or `resume` only ever
lowers a recorded level for one turn, it never supplies a missing one. Record
it once with `control restart --permission <level> --raise` (the person
confirms on a terminal; the runner must have been started with
`--max-human-permission <level>`), then `send` plainly.

A runner executes one turn per session at a time; a second `send` while one
is running is refused (`session_busy`), and a provider that exits with an
error after running is reported `uncertain` (it may have edited files).

### Codex native inbox

`--native-inbox` puts the message in the inbox of a live Codex session with
`codex queue`, instead of typing it into tmux or running a headless turn.
Codex decides when to read it: a busy session takes it later, and an idle live
session may start a turn at once. There is no notify-only choice.

```bash
dl sessions control send <session-id> "Rebase when you are done" --native-inbox
```

A `completed` receipt means Codex acknowledged the message, nothing more.
`result.nativeInbox` holds `queue: "acknowledged"`, Codex's `messageId`,
`wake: "native_default"`, `resume`, and `observation` and `completion`, which
are always `unknown`. The receipt never carries a reply; read the conversation
for one. The message is a command argument of `codex queue`, so other users of
the runner machine may see it in the process list while that command runs.

The message runs under the thread's own policy, so the runner queues it only
when all of this holds, and otherwise refuses without queueing anything:

- The runner is on Linux with tmux. It then advertises `codexQueueVersion: 1`
  if its Codex CLI has the command; that says nothing about any one session.
- The session is a registered, unarchived Codex session bound to this runner,
  using the default Codex home. Pods, custom Codex homes, sub-agent threads
  and sessions bound to a native chat are refused.
- Its tmux session is live, owned by this runner, and was launched at the
  recorded permission level.
- Codex runs the thread inside that pane. When the shared Codex app-server
  hosts the thread, which is what Codex does whenever its daemon is in use,
  the message is refused. Start the runner with `--codex-standalone` to avoid that.
- Codex has recorded a turn since that process started, in the registered
  directory, and its recorded grants are exactly those of `read-only` or
  `full-access`. `workspace-write`, extra writable roots and custom profiles
  are refused. After a `start`, `resume` or `restart`, run one ordinary turn
  first.

That last point also holds for a new session: the first prompt of `start` runs
headless, before the tmux process exists, so it does not count. Send one
ordinary message and let its turn begin before you use the inbox:

```bash
dl sessions control send <session-id> "Summarize the open work"
dl sessions control send <session-id> "Rebase when you are done" --native-inbox
```

The runner never sends such a message by itself. The first receipt only says
that the text was typed; if the second command is refused with
`codex_queue_policy_unverifiable`, nothing was queued and you can repeat it.

`codex_queue_policy_unverifiable` means one of these could not be shown;
`codex_queue_policy_mismatch` means the evidence contradicts the record.
`--permission` cannot change the level of a queued message. `--resume` is
refused for now (`codex_queue_resume_policy_unproven`), because the policy the
resumed thread would run under cannot be verified.

These checks are snapshots, repeated right before and right after the command.
Codex has no way to queue a message only if the policy is still the same, so a
change between two checks, or before Codex reads the message, can go unnoticed.
A change seen before the command refuses it; one seen afterwards makes the
receipt `uncertain` (`codex_queue_policy_changed`).

`codex queue` has no idempotency token. The runner records the attempt before
it starts the command, and if the outcome is unclear (timeout, cancellation,
crash, missing acknowledgement) it reports `uncertain` and never sends the
message again. Check the conversation before you resend.
When Codex did acknowledge it, `result.checkpoint.codexQueue` keeps the
`messageId`.

```bash cli-help="sessions control broadcast"
dl sessions control broadcast "Stop and summarize your state" --session <id-1> <id-2>
```

```bash cli-help="sessions control resume"
dl sessions control resume <session-id> --prompt "Continue"
```

```bash cli-help="sessions control restart"
# Lower a session to read-only and continue the same conversation:
dl sessions control restart <session-id> --permission read-only
# Raising is the person's explicit ask; the runner must have been started with --max-human-permission:
dl sessions control restart <session-id> --permission full-access --raise --reason "needs to run the deploy"
```

`restart` is the one sanctioned way to change a session's permission level:
the runner stops the session's process (the tmux session it owns, the
headless turn it is executing) and resumes the same native conversation under
the new level, which becomes the level recorded for every later turn. The
levels are ordered `read-only` < `workspace-write` < `full-access`. Lowering
always passes. **Raising** needs `--raise` and, on a terminal, a typed
confirmation: the server cannot tell a token holder from a person, so the CLI
asks the person and only then sends `raise: true`; without a terminal nobody
can be asked, so the raise is refused (exit 1): a script or an agent holding
the token cannot widen a session on its own. The raise must also stay within the
executing runner's **human cap**, `sessions serve --max-human-permission
<level>` (advertised as `capabilities.humanPermissionCap`, shown by
`sessions runners`); a runner without one allows no raise
(`session_permission_cap`). A session with no recorded level treats any level
as a raise. The built-in agent never raises (`agent_permission_ceiling`), and
a child session never passes its parent's level (`parent_permission_ceiling`;
`parent_permission_changed` when the parent moved meanwhile). A pod session
cannot change policy in place (`pod_restart_unsupported`): start a new one at
the wanted level. The receipt carries `permissionLevel`,
`previousPermissionLevel`, `stopped` (interrupted turns, tmux stopped) and
`argv`, the exact command line the runner ran, so the provider's permission
mode is readable next to the level that was authorized. A headless restart
without `--prompt` relaunches nothing (`executed: false`): the record moves
and the next headless turn runs under it. The server records the level it
validated at submission, never the one the runner echoes; a disagreement is
kept as `observedPermissionLevel` and a `permission_mismatch` history entry,
and `result.effectivePermissionLevel` says what the session is authorized at
when the receipt lands (a raise revoked while the command was queued is not
applied). Every receipt of a turn (`start`, `resume`, `send`, `restart`)
echoes its `argv`; a tmux resume into a live session reports `argv: null`.

```bash cli-help="sessions permission"
dl sessions permission <session-id> read-only --reason "review only"
```

`permission` moves the recorded level **without** a runner round-trip
(`PATCH …/permission`, `sessions(ns).permission`). Only the record moves: the
running process keeps its level until the next `resume`, `send` or `restart`
re-applies it, and the output says so when the runner last ran under a
different level. The runner records the level every tmux process was launched
under (`@dreamlake_policy`) and never types into a live process whose launch
level is not the authorized one: a `send` or `resume` into such a process
stops it and relaunches it under the record first (receipt `relaunched: true`,
`previousProcessLevel`), and a process whose launch level was never recorded
(started by an older runner) is refused with
`permission_unverified_restart_required` until `control restart` relaunches
it. The raise rule is the same as `restart`'s, with the cap taken
from the session's bound runner, else the owner's single online runner.
`permissionHistory` (origin `token` for the CLI and scripts, `agent` for the
built-in agent, `runner` only on a mismatch entry; oldest first, last 50),
`observedPermissionLevel` and `permissionChangedAt` are visible to the owner
on the session descriptor.

```bash cli-help="sessions control stop"
dl sessions control stop <session-id> --yes
```

`stop` ends the runner-owned tmux session and interrupts any headless turn
the runner is executing for that session, reporting only after the process
has ended (`stop_unverified`, uncertain, if it does not within the wait); it
reports `stopped: false` when nothing of this session was running on that
runner.

```bash cli-help="sessions control status"
dl sessions control status <session-id>
dl sessions control sync <session-id>
dl sessions control subagents <session-id>
```

`status` reports a heuristic run state from the transcript tail and process
liveness: an alive session whose last message is the assistant's and that has
been quiet is `waiting` (needs a human). `sync` uploads the current transcript
through the existing conversation API with a revision check. `subagents` lists
the subagents a Claude session spawned, from its project directory; Codex
records none on disk.

```bash cli-help="sessions control list"
dl sessions control list --session <session-id>
dl sessions control wait <command-id> --wait 120
dl sessions control cancel <command-id>
```

### Wait for any command (CLI 0.203.1)

CLI 0.203.1 adds this command and SDK method. A matching server with the
command-set observation endpoint is required; an older server refuses the
request. Installing this CLI does not upgrade the server.

```bash cli-help="sessions control wait-any"
dl sessions control wait-any <command-id-a> <command-id-b> --wait 25 --json
# A single immediate observation:
dl sessions control wait-any <command-id-a> <command-id-b> --wait 0 --json
```

Pass 1–16 distinct lowercase 24-hex **command IDs**, in the desired order, not
session or native-child IDs. The default `--wait` is 25 seconds; only integers
from 0 through 25 are accepted. The SDK equivalent is
`sessions(ns).commands.waitAny(commandIds, waitSeconds, { signal })`.
Both make one GET, with no automatic retry or fallback to serial command waits.
An older server's 404 is a refusal.

The closed observation contains `version`, `observedAt`, `reason`, `terminalIds`,
`unresolvedIds`, and the ordered `commands`. Each command reports only `id`,
`status`, `cancelRequested`, and `leaseLapsed`. A completed, failed, cancelled or
uncertain ledger row takes precedence (`terminal-observed`); otherwise a running
row with a missing or lapsed lease gives `lease-unresolved`; otherwise the result
is `timeout`. An uncertain row belongs to both ID subsets. A timeout is a valid
observation, not an error, and none of these states proves delivery, process exit,
or descendant cleanup.

Ctrl-C stops and joins this observation's transport; it does **not** cancel any
command. Use the separate `cancel` command when interruption is intended. The
client allows the requested wait plus ten seconds for transport, authority checks,
and bounded response reading (64 KiB). A transport timeout, authentication failure,
or invalid response is an error, never a fabricated timeout observation. This
finite client allowance does not guarantee that a stalled server database read
has finished when the client stops observing.

## Live state and subagent events

```bash cli-help="sessions heartbeat"
# From a Claude Code hook (settings.json): the hook JSON on stdin names the session and the tool.
dl sessions heartbeat --state running --hook-stdin
# From a script or another relay, for an explicit saved session:
dl sessions heartbeat --session <session-id> --state waiting-for-user --tool Bash
```

```bash cli-help="sessions event"
dl sessions event --kind SubagentStart --hook-stdin
dl sessions event --session <session-id> --kind SubagentStop --subagent agent-abc --finished --tokens 1200
```

`heartbeat` posts what a session is doing **now** to
`POST /namespaces/:ns/terminal-sessions/:id/heartbeat` (`sessions(ns).heartbeat`):
a `liveState` of `starting`, `running`, `waiting-for-user`, `idle`, `stopped`
or `uncertain`, with the current tool (at most 128 characters) and the start
of the prompt (`promptHead`, at most 200 characters, collapsed to one line,
redacted by the server and visible to the owner only). The CLI truncates to
those bounds, sends exactly one request with a 5 s timeout, prints the receipt
**without** the prompt head (JSON shows `promptHeadChars`) and exits 1, never
2, on failure, so a relay can never block the tool call it reports on. `event`
posts a native subagent's `SubagentStart` / `SubagentStop` to `…/:id/events`
(`sessions(ns).event`); one child row per session and `subagentId`
(`^[A-Za-z0-9._:-]{1,128}$`), merged so a late or replayed event never
overwrites a newer one. `--finished` defaults to `--at`; `--tokens` is a total.

Who the relay speaks for is decided by trusted evidence, never by a lookup
and never by the payload: `--session <id>` (with `--namespace`); else the
native identity the provider itself set in the environment
(`CLAUDE_CODE_SESSION_ID` for Claude Code hooks and tools, `CODEX_THREAD_ID`
for Codex, `ANTIGRAVITY_CONVERSATION_ID` for AGY; an explicit `CLAUDE_SESSION_ID` wins), resolved through the env
file `sessions register --write-env` wrote at
`~/.dreamlake/sessions/<native-uuid>.env`; else the sourced
`DREAMLAKE_TERMINAL_SESSION_ID` / `DREAMLAKE_SESSION_NAMESPACE` pair. An
unregistered native session is an error that names the registration to run.
`--hook-stdin` reads a Claude Code hook's JSON from stdin and uses only
`tool_name`, `prompt`, `agent_id` and `agent_type` (never tool input,
responses or paths) to fill the flags not given explicitly; its `session_id`
is checked against the environment's identity and a disagreement is refused
(exit 1, nothing sent). Ready-to-copy `settings.json` hooks are on
[Claude Code hooks for live state](https://cli.dreamlake.ai/dev/claude-code-hooks).

```bash cli-help="sessions tree"
dl sessions tree <session-id>
```

`tree` reads `GET …/:id/tree` (`sessions(ns).tree`): the session, its managed
children (`control start --parent`, breadth-first, depth ≤ 3, ≤ 200 nodes)
and, under each, the native subagents its hooks reported. A session node
shows live state and current tool, permission level, isolation (what the
runner recorded at start: `repo`, `worktree` + branch, `pod`; the working
directory for sessions registered by Nymph or started before isolation was
recorded), runner and finish time; a subagent node (`↳`) its state, token
total, last event and finish time. The last line counts nodes and says
`truncated` when a bound was hit and when a looping parent link was cut.

```bash cli-help="sessions watch"
# One session, readable lines:
dl sessions watch --session <session-id>
# Everything in the namespace, one JSON frame per line:
dl sessions watch --json
```

`watch` follows `GET …/terminal-sessions/watch` (SSE, `sessions(ns).watch`)
and prints each frame as it arrives: `ready` (what is watched, from when),
`liveState` / `heartbeat` (state, source, tool, prompt head), `subagent`,
`receipt` (a control command reaching a final status, with its level and the
`argv` a restart ran) and `permission` (a recorded level change with its
origin). Frames are batched by the server (2 s of quiet or 5 s at most) and
the lapse into `uncertain` 60 s after the last active beat arrives as a
`liveState` frame of its own. There is **no catch-up**: the stream carries
exactly what happens after `ready.at`; re-read `sessions list` and `sessions
tree` after it ends. The server ends every stream after 15 minutes with an
`end` frame and `watch` exits 0 — reconnect in a loop; Ctrl-C also exits 0. A
stream that closes without `end` (network, server restart) exits 1 with a
memo; a stream `error` frame (`access_expired`, `access_unavailable`,
`session_watch_unavailable`) is printed and exits 1. `--json` writes NDJSON,
one `{"type": …}` object per line, keepalive comments dropped.

Who is reporting follows from `--runner`: present, the beat comes from that
runner (`source: runner`; the session must be bound to it, else
`409 session_runner_mismatch`); absent, from the session's own hooks
(`source: hook`). `--source` may only agree. `dl sessions serve`
reports on its own: `running` every 10 s while it executes a headless turn
of a session, then `waiting-for-user` (the reply awaits a person), `stopped`
after a `stop` or a cancelled turn, `uncertain` after a provider failure,
`starting` after a tmux launch; a session the server does not let the runner
speak for is logged once and dropped until a `resume` or `restart` of it
completes there. A `starting` / `running` beat older than 60 s reads as
`uncertain` on every descriptor (`liveState`; `liveStateReported` keeps the
raw value); `waiting-for-user`, `idle` and `stopped` do not go stale. Beats
are monotonic on `--at`: an older one than the stored beat is not written and
the receipt says `accepted: false`.

## Rename and archive

```bash cli-help="sessions archive"
dl sessions rename <session-id> "Flaky test hunt"
dl sessions archive <session-id>
dl sessions unarchive <session-id>
```

Archiving hides a session from default listings; `sessions list --archived
include` or `--archived only` shows it. The conversation, links and
descriptor stay; no process is stopped.

## Built-in agent from the CLI

```bash cli-help="sessions chat"
dl sessions chat "Which of my sessions need attention?"
# Allow lifecycle and messaging tools this turn:
dl sessions chat --control "Send 'rebase on main' to the two Claude sessions working on notes"
```

```bash cli-help="sessions tool-calls"
dl sessions tool-calls <conversation-id>
```

`chat` runs one turn of the same harness the app's agent uses. Control tools
are offered only with `--control`, memo appends only with `--notes-write`;
every tool call leaves a durable receipt that `tool-calls` lists.

Interactive runner mode requires tmux 3.2 or newer. Commands that take a
window or pane target address the session's pane as `=name:`; tmux 3.5a cannot
resolve a bare `=name` for them when no client is attached, which made every
tmux resume fail with `tmux_mark_failed`. Each new session receives
an atomic launch nonce in its tmux session environment. If creation is
interrupted, cleanup checks that nonce and targets the exact session ID;
it never kills another session that reused the same name. A cancelled paste
or submit is reported as uncertain if text may have reached the provider.

## Explicit local pod configuration

The configuration pins `image` to a SHA-256 digest, lists exact absolute
`repositories`, and sets `network` (`none` or `bridge`), `cpus` (up to 16),
and `memoryMb` (128–32768). Optional `envFiles` maps `codex` or `claude` to
absolute private files. Credentials are never inherited from the service.
The image must include Node, the provider CLIs and a system CA certificate bundle, with a writable
`/home/agent` for UID 1000. Containers have a read-only root, no capabilities,
no host home/socket mount, and an independent home volume. Read-only policy
also makes the repository mount read-only. Native Claude plan mode alone
is not an OS sandbox.

## Cancellation, children and recovery

Cancelling a running command requests interruption. The runner reads the
command every 2 s while it executes, on a clock of its own (lease renewal,
every 10 s, also carries the cancel but a slow renewal never delays it), sends
the provider process SIGTERM at once and SIGKILL 5 s later, so a running
headless turn is dead within about 10 s; it does not assert that its effects
were undone.
Interrupted work is uncertain. A `send` typed into a tmux session has already
completed by the time it could be cancelled; interrupt that session with
`control stop` or a follow-up message.
`--parent <session-id>` records a managed child and enforces its parent's
recorded permission ceiling. `sessions children <session-id>` lists those
children; normal control commands operate on their IDs. Native provider
internal subagents remain inspection-only.

The runner fsyncs intent and checkpoints to private journal files before
execution. `sessions runner-journal` inspects them. On restart it uploads
late observations through `commands.reconcile`, and periodically rechecks active leases until they expire, without changing uncertain
to completed or replaying the command. Verified old pod/tmux executions are
stopped; unverified old processes quarantine new provider work. Preserve
these files until the old process outcome has been checked. A journal is
recovery evidence, not proof that an interrupted action never happened. A missing
runner identity stays quarantined; restore its state file or inspect and stop
the old execution first. After verifying that it stopped, an operator can run
`sessions runner-journal --acknowledge <command-id> --reason "verified stopped"`
to retain an audit reason and release that local quarantine. This does not replay
the command or change its server outcome.

For commands originating from the built-in agent, `sessions serve` trusts only
its current repository by default. Repeat `--allow-repo <absolute-path>` to
configure exact allowed repositories. `--max-agent-permission` defaults to
`workspace-write`; increasing it is an explicit operator decision. Send/resume
cannot exceed the session's recorded startup policy, and sessions with no
confirmed startup policy must be inspected before execution.

`sessions browser-actions <conversation-id>` reads durable browser receipts.
`sessions agent-projects`, `sessions project-search <project-id> <query>
--content`, and `sessions project-file <project-id> <file-id>` use the same
permission-checked project tools as the agent. Content search is paginated;
inspect `partial`, `skipped` and `nextCursor` even when a page has no matches.

`sessions tool-calls <conversation-id> --limit 50 --json` returns `toolCalls`
and `nextCursor`. Pass that opaque value with `--cursor` for the next page.

### Target registration diagnostics (CLI 0.203.2)

While a target registration is unobserved, the relay retains only a closed
`register` phase and the existing normalized failure code. It does not retain
raw response bodies, URLs or provider output. If an exact GET later confirms
the registration, the obsolete failure is cleared. An unknown transport outcome
remains unknown; this diagnostic does not establish the historical cause of a
lease failure and adds no POST, end event, replay or recovery action.

### Inactive clean-commit integration

CLI 0.203.2 contains a private, generated-test-only Claude headless integration
for an exact trusted repository commit. It does not advertise a public clean
capability, add a CLI selector, or infer support from an executable. Activation
and real-provider qualification remain separate work.

It uses the existing canonical chat binding and common execution sandbox and
workspace writer. The runner stages the committed regular/executable files in
a new private directory, records the manifest, and observes that directory's
identity before a native process can start. Dirty and untracked source files are
excluded. This is source provenance, not a new Git HEAD, a fresh provider
account, a clean HOME/configuration, or OS/container isolation. The unchanged
staging helper's file, byte, metadata and time bounds still apply.

A completed second turn uses the same native session, sandbox and observed
directory; it does not copy the source again. The native UUID and launch intent
are durable before process creation. Lost observation, native-registration and
finish replies permit only exact GET reconciliation, never resending those
mutations. Registration binds the actual observed cwd before native events are
published. A completed finish releases the common writer only after the owned
process has joined and the exact settlement is read back.

This first integration owns one fresh private runner generation. Unknown work,
cancellation of admitted work, failed registration or an unconfirmed finish retains the journal
and runner lock; an expired server lease does not prove the old process stopped.
Retained command reads are observation-only, with no replay or automatic writer
release. Even a normally retired clean generation cannot be automatically
reopened in this slice. The durable root marker makes older ordinary runners
refuse it before HTTP. Local inode and content checks assume cooperative
writers; they do not prove absence of an unobserved transient replacement.

In CLI 0.205.0, an idle stop joins the already-issued claim
under its own finite transport timeout rather than aborting its reply. Only a
known empty reply, current local authority and released journal work permit one
guarded retirement. A late command is not executed; a late command, lost reply,
timeout or malformed response retains the lock without retirement or retry.
Retirement records offline status; it does not fence remote work.

The opt-in `scripts/verify-native-session.ts` can verify a real provider against
a clean disposable repository. `scripts/acceptance/codex-pod.Dockerfile` pins a
Codex test image with system CA certificates: Node's bundled trust store alone
does not establish that native Codex can validate TLS. The script stops and
removes its test container/home after checking same-session resume; production
runner homes remain retained. No credentials belong in the image or repository.

#### Verified relay staging (source only)

The internal `stageCleanRelay` helper stages explicitly selected full-file puts
and deletes over an exact trusted commit. It snapshots the input and bytes before
its first asynchronous step, verifies each expected base blob and mode, and
checks a versioned overlay digest before creating the destination. It does not
read dirty or untracked worktree files, apply shell patches, or run repository
hooks. The original `stageCleanCommit` operation remains base-only.

The closed overlay uses normalized relative paths and regular/executable files
only. Duplicate paths, traversal, symlinks, gitlinks, file/directory conflicts,
wrong base identities and digest mismatches are refused. The base and supplied
overlay share the existing 64 MiB logical byte bound, including base files later
deleted or replaced; each file is at most 8 MiB. The final tree has at most 10,000
files and 20,000 entries, with paths bounded to 4,096 UTF-8 bytes and depth 64.
Platform pathname limits may refuse a path below these ceilings. These are data
bounds, not a process memory limit. One 60-second execution budget
covers snapshot validation, Git reads and materialization; joined cooperative
cleanup can exceed it.

A distinct version-2 manifest records base provenance, the overlay digest,
destination identity and sorted final file hashes and origins. It is not accepted
as a version-1 clean-command manifest or an execution permit. An existing or
partial destination is refused rather than resumed. Cleanup removes only still
identical owned entries; a replacement or uncertain cleanup is retained. The
source repository is unchanged, subject to the same cooperative-writer limits
as committed-file staging.

This source increment does not add a public relay/reset selector, change a chat
binding, grant a workspace writer, provide fresh provider HOME/authentication or
pin arbitrary tools. Provider execution and canonical command integration remain
separate qualification work; it does not activate either public DSH runtime pin.

### Ordinary local canonical sandbox (source only)

A private qualified runner boundary can bind a fresh canonical Claude repo/headless
thread to the existing common runner sandbox and workspace writer. Later turns
reuse the exact native session, canonical chat/root, sandbox and observed directory
identity. The source-only public selector is opt-in; its production compatibility
table is empty. No real executable is qualified by this change, and ordinary
`serve` remains unchanged. Unknown executable tuples refuse before registration.
Generated installed npm/native fixtures exercised this source wiring with a private
fixture executable. They do not qualify a real provider, activate backend admission
or prove a fresh public package installation. The production qualification table
remains empty.

`--claude-binary /absolute/path` selects a location, never a supplied trusted hash.
The selector uses the normal PATH when the flag is absent. It does not run a
version probe or install/login/configure anything. It holds the exact executable,
current HOME/profile and explicitly trusted repository identities; refuses unsafe
or changed locations and loader overrides; and captures a bearer-scrubbed provider
environment once. Default profile semantics remain ordinary HOME with no invented
`CLAUDE_CONFIG_DIR`; an explicit override stays explicit. Profile metadata proves
location and ownership, not login, account or model identity. Protected directories
must belong to the current Unix user and not be group/world writable; executable
ownership may also be root. Selection accepts at most 64 repository roots,
4096-byte paths, a 1 GiB executable and 128 KiB environment, with a 10-second
admission/observation deadline. Pending OS reads are joined; this is not a hard
wall-clock limit.

The mode is exclusive: no AGY, pod, sandbox-host, target relay, native toolbox,
Codex standalone, clean-workspace or fork selection. After separate executable
qualification and backend admission, it advertises only Claude/repo/headless plus
the existing native-chat, runner-sandbox and local-sandbox capabilities. GUI and
conversational launch use the same saved environment/runner and canonical thread;
there is no second route or implicit worker bootstrap. The long-lived process
must remain running. `--once` means at most one command and is unsuitable for an
ongoing conversation.

A new private state root is required. The fsynced `local-runner-v2` marker records
only support/profile/repository identity and permission ceiling, never environment
or credentials. Both old v1 roots and v2 roots refuse reopening even after graceful
retirement. No lock deletion, automatic resume, binding adoption or recovery is
provided here; a fresh worker does not continue an existing bound thread.

In CLI 0.205.0, SIGINT or SIGTERM stops new claims and joins an
issued claim under its existing `--poll` plus 10-second transport allowance
(at most 35 seconds). A known empty reply, unchanged local authority and released
journal permit one retirement request with a 10-second allowance. These are
network budgets plus cooperative cleanup, not a hard wall-clock shutdown limit.
A command delivered after stop is not executed; it remains unresolved with the
lock retained. Lost, timed-out or invalid claim/retirement replies are never
retried or treated as clean shutdown. Cancellation of already-admitted work
keeps its existing join and uncertainty rules.

This mode runs in an explicitly trusted existing repo. Dirty and untracked files
remain ordinary workspace contents: no clean snapshot, HOME/account isolation or
OS sandbox is implied. It excludes clean staging, worktrees, pods, targets,
attention/toolbox and native forks. Legacy bindings are not adopted. Loss of the
qualified capability or a changed path, inode, profile or canonical identity
refuses subsequent effects rather than selecting a legacy execution path.

Before invoking the provider, the runner durably records the exact claim and
observes the common writer. Lost observation, registration and finish replies use
an exact GET, never another POST or prompt. The separate local journal and root
marker refuse ordinary-reader reuse; retained unknown work is observation-only,
not automatically resumable. Only a known joined terminal outcome with acknowledged
native events and exact server settlement releases the writer. Cancellation or
uncertain cleanup retains custody; stopping a common sandbox does not itself kill
processes or delete files. Fresh public installed readback and real same-chat
selected-provider acceptance remain separate release gates.

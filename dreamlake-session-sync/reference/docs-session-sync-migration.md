<!-- generated from https://docs.dreamlake.ai/session-sync/migration.md at 0.1.463 d76c8b3d2; do not edit -->

# CLI and Session Sync migration

Start with an inventory. Most users need no data migration. Keep existing
logins, profiles, version pins, machine keys, service definitions, grants,
archives and local progress. Work as the original user on the original
computer. Never paste credentials, private settings or conversation text
into a report.

## Decide what needs to move

| What you use today | Action |
| --- | --- |
| CLI, npm, SDK, cloud session commands or resource links only | Keep using them. No source setup or collection is required. |
| A standalone DreamBot | Keep the existing binary, settings and updater. The CLI recognizes it as external. |
| A Nymph node for compute or terminal access | Leave it running. No re-enrollment, permission change or Session Sync installation is needed. |
| A Nymph collector for local metadata or archives | Preview it, then move one verified collector at a time. Preserve the existing mode and history. |
| An existing independent Session Sync source | Verify it with `dl ss doctor` and `dl ss status`. Avoid a second grant for the same directory. |
| New local history sync | Use [new source setup](docs-session-sync.md#set-up-a-source) only if you want to authorize new collection. |

Remote `dl sessions sync --target` and `--all` still discover metadata.
Explicit `dl sessions upload-conversation` remains a file upload.
If an older script sets `DREAMLAKE_CONVERSATION_FILE`, review it separately.
From CLI 0.225.0 a Memo or Artifact link no longer sends that file.
For an approved export, select the exact saved session and file in a
[separate upload](https://cli.dreamlake.ai/sessions#optional-conversation-upload-0790).
Do not replace a one-file approval with directory-wide collection.
`dl nymph setup --migrate` changes a node's local access policy and is
unrelated to this procedure.

## 1. Inspect the installation

Use macOS or glibc Linux on a supported architecture. For WSL, use the
original Linux distribution, Linux home directory and user. A managed
Nymph service on Linux needs a working systemd user manager. Native
Windows can run the CLI and the supported DreamBot build. Do not point
a new Linux collector at another user's Windows profile.

Before invoking an **older** native CLI, prevent that old updater from
adding a missing DreamBot. In PowerShell use
`$env:DREAMLAKE_INSTALL_CLI_ONLY = '1'` and `Get-Command dl,dreamlake`.
On macOS and Linux run the following in the current shell.

```bash file="terminal"
export DREAMLAKE_INSTALL_CLI_ONLY=1
export DREAMLAKE_DISABLE_AUTOUPDATER=1
for tool in dl dreamlake nymph session-sync dreambot; do
  command -v "$tool" || true
done
dl --version
dl self-update --status
```

If `dl` is absent or shadowed, check the verified `dreamlake` launcher.
Use the original install method. For an unpinned managed native CLI,
`dl self-update` updates that CLI. For npm, update the installed
`@dreamlake/dreamlake-cli` package in the same global or project scope.
Keep source builds and organization-managed installations with their
maintainer. Respect an existing pin. If a compatible version cannot be
selected without changing it, get the owner's approval first.
For a missing CLI use the [official installer](https://cli.dreamlake.ai/installation).
Do not layer a native installer over npm to solve a PATH conflict.

Use **CLI 0.225.0 or later** for this guide. Check `dl plugin list --json`
and `dl plugin doctor --json`. A tool marked `external` stays under its
original installer. Verify the executable path and version before use.
The CLI-only installer and login never require plugin setup.

### If a directory permission check fails

Some older Linux installs created group-writable directories when the
shell used `umask 002`. A CLI upgrade preserves those permissions. If
plugin diagnostics or installation report an ownership or write-access
error, leave any running service alone. Inspect the reported directory
and its parents as the original user.

```bash
ls -ld "$HOME/.dreamlake" "$HOME/.local" "$HOME/.local/bin"
```

Missing directories on a new installation are normal. For a personal
directory you own, first verify the path, contents and intended access.
With the owner's approval, remove group and other write access on just
the affected directory. For example, if only `~/.local/bin` is affected,
use `chmod go-w "$HOME/.local/bin"`. Check each path separately. Never
apply a recursive permission change, follow an unexpected link or alter
a shared directory. For shared or unfamiliar paths, ask the administrator
to check the installation. Run `dl plugin doctor --json` again and retry
only the requested operation.

## 2. Identify the collector

If Nymph is present, inspect `nymph --version`, `dl nymph list --json` and
the owner's service manager. With a managed node use
`dl nymph status --name NAME --json`. For a standalone installation use
`nymph instances --json` and the original service definition. If available,
`nymph daemon status ENROLLMENT_ID --json` checks an exact enrollment.
Record the original service name, running state, absolute configuration
path, confirmed machine ID, enrollment ID, worker ID and namespace.
Before stopping an old service, check the selected instance's confirmed
connection in `nymph instances --json`. If necessary, read just the
`worker_id` from that service's latest successful connection log
(`server-issued worker id received`). Match the instance, machine and
enrollment to the same connection. A provisional worker ID is insufficient.
Capture only necessary identifiers. Do not copy a private key.

A new node leaves history collection off. Check the selected configuration's
session switches and applicable policy without printing its contents. When
there is no collector, finish with a verification report. Do not install a
plugin just to check a CLI-only or compute-only machine.

If the computer collects history, install the client **without setting up
new sources**. Use the existing verified client when available.

```bash file="terminal"
dl install --plugin ss
dl ss migrate --dry-run --json
```

The preview runs locally. It lists eligible configurations, service
observations, provider roots and prior scope. It also reports previous
migration records. For a custom location or several enrollments, select
one with `--config /absolute/path/to/nymph.toml`. A false `required` result
with no active collector means there is nothing to move. If you expected
a source, check the actual path, account, existing local deny settings and
provider support. Never relax a deny setting to make a migration appear.

## 3. Review access and schedule the handoff

Use the personal login that owns the original source on the same server.
Check the active environment with `dl auth status`. If needed, use `dl login`.
A token for a machine, automation or an agent cannot approve collection.
Match the preview to the original namespace, provider, canonical directory
and prior grant. Back up important data according to your normal policy.
The migration also writes a private backup of configuration and relevant
SQLite state below `~/.dreamlake/session-sync/migrations/`. Retain it.

A prior metadata-only source stays metadata-only. Full content requires
both existing local and server approval. Confirm the exact scope at the
prompt. Stop and ask the user before renewing full access, changing a
directory, broadening history, reducing a previously approved scope, or
removing anything. Keep a mixed or unsupported collector in place if the
tool cannot verify every binding. Unsupported providers gain no body access.

### Nymph 0.1.108 and older services

The released 0.1.108 daemon needs a **verified stop** for migration.
`requiresStoppedService: true` means the same precaution applies. Check
active jobs, terminals and any other workloads with the owner. For a
managed node use `dl nymph jobs list --name NAME --json` and check
Lakeshore as well. Older versions show recent tracked Runs only. If
identity, idleness or approval for downtime is uncertain, leave the old
service running and defer the handoff.

Use an independent terminal that will survive a service stop. With the
owner's approval, stop only the selected service. Use
`dl nymph stop --name NAME` for a managed node or its original service
manager otherwise. Keep a service that was already stopped in that state.
Set `NYMPH_CONFIG` and `WORKER_ID` below from the previously confirmed
configuration path and connection. Never guess an ID.

```bash file="terminal"
dl ss migrate --config "$NYMPH_CONFIG" --dry-run --json
dl ss migrate --config "$NYMPH_CONFIG" --stopped --worker "$WORKER_ID"
```

If the preview has no enrollment receipt, also supply
`--enrollment "$ENROLLMENT_ID"` from that confirmed connection. The worker
selects the scoped metadata cache backup. The server checks enrollment,
machine and account. The stopped path edits only legacy collection switches.
After success or confirmed recovery, **restore the original running state**
using `dl nymph start --name NAME` or the same service manager. Do not
restart a collector with an unresolved handoff. See [recovery](#recovery-and-rollback).

### A service that can hand off while running

Only when the preview verifies a live, supported collector and
`requiresStoppedService` is false, run `dl ss migrate --config "$NYMPH_CONFIG"`.
For one unambiguous configuration, `dl ss migrate` is sufficient. The client
coordinates the pause with the old collector. Compute stays running.
Do not manually delete handoff files or start another watcher.

### Automation

Use `--json` for structured receipts. After reviewing a metadata-only
migration, a noninteractive operator can add `--metadata-only --yes`.
For previously verified full scope, use `--full --yes` only with explicit
approval for that exact handoff. These flags cannot upgrade a metadata
grant. The migration checks previous permissions and reconciles eligible
sessions, then starts the independent watcher. Never pass `--yes` as a
substitute for the user's choice. Never run `dl ss setup` as a fallback
for a failed migration.

## 4. Verify both services

```bash file="terminal"
dl ss doctor --json
dl ss sources list --json
dl ss status --json
dl ss sync --dry-run --json
dl ss migrate --dry-run --json
```

Compare the scope, destination and source IDs with the record from the
handoff. Check for a running watcher, no blocked or failed transfers and
no unexpected pending work after reconciliation. Repeating a completed
migration reuses the receipt. In Sessions, verify an existing record by
ID, including its name, access, source, links and readable history when
applicable. Do not copy a real conversation into a test or report.

For a compute node, compare `dl nymph status --name NAME --json`,
`dl nymph doctor --name NAME --json` and `dl hosts status NAME --json`
with the original IDs. Verify a fresh connection and the original job
state. For an external service, use its native status and the same server
record. Missing runtime information means verification is incomplete.
Do not launch a job to test migration. Even a history-only Nymph can be
retained. Uninstall and permanent unregister require separate decisions.

## Recovery and rollback

- **Lost network or interrupted command.** Keep all files. Reconnect to
  the same account and server, repeat the dry run for the exact path and
  inspect the recorded phase. Retry the same operation. If rollback is
  required, recover before starting a second collector.
- **Mismatch, access denied or changed policy.** Stop. Check the original
  account, directory, enrollment and namespace. A later revocation takes
  precedence. Never restore credentials by copying old token files.
- **Restore the previous collector.** Confirm the backup, exact path and
  unchanged authorization. For 0.1.108 repeat the approved idle check
  and stop procedure first. Pause the affected Session Sync watcher if
  necessary, accounting for other sources it serves. Run
  `dl ss migrate --rollback --config "$NYMPH_CONFIG"`. Verify the rollback
  receipt, restore the original node service state and recheck the
  previous collector and any other Session Sync sources. Keep the backup.
  Cloud history and original session files survive rollback.
- **Recovery blocked.** Leave conflicting collectors stopped, report the
  last successful phase, backup location and sanitized error, and ask the
  owner to resolve the conflict. Never delete a journal, clear a grant
  manually or re-enroll the computer to work around it.

## Switch to full conversations later

Make this a separate decision. Review the exact original directory and
namespace, history start and audience. With approval, run
`dl ss setup --provider codex --path "$CODEX_ROOT" --namespace "$NAMESPACE" --since "$APPROVED_START" --full`
using the approved timestamp or scope. Substitute `claude` for Claude Code.
Check the review screen, then verify with `dl ss doctor` and
`dl ss sync --dry-run`. A running watcher can begin sending changes as
soon as the grant is saved. See [privacy and revocation](docs-session-sync.md#privacy-and-revocation).

## Copy into Codex or Claude Code

```text
请按照 DreamLake 官方迁移指南（https://docs.dreamlake.ai/session-sync/migration.md）检查并完成本机需要的 CLI、Nymph 和 Session Sync 迁移，保留现有配置、机器身份、同步记录和权限范围，遇到停机、重新授权正文、扩大范围或删除配置时先征得我的同意，最后验证相关服务并报告结果和回滚方法。
```

Report what changed, what stayed unchanged, service status, scope, verification
gaps and recovery steps. Keep private identifiers local when sharing a report.

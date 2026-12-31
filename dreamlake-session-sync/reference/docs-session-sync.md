<!-- generated from https://docs.dreamlake.ai/session-sync.md at 0.1.461 c5da7f6bc; do not edit -->

# Session Sync

Keep a readable copy of selected coding conversations in DreamLake. Session
Sync runs on the computer with the original files. You can use it on a
laptop that has never been registered as a compute node.

| Goal | Start here |
| --- | --- |
| Review local history without uploading | `dl install --plugin ss`, then `dl ss scan` |
| Collect from a new local directory | [Set up a source](#set-up-a-source) |
| Move a Nymph collector | [Migration guide](docs-session-sync-migration.md) |
| Find or link a saved session | [Sessions in the CLI](https://cli.dreamlake.ai/sessions) |
| Offer compute or run a job | [Lakeshore setup](https://docs.dreamlake.ai/lakeshore/setup) |

## Set up a source

Install the [DreamLake CLI](https://cli.dreamlake.ai/installation). If this
computer already collects session history, start with the
[migration guide](docs-session-sync-migration.md) to keep existing IDs and progress.

```bash file="terminal"
dl login
dl ss setup
dl ss scan
dl ss sync --dry-run
```

If Session Sync is missing, setup can install it after confirmation. Next,
review the proposed directories, provider, destination namespace, history
and content. The initial choices are the personal namespace, full
conversations with metadata, sessions started in the last seven days and
background sync off. An alternative is **Metadata only**. Confirm only the
scope you intend. To review before any upload, leave background sync off
and check that an earlier watcher is stopped.

A history window uses the session start time. Recently editing an older
conversation does not bring it into scope. The client skips undated records
for a bounded window. Choose all history only if you intend to authorize
older and undated sessions too.

Run `dl ss` to send pending changes. Use `dl ss start` to keep watching and
`dl ss stop` to pause. Check `dl ss status` after signing in again or
restarting the computer. See the [command reference](https://cli.dreamlake.ai/session-sync)
for filters, custom paths, JSON output and recovery.

### Set up metadata only without a prompt

For a **new** installation, first check the active personal account. Set
`NAMESPACE` to its verified personal namespace. Use the following sequence
only after approving the default Codex directory and the last seven days
of metadata. It leaves the watcher off.

```bash file="terminal"
dl auth status
dl install --plugin ss
dl ss scan --provider codex --since 7d --json
dl ss setup --provider codex --namespace "$NAMESPACE" --since 7d --metadata-only --yes
dl ss sync --dry-run --json
```

Check the preview, then run `dl ss sync --json` and `dl ss status --json`.
An unchanged second sync should create zero records. When automating setup,
`--yes` requires an explicit mode. Only select `--full` after separate
approval for conversation content.

## Privacy and revocation

- **Metadata** includes identifiers, title, provider, activity times,
  working directory, repository information and supported parent, fork and
  subagent relationships. A title or path can reveal sensitive details.
- **Full conversations** also include supported user and agent messages
  and eligible tool inputs and results. The client excludes unrelated
  files and provider credential stores, filters unsupported records and
  redacts recognized secrets. Redaction has limits. Keep a sensitive
  directory out of scope or choose metadata only.
- **Access** is limited to the source owner and authorized namespace
  administrators for new private archive storage. The selected directory
  stays bound to that owner, provider, namespace and installation. A
  project link, a resource reference or a skill installation never grants
  permission to upload conversation history.

Some Codex child files contain a copy of the parent's conversation. Session
Sync preserves the [relationship](https://docs.dreamlake.ai/lakeshore/hosts/native-session-lineage)
and omits that copy from the child's upload. It can sync the original
parent separately if the source and history range cover it. If the
boundary is unclear, the client reports a sync failure for that file.

In Sessions, open the source settings. A **Session Sync** entry shows the
provider, short source ID, content mode, history start, authorization,
last contact and, when active, expiration. Check the full ID locally with
`dl ss sources list --json`. Choose **Revoke authorization** for the
intended source. You can also run `dl ss sources disable SOURCE_ID`.
Check the remote result if the client was offline. An expired or revoked
credential cannot authorize another upload or make pending bytes readable.

Revocation stops future collection under that grant. It leaves existing
sessions, names, access rules and links in place. Pausing the watcher,
logging out, removing a local program and revoking access are different
actions. For renewed access, review setup on the original computer.

## How sync works

The personal login creates or renews a [session archive source](https://docs.dreamlake.ai/sources#session-archive-sources).
Its scoped credential can report entries, request storage uploads and commit
changes for that source. It cannot enroll a host, schedule work or open a
gateway. The server checks membership, source authorization, history range,
mode and revision. It rechecks access when issuing upload permission and
committing a verified snapshot.

The client records acknowledgments by source, native ID and component.
It can resume interrupted uploads and reconcile after the watcher restarts.
A repeated scan retains the same cloud identity. A new source with the
same native ID does not inherit another account's archive. Explicit parent
and component evidence preserves lineage within the correct source.
A synced conversation can be read without creating a computer or an
execution target. The [original registry and terminal controls](https://docs.dreamlake.ai/lakeshore/hosts/browser-terminal)
still require their own access for live work.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No files found | Inspect `dl ss sources list`, the provider home, directory ownership and session **start** dates. Check the selected history range. |
| No recent uploads | Compare `dl ss status` and `dl ss logs --tail 30` with the source's last contact. Resume the watcher if intended. |
| Needs authorization | Verify the personal login, original server and namespace membership. Review the exact source locally before granting access again. |
| Interrupted transfer | Reconnect, run `dl ss doctor`, then `dl ss retry`. Preserve the state database. |
| No terminal action | A synced source supplies history. Live control needs a separately authorized, runnable computer and session. |
| An old collector is present | Preview [migration](docs-session-sync-migration.md) before starting a second collector. |

<!-- generated from https://cli.dreamlake.ai/session-sync.md at 0.226.0 b15fc661; do not edit -->

# Session Sync

`dl ss` and `dl session-sync` run the same tool. Use it for local Codex and
Claude Code history. [Sessions](https://cli.dreamlake.ai/sessions) manages cloud records, remote
discovery and explicit file uploads. A [Nymph node](https://cli.dreamlake.ai/nymph) is optional.

**Already collecting with Nymph?** Follow the [migration guide](https://docs.dreamlake.ai/session-sync/migration)
first. Setting up a second collector can give one directory two writers.

## Scan locally

```bash cli-help="session-sync scan"
dl ss scan
dl ss scan --provider codex --since 30d
dl ss scan --provider claude --pending --json
```

Install with `dl install --plugin ss` if needed. Scan works before login.
It compares local metadata and saved acknowledgements without registering a
source, creating cloud sessions or uploading content. Before configuration it
looks for the default provider roots. After setup it uses enabled sources.
`--pending` limits the results to records still needing attention. Treat
paths, times and native IDs in JSON as private.

## Authorize a source

```bash cli-help="session-sync"
dl login
dl ss setup
dl ss scan
dl ss sync --dry-run
```

Review the real directories, provider, destination namespace, content,
history, audience and background setting before confirming. Setup requests
a grant using the selected personal login. It verifies that grant and saves
local settings. It starts the watcher only when requested. A watcher
already running will pick up an enabled source.

Check `dl auth status` first. A machine identity, a
`DREAMLAKE_API_KEY` override or a `DREAMLAKE_REMOTE` value that points
elsewhere stops personal authorization. Use a dedicated personal shell
and the intended saved login. Keep existing machine settings intact.

| Setting | First interactive setup |
| --- | --- |
| Provider | Detected Codex and Claude Code directories, selectable |
| Destination | Signed-in user's personal namespace |
| Content | Full redacted conversations and metadata |
| History | Sessions started in the previous seven days and new sessions |
| Background | Off |

Pass the **provider home**, for example `~/.codex` containing `sessions/`
and `archived_sessions/`, or `~/.claude` containing `projects/`. The initial
paths honor `CODEX_HOME` and `CLAUDE_CONFIG_DIR`. Use a single provider with
`--path`. Keep the directory private, locally owned and stable.

In automation specify a mode explicitly. These examples are alternatives
and each authorizes the stated scope. Substitute your own namespace.

```bash cli-help="session-sync setup"
dl ss setup --provider codex,claude --namespace alice --since 7d --full --yes
dl ss setup --provider codex --namespace alice --since new --metadata-only --yes
```

`--yes` alone cannot authorize a first upload. Choose exactly one of
`--full` or `--metadata-only`. For unattended setup, `--background` starts
collection immediately after approval. `--since` accepts durations such as
`7d` or `30d`, `all`, `new`, or a past RFC 3339 timestamp. The approved start
is saved as a fixed instant. A session started earlier stays outside the
grant even if a message arrives today. If no reliable start time is
available, a bounded scan skips that session. Review the skipped count
before assuming history is complete. Only `all` includes undated history.

## What reaches DreamLake

Both modes can include the title, native IDs, provider, timestamps, activity,
working directory, repository information, parent, fork and subagent links.
A title, branch or directory can itself reveal private information.
Metadata-only skips message bodies and tool payloads. Full mode adds
supported conversation messages and eligible tool calls and results.
When Codex includes parent history in a child recording, the client keeps
the relationship and skips the copied prefix. The parent must qualify for
sync separately. An ambiguous boundary blocks that file.
Recognized secrets are redacted or excluded. Review sensitive sessions
before enabling a directory. Pattern matching cannot detect every secret.

The grant covers one account, namespace, provider, directory identity,
mode and history range. A source credential cannot enroll a computer, run
commands or connect to a gateway. Keep `~/.dreamlake/session-sync/config.toml`
private. The service reuses this scoped credential independently of the CLI
login. Logging out does not revoke it. See
[privacy and revocation](https://docs.dreamlake.ai/session-sync#privacy-and-revocation).

## Sync once

```bash cli-help="session-sync sync"
dl ss sync --dry-run --json
dl ss
dl ss sync --provider codex --since 7d
dl ss sync --provider claude --session NATIVE_ID
dl ss sync --metadata-only
```

With no subcommand the tool performs one incremental sync. Without an
enabled source it requests setup. `--dry-run` previews local work without a
remote call or state change. Use the session's **native ID** from the scan.
Narrowing a run to metadata leaves existing archived bodies intact and
does not change future full runs. A wider history or full content beyond
the existing grant requires a new setup review. To change a directory
from metadata to full, run `dl ss setup --provider codex --full` for that
directory with its original namespace, path and approved start.

Repeated syncs reuse acknowledged records. Progress is stored in
`~/.dreamlake/session-sync/state.db`. Check created, updated, unchanged,
pending and failed counts. An unchanged session does not need resending.
Run `dl ss retry` after correcting a failure. It accepts the sync filters
and `--dry-run`.

## Background sync

```bash cli-help="session-sync start"
dl ss start
dl ss status --json
dl ss logs --tail 30
dl ss logs --follow
```

The independent local process watches for changes, periodically checks for
missed files and backs off on errors. A lock prevents overlapping syncs.
Use `dl ss stop` to pause the watcher or `dl ss restart` to pick up a new
executable. Check `dl ss status` after a reboot and run `dl ss start` if
needed. Logs in `~/.dreamlake/session-sync/logs/` contain operational
events. `dl ss config` shows settings without credentials. Change the
periodic check with `dl ss config set interval 5m` (2 seconds to 1 day).

## Manage sources

```bash cli-help="session-sync sources"
dl ss sources list --json
dl ss sources add codex --path ~/custom-codex --metadata-only
dl ss sources disable claude
dl ss sources enable claude
dl ss sources remove SOURCE_ID
```

Each additional directory needs its own review. Use a source ID when
several roots share a provider. Disable stops local collection and attempts
to revoke the credential. Check the result, especially when offline.
Enable reauthorizes the saved scope. Remove revokes and forgets that local
source while retaining cloud history. To revoke remotely use the
[session source controls](https://docs.dreamlake.ai/sources#session-archive-sources).
Stopping the watcher alone leaves authorization in place.

## Troubleshooting

```bash cli-help="session-sync doctor"
dl ss doctor --json
dl ss status --json
dl ss retry --dry-run
```

Use `--json` on core commands for automation. Check the exit status and
per-source errors. A scan can succeed offline while the grant is invalid.
After expiration, revocation, lost namespace access or a directory change,
check the signed-in account and destination before approving setup again.
For connection failures, restore access and retry. When another sync holds
the lock, wait for it to finish. Keep progress files in place. For legacy
configuration use `dl ss migrate --dry-run` and follow the
[migration and rollback procedure](https://docs.dreamlake.ai/session-sync/migration).

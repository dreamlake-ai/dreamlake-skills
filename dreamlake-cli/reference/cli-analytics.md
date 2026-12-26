<!-- generated from https://cli.dreamlake.ai/analytics.md at 0.213.0 61dfc02e; do not edit -->

# Product analytics

Available starting with CLI **0.56.0**. Usage measurement runs without prompts, banners,
or changes to stdout/stderr. It reports registered command names, duration and
exit outcome, never arguments, paths, tokens, command output or error messages.
Delivery is best effort, detached, and limited to authenticated personal sessions.
Help, version, telemetry settings and internal helpers are excluded.
`run` records only its fixed command name. Parser errors and commands with
explicit URL, remote, token, debug, gateway or origin overrides do not upload
a completion event.

## Local error history

```bash cli-help="telemetry errors"
dl telemetry errors
dl telemetry errors --limit 100 --json
# Linux with a systemd user journal
dl telemetry errors --nymph
```

Starting in CLI **0.189.0**, with telemetry enabled, failed invocations are recorded on this computer even
when signed out. The viewer reads this OS user's journal across accounts,
newest first. It returns 20 records by default. Choose 1–1000 with `--limit`.
The JSON array includes the command, UTC time, CLI version, platform, elapsed
milliseconds, exit code and event UUID. Use the UUID to match a delivered
`cli_command_completed` record. The delivery state is `sent` after API
acknowledgement, `pending` while queued, or `local` for failures that will
never be queued. An unknown command is recorded under the last recognized
parent or `dl`. The invalid input is discarded.

`local_issues` lists best-effort session failures such as an unavailable
runtime, skipped discovery results, registration, heartbeat or transcript
upload failures, and unconfirmed SSH cleanup. These codes stay on disk, even
when the completion itself is sent. A provider may exit successfully while
one of those steps fails. Its original exit code is preserved.

On Linux, `--nymph` reads the last seven days of the current user's systemd
journal for Nymph archive wake, discovery backlog, native registration,
metadata deferral and SSH interruption warnings. It returns only UTC times,
the source and fixed codes. Retries may produce several warnings per session.
This explicit read works independently of CLI analytics. The CLI never uploads
the journal or changes Nymph settings. Disabling CLI telemetry does not erase
systemd logs.

## Opt out

Disable before running any command:

```bash
DREAMLAKE_TELEMETRY=0 dl list
```

Or save the preference (no network request):

```bash cli-help="telemetry"
dl telemetry disable --quiet
dl telemetry status
dl telemetry enable --quiet
```

`DO_NOT_TRACK=1` also disables telemetry. Environment opt-out overrides saved
preferences. Missing preferences enable measurement; malformed/unreadable
preferences disable it. Settings live in `~/.dreamlake/telemetry.json`.

The CLI sends an opt-out header on DreamLake API requests, including direct
fetch paths to its configured server. Other API clients can send
`X-DreamLake-Telemetry: off` (or `DNT: 1`) themselves. This disables product
analytics for that request, not operational, security or billing records.

Events go to the configured DreamLake API, never directly to PostHog. Server
operators store events in owned PostgreSQL and configure PostHog to sync the
selected event table. PostgreSQL retains the owned history independently.
Each recorded completion is committed to `~/.dreamlake/telemetry-events` before
upload is attempted. The private rotating journal retains delivered and pending
events for up to seven days, 10 MiB or 10,000 records, whichever limit is reached
first. Rotation occurs on eligible invocations and writes, so an idle installation
cleans up when next used. The original UTC event timestamp (milliseconds) and
UUID remain unchanged on every retry; the clock is the client's system clock.

Every upload-eligible completion triggers a best-effort detached upload attempt. Pending events
are also retried on the next eligible invocation; no always-running daemon is
installed. Upload workers have an eight-second network budget and individual
requests at most 1.5 seconds. Network activity never holds the command open;
committing the local record takes local disk I/O time. Acknowledged events stay
in history until rotation. Records are bound to their original API/account and
never replayed under a different account. Opaque credentials replaced with new
ones cannot recover the old account scope; those records expire locally.

`telemetry disable` purges local history. Environment opt-out stops recording
and uploading, and purges history on the next eligible command/helper. Neither
removes events already accepted by the server. Opt-out settings themselves are
persisted before the purge; re-enabling cannot recover purged records.

Unavailable collectors do not change command results. Disk failure, termination
before the local commit and retention eviction can still lose events; these are
product signals, not audit records. On Windows, files are flushed but directory
fsync is unavailable through Node, so power-loss durability of renames depends
on the filesystem. Clients require connectivity only to DreamLake; a local queue
does not guarantee regional reachability.

## HTTP failure context (CLI 0.104.5+)

Failed commands using the shared CLI HTTP transports can include
`last_http_status` and `last_http_error_code`. Only integer statuses 400–599
and bounded machine codes are collected. These are the last observed HTTP
failure, which may have been handled internally; they are not proof of the
command's final cause. Successful commands omit these fields. Direct requests
to the configured API also record HTTP failure status without reading the body.
Session requests can include recognized terminal codes. Nonzero exits carry a
bounded operation code and outcome, including SSH relay failures, timeouts,
session control failures and partial syncs. `cli_nonzero_exit` means the CLI
has no more specific classification. A refused conversation export records one of the
fixed [export codes](cli-sessions.md#optional-conversation-upload-0790); in `dl codex` and
`dl claude` the code stays in the local error history, because the provider itself succeeded. An SSH program can return its own nonzero
exit code, including 255.
No error message, response body, request ID or resource identifier is uploaded.

Memo move and metadata-transfer commands also record `operation_error_code`
and `operation_outcome` (`failed`, `blocked`, `partial`, or `uncertain`) when
classified by that command. A blocked HTTP 200 preview therefore records its
blocker without inventing an HTTP error status. These optional fields are
validated again by the collector and omitted for successful exits.

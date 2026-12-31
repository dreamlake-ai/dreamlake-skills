<!-- generated from https://docs.dreamlake.ai/agents/dreambot-local-agents.md at 0.1.461 c5da7f6bc; do not edit -->

# Call DreamBot from Claude Code, Codex and agy

`dreambot -p` runs one request through your own DreamBot and prints a result that
another program can read. A local coding agent, such as Claude Code, Codex or agy,
can use it to give DreamBot work that needs your DreamLake account: a task that uses
your DreamBot tools, or a lookup that only reads DreamLake. The coding agent keeps
the code and the repository. DreamBot works under your DreamLake login and your
DreamBot settings, not under the agent's credentials.

It is the same `dreambot` terminal, run without its screen. It signs in with your
DreamLake CLI login and never asks for a password or a key.

## Before you start

- Check `dl plugin info dreambot` with CLI 0.225.0 or later. For a fresh
  installation use `dl install --plugin dreambot` and update it separately
  with `dl plugin update dreambot`. You can run `dreambot` or `dl dreambot`.
  Keep an existing external `dreambot` with its original updater.
- Sign in with the DreamLake CLI, version 0.140.0 or newer: `dl login --env prod`.
  `dreambot -p` uses the CLI's active profile, or the profile named with
  `--profile NAME`. It never prompts: without a usable login it returns
  `signin_required`, and `error.action` gives the one command that fixes it.
  `DREAMLAKE_API_KEY` is ignored.
- Open `dreambot` once in a terminal. Permission decisions and report settings
  are made there, never through `dreambot -p`.
- Check the installed version: `dreambot --version` must be 0.1.0 or newer, and
  `dreambot -p --help` prints the `dreambot -p` usage.

## Run a task

```sh
dreambot -p "Summarize the open review comments on my memo 'Q3 plan' and list who is waiting on me."
```

The request is sent verbatim as one message to a new private DreamBot session.
No slash command or keyword in it has a special meaning. Use `-` to read the
request from standard input. A request is at most 8,000 characters.

By default, `dreambot -p` waits up to 300 seconds for the answer. Set the limit
with `--timeout SEC` (at most 1,800). `--timeout 0` sends the request and returns
at once. Stopping the process (Ctrl+C) stops only the wait. The task keeps running.

The output is one JSON line on standard output:

```json
{"type":"result","subtype":"success","is_error":false,"result":"Two comments wait for you…","session_id":"0123456789abcdef01231001","duration_ms":8120,"num_turns":1,"usage":{"input_tokens":5210,"output_tokens":340},"version":1,"task":"0123456789abcdef01231001:0123456789abcdef01231002","message_id":"0123456789abcdef01231002","pinned":{"permission_mode":"auto"},"status":"completed","text":"Two comments wait for you…","sources":[],"approvals":[],"run":{"model":"MODEL_ID"},"mode":"task","request_id":"0123456789abcdef01231003"}
```

The first fields follow the result envelope of `claude -p --output-format json`.
They are listed in [Output](#output). `--output-format text` prints only the
answer, and a `Sources:` list, on standard output, with a one-line status on
standard error.

To continue later, keep the result and take `session_id` and `task` from it,
for example with `jq`:

```bash
out=$(dreambot -p "Summarize the open review comments on my memo 'Q3 plan'.")
session_id=$(jq -er .session_id <<<"$out")
task=$(jq -er .task <<<"$out")
```

`jq -e` fails when the field is missing, for example when sign-in failed before
a session existed. Run the commands below only after it succeeded, so that none
of them is sent with an empty id.

## Continue the conversation: `-r`

Pass the `session_id` of an earlier result to `-r` (or `--resume`) to send the
next message in the same session. It works from any new process:

```sh
dreambot -p -r "$session_id" "Draft a short reply to the first comment."
```

DreamBot answers with the session's earlier messages, as in the terminal. The
`session_id` stays the same, and every message gets its own `task`. Only your own
`dreambot -p` sessions can be resumed, and a session keeps its kind: a task session
is not resumed with `--read-only`, nor a lookup session without it
(`delegate_purpose_mismatch`, nothing is sent).

## Wait for or stop a task

When a result is `running` (exit code 5) or `needs_approval` (exit code 4), the
request was accepted. Do not send it again: continue with its `task`.

```sh
dreambot -p --status "$task" --timeout 600
dreambot -p --cancel "$task"
```

- `--status TASK` reads that message's outcome. It waits only when you give a
  `--timeout`. It sends nothing, so its `num_turns` is 0.
- `--cancel TASK` stops a running task and reports its state.
- A task that waits for your approval of an action can't be interrupted.
  `--cancel` reports `needs_approval` with the error code
  `cancel_needs_decision`. Only the waiting action is held: anything the task
  did before it has already run. To stop the task, open `dreambot` and decline
  the action in `/approvals`. Approving it there lets the task continue.

## Permissions

Each task runs under a permission mode that is pinned on its message when it is
sent. Every retry, approval and resume of that message keeps the same mode.
`dreambot -p` never uses or changes your saved DreamBot permission mode. The
pinned mode also decides the hosted MCP server's
[business writes](docs-agents-assistant-connections.md#dreamlake-mcp-business-writes)
that a task runs.

```sh
dreambot -p --permission-mode manual "Rename my memo 'Q3 plan' to 'Q3 plan (draft)'."
dreambot -p --dangerously-skip-permissions "Add a todo 'Review Q3 plan' to my memo 'Weekly'."
```

| Flag | Effect |
| --- | --- |
| `--permission-mode auto` (default) | DreamLake decides each call, as in **Auto** in the terminal. |
| `--permission-mode manual` | Every action waits for your approval in `dreambot` → `/approvals`. |
| `--permission-mode bypass`, or `--dangerously-skip-permissions` | Skips only DreamBot's optional approval card. |

Bypass does not skip shared Ask rules, approvals that are always required,
approvals of an exact call, grants, or access checks. Calls that need one of
those still wait for you: the result is `needs_approval`, with references in
`approvals`.

## Ask for a change

Name the exact target and the end state you want, for example "Make the memo
'Q3 plan' in project ml-ops private." DreamBot may then use one of the hosted
MCP server's [business writes](docs-agents-assistant-connections.md#dreamlake-mcp-business-writes)
under the task's pinned mode.

- If DreamBot reports that its grant lacks write access, check DreamBot's
  access to your DreamLake data in
  [Settings → Connections](docs-agents-assistant-connections.md#settings). A refusal can
  also mean your own role on the target isn't enough, or the call waits for your
  approval in `dreambot` → `/approvals`. A higher `--permission-mode` adds
  neither a grant nor a role.
- Only a `completed` receipt confirms that a write ran. A `staged` receipt
  records an action that still waits for review, and an unconfirmed write is
  reported as such. A task that ends doesn't by itself confirm any write.
- Follow a task that's still running or waiting with
  `dreambot -p --status TASK`. Don't send the request again with a new
  `--request-id`, because that starts new work and can repeat the change. After
  an unconfirmed write, check the target with a `--read-only` lookup before
  asking again.

## Model and effort

```sh
dreambot -p --model MODEL_ID --effort high "Review the risks listed in my memo 'Launch'."
```

`--model` takes a model from your DreamBot catalog (`/model list` in the
terminal), and `--effort` a level that model accepts. Without them, the task uses
your usual model and effort choices. An `--effort` alone also pins the model in
effect when the task is sent. The `pinned` field shows what was pinned; `run`
shows what the run used once it replied.

## Read-only lookups

```sh
dreambot -p --read-only "Which of my memos mention the vendor contract renewal?"
```

`--read-only` creates a lookup session. DreamBot only reads DreamLake there, under
your saved DreamLake permission mode. It never reaches the hosted MCP server's
business writes. It takes no `--permission-mode` or
`--dangerously-skip-permissions`. `sources` lists the memos the answer read, with
their `https://dreamlake.ai` links.

## Retry safely

Give a request its own key with `--request-id KEY`. A retry with the same key
returns the existing session and message instead of starting the work again.
Without a key, `dreambot -p` makes one and reports it as `request_id`.

```sh
dreambot -p --request-id weekly-summary-2026-12-17 "Summarize this week's memo changes."
```

### Recover from `outcome_unknown`

> **Not released yet.** The error code `outcome_unknown` comes with the next
> `dreambot` version.

`outcome_unknown` means `dreambot -p` could not confirm whether the request was
accepted. The work may already be running, so don't send it as a new request.

- **The result has a `task`:** read its outcome with
  `dreambot -p --status TASK`. This sends nothing.
- **The result has no `task`:** run the same command again under the same
  DreamLake login and profile, with the same request text and options, and pass
  the result's `request_id` as `--request-id`. If the request was accepted, this
  returns its existing session and message.

With a released version, choose a `--request-id` yourself before the first
attempt of any request that you might need to retry.

## Report a finished task to Slack

A coding agent can ask DreamBot to post a short, structured completion report to
Slack for you. Ask for this only when the user wants it. The report is posted
by the DreamBot Slack app, under rules that you set.

```sh
dreambot -p --report report.json --request-id ship-notes-2026-12-17
```

`report.json`:

```json
{
  "version": 1,
  "destination": { "channel": "#eng-updates" },
  "title": "Search filters merged",
  "status": "done",
  "facts": ["Filters by owner and date", "Old saved searches still open"],
  "links": [{ "label": "Pull request", "url": "https://github.com/example/app/pull/42" }],
  "tests": { "status": "passed", "summary": "212 passed", "required": true }
}
```

- **Destination.** `channel` is `"#name"`, a channel id (`C…` or `G…`), a channel
  link copied from Slack, or `"dm"` for your own DM with DreamBot. A `#name` must
  match exactly one channel that DreamBot can see. Add `"workspace": "T…"` only
  when your DreamLake account is linked to more than one Slack workspace. You and
  DreamBot must both be members of the channel. To add DreamBot, run
  `/invite @DreamBot` in the channel.
- **Text.** DreamLake writes the message in one fixed layout: a header that
  mentions you, the title, the status, one bullet per fact, the tests line, the
  links, and a signature line. Everything is literal text. A `@here` or a user
  mention in a fact is shown and never notifies anyone. Links must be `https`.
- **Tests.** With `"required": true`, the report is refused unless
  `tests.status` is `passed` (`report_tests_not_passed`). Without it, the tests
  line is shown as given, or left out.

### Approval and settings

Your report setting decides what happens to a report. You change it only in the
`dreambot` terminal:

| Setting | What happens |
| --- | --- |
| **Manual** (default) | A new report is sent at once, without a separate report approval. |
| **Auto** | Reports to the channels in your Auto list are sent at once. A report to any other channel waits up to 24 hours. Approve or cancel it in `/reports`, which shows the exact text and channel. |
| **Disabled** | Nothing is sent, and waiting reports can't be approved. |

DreamLake still checks your Slack identity, that you and DreamBot are in the
channel, and that you can write there. Your DreamBot permission mode and other
approvals still apply to the call that submits the report. Switching a setting
never sends a report that is already waiting, and rerunning the same command
doesn't either: approve it in `/reports`.

```text
/reports                        reports waiting for you, with their text
/reports approve ID             send one, after confirming in the picker
/reports cancel ID              cancel one
/reports settings               the setting, the Auto list and your Slack workspaces
/reports mode manual            or disabled, or auto
/reports auto add C0123ABCD     add a channel (and a T… workspace, if you have several)
```

Approvals and setting changes work only in an interactive terminal. `dreambot -p`
can submit reports, but it never approves one or changes the setting, and task
flags such as `--dangerously-skip-permissions` don't apply to reports.

### Idempotency and receipts

`--request-id` is required for a report and becomes its id. DreamLake keeps a
report for 30 days after it was first submitted. Within that time, running the
same command again reads the report's current state and never posts it twice,
and the same id with a different text or destination is refused
(`report_id_reused`). After 30 days the id is forgotten, and the same command
submits a new report. The channel is resolved once, when the report is first
stored.

| `status` | Exit | Meaning |
| --- | --- | --- |
| `completed` | 0 | Sent. `report.permalink` links to the message, when Slack returned one. |
| `needs_approval` | 4 | Waiting for you in `/reports` (Auto, channel not listed). Rerun the same command afterwards for the receipt. |
| `running` | 5 | Being sent. Rerun the same command. |
| `uncertain` | 7 | Slack did not confirm the post. It may or may not be in the channel. DreamLake never sends it again on its own. Check the channel. To post it anyway, submit it with a new `--request-id`. |
| `failed` | 3 | Refused, expired or rejected by Slack, with the reason in `error.code`. |
| `cancelled` | 6 | You cancelled it. |

## Output

| Field | Value |
| --- | --- |
| `type` | `"result"` |
| `subtype` | `"success"`, `"running"`, `"needs_approval"`, or `"error_during_execution"` |
| `is_error` | `false` for `completed`, `running` and `needs_approval`; `true` for `failed`, `error`, `cancelled` and `uncertain` |
| `result` | The answer (or a sent report's permalink); otherwise `error.message` |
| `session_id` | The session, for `-r` |
| `duration_ms` | This process's own wall time |
| `num_turns` | Messages this call sent: 1 for a request, 0 for `--status`, `--cancel` and `--report` |
| `usage`, `modelUsage` | Input and output tokens of the run, only when DreamBot reported them |
| `status` | `completed`, `needs_approval`, `running`, `failed`, `cancelled`, `error`, or `uncertain` (reports only) |
| `task` | `SESSION:MESSAGE`, for `--status` and `--cancel` |
| `mode` | `task` or `read_only` |
| `pinned`, `run` | The pinned options, and the model and effort the run used |
| `text`, `sources`, `approvals` | The answer, the memos it read, and the approvals waiting for you |
| `error` | `{code, message, action}`. `action` is the next step for you. |
| `report` | Reports only: the receipt, including `state`, `channel`, `ts` and `permalink` |

There is no cost field: DreamBot does not report a price for a run.

Exit codes: 0 completed, 1 error (sign-in or connection), 2 invalid arguments,
3 failed, 4 needs approval, 5 still running, 6 cancelled, 7 uncertain.

## Limits

- Requests: 8,000 characters. Waiting: up to 1,800 seconds per call.
- Reports: a title of 120 characters, up to 12 facts of 300 characters, up to
  8 `https` links, a tests summary of 200 characters, and 20 Auto channels.
  `/reports` lists the 20 newest reports waiting for approval.
- A permission action can't be approved from a link yet. Use `dreambot` →
  `/approvals`.
- After an `uncertain` post, DreamBot can't check the channel for you. Check it
  in Slack.
- `delegate_tasks_unsupported` or `report_unsupported` means the DreamBot or
  DreamLake service you reached does not accept that request. Nothing was sent.

Related: [Assistant connections for agents](docs-agents-assistant-connections.md),
[Choose an agent model](https://docs.dreamlake.ai/agents/models) and
[Your own settings](docs-agents-resource-tools.md#your-own-settings).

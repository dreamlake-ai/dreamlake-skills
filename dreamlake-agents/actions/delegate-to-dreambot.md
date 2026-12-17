# Delegate to the user's DreamBot from a local coding agent

**Unreleased preview.** `dreambot -p` is still under review. Released
`dreambot` installs do not have it yet. Use this action only when the
capability check below passes, and tell the user it is a preview.

Claude Code, Codex and agy can hand the user's own DreamBot one task, or one
read-only DreamLake lookup, with `dreambot -p`. DreamBot works under the user's
DreamLake login and DreamBot settings. You keep the code and the repository.
Flags, statuses, exit codes and limits are on
[Call DreamBot from Claude Code, Codex and agy](https://docs.dreamlake.ai/agents/dreambot-local-agents).
Read that page; this action does not restate it.

Use it when the user asks you to get something done through their DreamBot or
their DreamLake account, for example their memos, todos or connected apps.
Do not use it for work you can do yourself in the repository, and never to get
around a refusal from another interface.

## 1. Check the capability

```bash
command -v dreambot && dreambot -p --help
```

If either fails, or the help has no `dreambot -p` usage, stop. Tell the user
that delegating to DreamBot is an unreleased preview that their installed
`dreambot` does not have. Do not call DreamBot's or DreamLake's HTTP routes
yourself instead.

Run `dreambot -p` as an ordinary shell command: Claude Code's Bash tool,
Codex's shell, or agy's terminal. It needs network access and the user's
DreamLake CLI login. If your sandbox blocks either, ask the user to allow the
command. Never copy or pass tokens yourself.

## 2. Send one request

1. Write the request as one self-contained message in the user's terms. It is
   sent verbatim. Put no secrets, tokens or credentials in it.
2. Choose its kind:
   - A question that only reads DreamLake: add `--read-only`.
   - Anything that acts: the default task.
3. Pick a `--request-id` for this one logical request, and reuse it if you have
   to retry the same request. It makes the retry safe.
4. Add options only on request:
   - `--permission-mode manual` when the user wants to approve every action.
   - `--dangerously-skip-permissions` only when the user explicitly asks for
     it in this conversation. Never add it to get past `needs_approval`.
   - `--model` and `--effort` only when the user names them.
5. Keep `--timeout` below your own command time limit. Claude Code's Bash
   tool, for example, stops a command after a few minutes unless you raise its
   limit. When the wait ends first, the task keeps running; continue it as in
   step 3.

```bash
dreambot -p --request-id <key> "<the request>"
dreambot -p --read-only --request-id <key> "<the question>"
```

Then read the one JSON line on stdout ([Output](https://docs.dreamlake.ai/agents/dreambot-local-agents#output)).

## 3. Act on the result

Decide by `status` (or the exit code), never by parsing `result` text:

| `status` | Do |
| --- | --- |
| `completed` | Use `text`. Cite `sources` by title and link. Keep `session_id` for a follow-up. |
| `running` | Accepted, not a failure. Do not send it again. Continue with `dreambot -p --status <task> --timeout <sec>`, or tell the user it is still running and give them `task`. |
| `needs_approval` | Accepted, waiting for the user. Tell them to open `dreambot` and decide it in `/approvals`. After they say they are done, run `--status <task>`. You can never approve it. |
| `failed`, `cancelled` | Report `error.message` and `error.action`. Do not retry with other flags to get around it. |
| `error` | Report it. When `error.action` says to rerun with the same `--request-id`, do that once. |

Follow-up in the same conversation: `dreambot -p -r <session_id> "<next message>"`.
Use `--read-only` again only if the first request had it.

Cancel only when the user asks: `dreambot -p --cancel <task>`. When the result is
`cancel_needs_decision`, the task waits for approval and could not be stopped.
Tell the user to decline it in `dreambot` → `/approvals`.

## 4. Report to Slack, only when asked

Post a completion report only when the user asks for one in this
conversation, to the channel they name. Never decide on your own to report.
The fields and rules are in
[Report a finished task to Slack](https://docs.dreamlake.ai/agents/dreambot-local-agents#report-a-finished-task-to-slack).

1. Write the report JSON to a temporary file. Use short single-line facts you
   verified, and only `https` links. Include nothing private: no tokens,
   internal hostnames, credentials or personal data.
2. Add `tests` only with a real result. Set `"required": true` when the user
   wants the report to go out only if the tests passed. DreamLake then refuses
   anything else.
3. Submit it with a `--request-id` that names this report, then delete the
   temporary file:

   ```bash
   dreambot -p --report "$tmp/report.json" --request-id <report-key>
   ```

4. Act on the receipt ([Idempotency and receipts](https://docs.dreamlake.ai/agents/dreambot-local-agents#idempotency-and-receipts)):
   - `completed`: give the user `report.permalink`.
   - `needs_approval`: the user approves the exact text in `dreambot` →
     `/reports`. Afterwards rerun the same command for the receipt. Approval,
     the Manual/Auto/Disabled setting and the Auto channel list are the user's
     decisions in that terminal. Do not try to change them.
   - `uncertain`: Slack did not confirm the post. Never submit it again on
     your own. Ask the user to check the channel. A new `--request-id` posts
     it again only if the user asks.
   - `failed`: report `error.code` and `error.action`, for example inviting
     DreamBot to the channel. Fix the file and use a new `--request-id` only
     when the user wants the report sent anyway.

## Privacy

Answers can contain the user's private DreamLake content. Show them to the
user only. Do not paste them into shared channels, commits or public pages
unless the user asks.

# Delegate to the user's DreamBot from a local coding agent

Claude Code, Codex and agy can hand the user's own DreamBot one task, or one
read-only DreamLake lookup, with `dreambot -p`. DreamBot works under the user's
DreamLake login and DreamBot settings. You keep the code and the repository.
The installed `dreambot -p --help` is the authority for flags, statuses and
exit codes. The docs page
[Call DreamBot from Claude Code, Codex and agy](https://docs.dreamlake.ai/agents/dreambot-local-agents)
explains them. If that page is not reachable, use the help and the templates
below.

Use it when the user asks you to get something done through their DreamBot or
their DreamLake account, for example their memos, todos or connected apps.
Do not use it for work you can do yourself in the repository, and never to get
around a refusal from another interface.

## 1. Check the capability

```bash
command -v dreambot && dreambot -p --help
```

If either fails, check `dl plugin info dreambot --json` and the
[installation prerequisites](../reference/docs-agents-dreambot-local-agents.md#before-you-start).
Check for a PATH conflict before adding a second copy. Preserve an
external installation. Only when the user has requested installation or
an update, use the setup action of `dreamlake-cli` and recheck the actual
executable. For a missing capability report the gap. Never substitute
an undocumented HTTP call, enroll a machine or enable history collection.

Run `dreambot -p` as an ordinary shell command: Claude Code's Bash tool,
Codex's shell, or agy's terminal. It needs network access and the user's
DreamLake CLI login. If your sandbox blocks either, ask the user to allow the
command. Never copy or pass tokens yourself.

## 2. Send one request

1. Write the request as one self-contained message in the user's terms. It is
   sent verbatim. Put no secrets, tokens or credentials in it.
2. Choose its kind:
   - A question that only reads DreamLake: add `--read-only`.
   - Anything that acts: the default task. For a change to DreamLake data,
     follow [Change DreamLake data](#change-dreamlake-data) as well.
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
out=$(dreambot -p --request-id "<key>" --timeout 240 "<the request>")
out=$(dreambot -p --read-only --request-id "<key>" --timeout 240 "<the question>")
# options, only when asked: --permission-mode manual | --dangerously-skip-permissions,
#                            --model MODEL_ID --effort LEVEL
session_id=$(jq -er .session_id <<<"$out")
task=$(jq -er .task <<<"$out")
jq -r '.status, .result, .error.action // empty' <<<"$out"
```

stdout is one JSON line. Read `status`, `result` (`text` on success),
`session_id`, `task`, `sources`, `approvals` and `error` (`code`, `message`,
`action`). `jq -e` fails when a field is missing, for example when sign-in
failed before any session existed. Never run a follow-up with an empty id.

## 3. Act on the result

Decide by `status` (or the exit code), never by parsing `result` text:

| `status` | Do |
| --- | --- |
| `completed` | Use `text`. Cite `sources` by title and link. Keep `session_id` for a follow-up. |
| `running` | Accepted, not a failure. Do not send it again. Continue with `dreambot -p --status <task> --timeout <sec>`, or tell the user it is still running and give them `task`. |
| `needs_approval` | Accepted, waiting for the user. Tell them to open `dreambot` and decide it in `/approvals`. After they say they are done, run `--status <task>`. You can never approve it. |
| `failed`, `cancelled` | Report `error.message` and `error.action`. Do not retry with other flags to get around it. |
| `error` | Report it. When `error.action` says to rerun with the same `--request-id`, do that once. `signin_required`: give the user `error.action`; never sign in for them. `delegate_tasks_unsupported` or `report_unsupported`: the service did not accept it and nothing was sent; do not retry. |

```bash
dreambot -p -r "$session_id" "<next message>"     # follow-up; add --read-only only if the first had it
dreambot -p --status "$task" --timeout 240         # wait for a running or approved task
dreambot -p --cancel "$task"                       # only when the user asks
```

When `--cancel` answers with `error.code` `cancel_needs_decision`, the task is
waiting for approval of one action and could not be stopped. Only that action
is held; what the task did before it has already run. Tell the user to decline
it in `dreambot` → `/approvals`.

## Change DreamLake data

Use this when the user asked for one specific change in DreamLake, for example
a memo's visibility, a project's access or a workflow run.

1. Send it as a task. Never add `--read-only`, because a lookup cannot change
   anything.
2. Name the exact target and the end state in the message. Give the namespace,
   the project when there is one, the resource by name or ID, and the change
   the user wants. When the user did not say which one, ask them before you
   send.
3. Ask DreamBot to say for each change whether DreamLake confirmed it or only
   staged it, with its receipt.
4. Keep the default permission mode unless the user chose another. See
   [Permissions](../reference/docs-agents-dreambot-local-agents.md#permissions).

Act on the result:

- **Confirmed.** Report the change as done, with what DreamBot said changed.
- **Staged or not confirmed.** Report exactly that. Do not call it done.
- **`needs_approval`.** The user approves the exact call in `dreambot` →
  `/approvals`. Some changes always need it, whatever the mode. Never resend
  with another mode or `--dangerously-skip-permissions` to avoid it.
- **DreamBot cannot use DreamLake, or may not change it.** Report the error
  and its `action`. The user decides DreamBot's DreamLake access in their own
  settings. Do not change that access or try another interface.
- **Running, timed out or uncertain.** Never send the change again as a new
  task or with a new `--request-id`. Continue with `--status`, or ask in the
  same session with `-r` whether the change is in place.

## 4. Report to Slack, only when asked

Post a completion report only when the user asks for one in this
conversation, to the channel they name. Never decide on your own to report.
The report file has this shape (`--help` and the docs page have the limits):

```json
{
  "version": 1,
  "destination": { "channel": "#channel-name" },
  "title": "One-line outcome",
  "status": "done",
  "facts": ["Short verified fact", "Another fact"],
  "links": [{ "label": "Pull request", "url": "https://example.com/pr/1" }],
  "tests": { "status": "passed", "summary": "42 passed", "required": true }
}
```

`channel` is `"#name"`, a channel id (`C…`), a copied Slack channel link, or
`"dm"` for the user's own DM with DreamBot. Add `"workspace": "T…"` only when the
result asks for it (`report_workspace_ambiguous`). `links` and `tests` are
optional.

1. Write the report JSON to a temporary file. Use short single-line facts you
   verified, and only `https` links. Include nothing private: no tokens,
   internal hostnames, credentials or personal data.
2. Add `tests` only with a real result. Set `"required": true` when the user
   wants the report to go out only if the tests passed. DreamLake then refuses
   anything else.
3. Submit it with a `--request-id` that names this report, then delete the
   temporary file:

   ```bash
   dreambot -p --report "$tmp/report.json" --request-id "<report-key>"
   ```

   Rerunning the same command reads the same report and never posts it twice
   while DreamLake keeps it (30 days from the first submission). Use the same
   key only to check on this report, never days later for a new one.

4. Act on the receipt (`status`, and `report.permalink` when sent):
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

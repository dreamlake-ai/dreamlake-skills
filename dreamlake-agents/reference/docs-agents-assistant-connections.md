<!-- generated from https://docs.dreamlake.ai/agents/assistant-connections.md at 0.1.439 a84e48379; do not edit -->

# Assistant connections for agents

The **Connections** category of your personal **Settings** holds these settings:

- who answers your Slack DMs;
- whether DreamBot may read @mention conversation history;
- whether DreamBot may use your DreamLake data;
- each connected app's access and sending;
- each app write tool's action policy.

DreamBot, the built-in agent, the CLI, MCP clients and the API all use one
**settings plan** on the server. An agent may only *narrow* your settings, and
only with your own permissions. Anything that enables, widens, grants, revokes
DreamBot's own access, connects or disconnects returns a private link. You review
that change and confirm it in the browser.

No surface returns tokens, OAuth URLs or state, account emails, or Slack user
or workspace IDs. No model can grant itself access.

## Settings

| Setting | Values | Applied by an agent | Needs your review in the browser |
| --- | --- | --- | --- |
| `slack.dm` | `dreambot`, `assistant`, `off` | `off` | `dreambot`, `assistant` |
| `slack.history` | `on`, `off` | `off`, when it comes from DreamBot's stored read grant | `on`; `off` when the history comes from your Slack connection |
| `dreamlake_data` | `on`, `off` | — | `on`, and `off` (turning it off also removes DreamBot's terminal tools) |
| `app.<connectionId>.access` | `on`, `off` | `off` | `on` |
| `app.<connectionId>.write` | `on`, `off` | `off` | `on` |
| `app.<connectionId>.tool.<tool>` | `allow`, `ask`, `disable` | a stricter policy: `allow` → `ask` → `disable` | a looser policy, including `disable` → `ask` |

Connecting or disconnecting Slack or an app, installing the Slack app, Slack
sign-in and assistant consent are not settings here. No agent or settings plan
does them. Connecting, sign-in and consent always happen on the page. You can
also disconnect your personal hosted Slack connection yourself from the
`dreambot` terminal; see [Unlink Slack from the DreamBot terminal](#unlink-slack-from-the-dreambot-terminal).
Your DreamBot permission mode, connection access and pending approvals
stay in the `dreambot` terminal; see [Your own settings](docs-agents-resource-tools.md#your-own-settings).

## Outcomes

A response has `mode` (`plan` or `apply`), `results` and `view`. `mode` (and the
older `applied` flag) only echoes what you asked for. It never means every change
happened. Each change returns `{ setting, from, to, outcome, reason?, reviewUrl? }`:

| `outcome` | Meaning |
| --- | --- |
| `would_apply` | A plan only: this narrowing change applies when you apply the plan. Nothing changed. |
| `applied` | Changed and confirmed by a fresh read. |
| `unchanged` | Already set to the value. |
| `review_required` | Not changed. Open `reviewUrl`, then review and confirm the setting yourself. |
| `conflict` | The value changed since you read it (`expected` did not match). Read again. |
| `refused` | Unknown setting, value or app, or the owning feature refused the change. |
| `unconfirmed` | The result could not be confirmed. Read again; never retry automatically. |

Review links use the stable private paths of the page and only focus a section:

| Section | Link |
| --- | --- |
| Slack, including DM chat | `/settings?open=connections#app/slack-mcp` |
| @mention conversation history | `/settings?open=connections#slack-history` |
| DreamBot access to DreamLake data | `/settings?open=connections#dreamlake-data` |
| One app account and its tool policies | `/settings?open=connections#app/<provider>/<connectionId>` |

Opening a link never starts sign-in, consent, revocation or a policy change.
Links are private to you; don't post them in shared channels.

## DreamBot and the built-in agent

| Tool | Scope | Behavior |
| --- | --- | --- |
| `dreamlake_assistant_connections` | `settings:read` (offered by default) | Read the page and each setting's direct and review values. |
| `dreamlake_assistant_connections_change` | `settings:write` (the connection's existing write opt-in) | Plan, or with `apply: true` apply, up to 10 changes. |

The change tool follows your DreamBot permission mode. In **Manual** you approve
the exact call first. Even in **Auto** or **Bypass** it never applies a change
that needs review. From Slack, the tools run only for your own verified DM or
your own @mention. In a channel @mention, the read leaves out app labels and the
Slack workspace name, because others can see the reply. `dreamlake_owner_settings`
lists these tools under `assistant_connections`.

### Calls that always need your exact approval

Some DreamBot calls wait for your approval of that exact call in every
permission mode, **Auto** and **Bypass** included: saving, updating or deleting
one of your [DreamLake memories](https://docs.dreamlake.ai/agents/memory), and typing text into a Codex or Claude Code session
(`dreamlake_session_send`, `dreamlake_sessions_broadcast`, a session start or
resume with a first prompt, and DreamBot's tmux send). A memory body with a
credential is refused before anything is recorded. Nothing written in a
message, quote or document approves these; approve them in DreamLake or with
`/approvals` in the `dreambot` terminal.

The same rules apply to tasks that a local coding agent hands DreamBot with
`dreambot -p`. See
[Call DreamBot from Claude Code, Codex and agy](docs-agents-dreambot-local-agents.md).

### DreamLake MCP business writes

DreamBot can also run the 29 named [business writes](https://docs.dreamlake.ai/mcp#business-writes) of
the hosted MCP server. Examples are memo and project settings, share links,
project grants, and workflow, pipeline and run changes. They add to DreamBot's
native tools and don't replace them. Memo content, memories, Slack and the other
native tools work as before, and DreamBot uses a native tool when one covers the
same job.

- **Where.** Your own DreamBot turns in the `dreambot` terminal, in your
  verified Slack DM with DreamBot and in `dreambot -p` tasks. Web chat keeps
  DreamLake's built-in tools and doesn't offer them. A `dreambot -p --read-only`
  lookup never reaches them.
- **As whom.** As you, the DreamBot's owner, through your existing DreamBot tool
  grant. They're offered only when that grant includes writes.
- **Permissions.** DreamLake decides each call like the matching native
  operation, under your permission mode. A `dreambot -p` task uses the mode
  pinned on it, **Auto** unless you choose another. In **Manual** you approve
  the exact call. Your own access still applies, so changing a project's
  access still needs project admin. A business write adds no permission, and
  other MCP write tools stay unavailable to DreamBot.
- **Projects.** A project operation is bound to one project and checked against
  your access to it.
- **One exact call.** An approval, and the two-minute token behind it, covers
  that tool with those arguments only.
- **Receipts.** A finished write returns `completed` with its execution
  receipt. `staged` means DreamLake recorded an action that still waits for
  review, not a finished change. A retry of the same call returns the earlier
  receipt and doesn't write twice. A write DreamLake can't confirm is reported
  as unconfirmed, never as done, and isn't run again.

### Files you attach in Slack

In your DM with DreamBot, attach a file or forward a message that has one. You can
say what to do in the same message or the next one, for example "make this an
Artifact in `team-reports`". DreamBot can read the text, or save the original file
unchanged as a new private Artifact in a namespace where you can create one. A file
without a request changes nothing; DreamBot asks what you want.

- **What you need.** DreamBot connected to your DreamLake data, and
  your Slack app connected in Settings → Connections with `slack_read_file` set to
  always allow. With **Ask** or **Off**, DreamBot reads nothing and says so.
  DreamBot reads a file only with your own Slack access.
- **Which files.** UTF-8 text files up to 10 MB that are stored in Slack: HTML,
  Markdown, SVG, React, Mermaid, code, CSV and similar. Images, PDFs, Office files,
  archives, canvases and files linked from another service can't be used.
- **Where.** Your own DM with DreamBot, not channels, group DMs or DMs with other
  people. DreamBot uses the files of your message and of its thread. A new message
  outside a thread can also mean the last files you sent in the 15 minutes before it.
- **For how long.** 24 hours after you sent the file. Then attach it again.
- **Long messages.** A message with files over 8,000 characters isn't acted on at
  all. Send it again shorter.
- **Existing Artifacts** are never changed. If the name is taken, choose another.

If DreamBot can't use a file, it says why and what to do.

### Relaying a message from Slack

In your DM with DreamBot, or with `@DreamBot` in a conversation, ask DreamBot to
pass a message to one other person, now or at a later time: for example
"tell @Bob standup moved to 10" or "at 21:50 PST remind @Bob to head home".
DreamBot decides from your request; no wording or keyword triggers a relay.

- **Who.** Mention exactly one other person in the same Slack workspace. You
  both need your Slack linked to DreamLake and both accounts must be able to use
  DreamBot; the recipient must have DreamBot answering their Slack DMs and be a
  different DreamLake account from yours. DreamBot must have your DreamLake data
  (`dreamlake_data` on).
- **What they see.** One message in their DreamBot DM, shown as relayed from
  you, in DreamBot's wording for them or your exact words if you ask. Their
  replies there go only to their own DreamBot.
- **When.** Now, or once at a time from one minute to 7 days ahead, in your
  Slack time zone unless you name another. A passed time is refused, never moved.
- **What you see.** Only private notices: delivered (Slack accepted it, not
  necessarily read), scheduled, not sent with the reason, or unconfirmed. An
  unconfirmed relay is never sent again.
- **Scheduled relays** are confirmed only after they are stored, with the time,
  zone, recipient, exact text and a **Cancel** button. Only you can cancel, and
  only before it is sent. At the time both of you are checked again; if either
  changed, nothing is sent and you're told. A relay more than 15 minutes late is
  skipped and you're told.
- **Limits.** Up to 2,000 characters, 10 relay requests an hour, 20 pending
  scheduled relays per account, one relay per Slack message.

A relay can't wait for an approval. In **Manual** DreamBot refuses it, records
nothing (no approval request appears) and tells you to switch to **Auto** to
relay from Slack. **Auto** and **Bypass** relay as described above.

### Who sends to Slack

When you ask DreamBot, on the web, in the `dreambot` terminal, through
`dreambot -p` or in Slack, to put something in Slack, it chooses the sender from
what you're asking for:

| You ask for | Sent as |
|---|---|
| Something for yourself ("send the result to my Slack"), a task result, an update in a channel | **DreamBot**, as a "DreamBot report for @you" in your DM with DreamBot or in a channel you and DreamBot are both in |
| A message to another person | **DreamBot**, by [relay from Slack](#relaying-a-message-from-slack): mention that person to your DreamBot in Slack |
| Speaking as yourself ("reply to Alice for me", "send it as me") | **Your own Slack account**, through your connected Slack app and its own approval rules |

A DreamBot post uses the same report rules as `dreambot -p --report` (see
[Report a finished task to Slack](docs-agents-dreambot-local-agents.md#report-a-finished-task-to-slack)):
your report setting alone decides delivery. Under **Manual** (the default) the
post is sent at once, without a separate report approval. Under **Auto** it is
sent at once only to the destinations on your Auto list. Any other destination
waits until you run `/reports approve <id>` in the `dreambot` terminal. Under
**Disabled** nothing is sent. Your DreamBot permission mode still applies
to the call itself, and on the web the tool needs **Full access** with app
writes allowed. DreamBot tells you the outcome, the report id and the next step.
It doesn't say a post was sent unless Slack confirmed it.

DreamBot never falls back to another sender. If its own post can't be sent
(Slack not linked, DreamBot not in the channel, waiting for approval, refused or
failed), it tells you why and stops. Within one request it won't switch between
DreamBot and your own account. Ask again if you want the other sender. Reactions,
canvas and list edits aren't messages, so they don't affect this.

A Slack copy of a reminder for later can be scheduled only from your own
account, and only after you agree to that. DreamBot has no scheduled post of its
own, and it never posts now in place of a later reminder.

### Choosing who answers Slack DMs

`dreamlake_slack_dm_set` is an existing, separate tool. It sets
who answers your Slack DMs to `dreambot`, `assistant` or `off`. It is offered only
when the DreamBot connection has your write opt-in, and it follows your
permission mode. The settings plan above is narrower: there, `slack.dm` →
`dreambot` or `assistant` returns `review_required`. Both are authorized ways
to change routing. Routing chooses who answers; it grants no access to Slack
history or DreamLake data. Those stay separate consents that need review.

Ask, for example, "stop DreamBot answering my Slack DMs" or "把 Gmail 发送改成每次询问".
The agent reads, plans, applies the narrowing part, and gives you the
review link for the rest.

### Mention DreamBot in a DM with another person

**Not available yet.** This describes planned behavior; until it's turned on, an
`@DreamBot` in a direct message between two people gets no answer.

In your Slack DM with one other person, either of you can write `@DreamBot` to
ask your own DreamBot. For example, in a DM between Alice and Bob, Alice's
mention reaches only Alice's DreamBot, with Alice's access and permission mode.

- **The answer.** One reply in the thread under your message, or in its existing
  thread. Slack shows it under your name, because the DreamBot app isn't in that
  DM. It starts with "DreamBot answer" and ends with
  `sent by <your namespace>'s DreamBot.` You aren't asked to confirm it. What
  DreamBot does along the way still follows its own permissions.
- **Who reads it.** The other person sees it too. DreamBot may use the thread, or
  a few messages before a new mention, if you allowed it to read Slack as you.
- **What you need.** Slack linked to DreamLake with DreamBot answering your DMs,
  and a Slack connection of yours that can send. If any is missing, or sending
  Slack messages is disabled, nothing is posted.
- **Other messages.** Without an explicit `@DreamBot`, messages between you two
  are ignored and not stored. Relays aren't available in these DMs.

### DreamBot model and reasoning effort from Slack

In the Slack workspace where you linked DreamBot, `/dreambot` opens your DreamBot
settings: **Model**, **Reasoning effort** (only the levels that model supports,
or inherit), **Apply to** and **Reset**. Only you see it. They are the same
choices as `/model` in the DreamBot terminal.

You don't need to remember model names. Type `/dreambot`, press Enter and pick
from the lists. If a typed name or level can't be used, nothing changes and the
private reply has a **Choose from a list** button.

| Apply to | Effect |
| --- | --- |
| Only me in this channel / Only me in this DM | Your own DreamBot conversation in this channel (all its threads) or your DM with DreamBot. Nobody else's DreamBot changes. |
| My default (all my Slack chats and the CLI) | Your default everywhere you use DreamBot. |

| Command | Does |
| --- | --- |
| `/dreambot` | Open settings. `/dreambot models`, `/dreambot model` and `/dreambot effort` do the same. |
| `/dreambot model fable-5.2` | Use that model here. A short name works when it matches exactly one model. `model default` clears it. |
| `/dreambot effort medium` | Use that reasoning effort for the model here. `effort default` clears it. |
| `/dreambot status` | Show the model and effort your next message uses, and where each comes from. |
| `/dreambot reset` | Clear the model and every effort saved for this conversation. |
| `/dreambot default model opus` | The same commands with `default` change your default for all Slack chats and the CLI, for example `default effort high` or `default reset`. |

In a channel or your DM with DreamBot, a command without `default` changes only
this conversation. `here` says the same explicitly, as in `/dreambot model opus here`.
In a DM with another person, only your default can change. There, `model` and
`effort` go to your default and the reply says so. `reset` there needs
`/dreambot default reset`.

The **DreamBot Settings** message shortcut opens the same window. Messages are
never settings commands: anything you write to DreamBot, in your DM or with
`@DreamBot`, is an ordinary request it answers. Every settings reply is visible
only to you. `/dreambot permissions` shows links to your DreamBot permission
settings; if you ask DreamBot for them in your own words, it sends you the same
links privately. Higher effort thinks longer: it is slower and uses more tokens,
so it costs more.

### Unlink Slack from the DreamBot terminal

Current `dreambot` terminal builds can unlink your own personal hosted Slack
connection. Run `/slack help` to see the commands.

| Command | What it does |
| --- | --- |
| `/slack disconnect [ID or account]` | Unlinks your personal hosted Slack connection, the same as the page's **Disconnect** for a hosted connection. |
| `/slack reset [ID or account]` | Turns off who answers your Slack DMs, @mention history, and that connection's access and sending, then unlinks it, so you can authorize again from scratch. |
| `/slack revoke` | Only stops DreamBot using your Slack (its delegation). Your Slack link stays. |

Both `disconnect` and `reset` run with your own DreamLake login, in your personal
namespace. They show the exact plan and change nothing until you type its code
on that terminal, for example `reset 3fa91c`. This applies in every permission
mode, Bypass included, and nothing changes in a pipe. The settings use the
narrowing-only settings plan above. The terminal stops while DreamLake Sources or
an active delegation use the connection, and it never retries a result it
can't confirm.

Neither command starts Slack sign-in or OAuth consent, revokes the authorization
at Slack itself, removes a separate native Slack link, or removes the DreamBot app
from your Slack workspace. Your other apps and DreamBot's access to your DreamLake
data are kept too. After unlinking, authorize again yourself on the page. Keep in
mind:

- Setting Slack DMs to `off` is a saved choice, so DMs stay off after you link
  again. Choose DreamBot on the page to turn them back on.
- When @mention history comes from your Slack connection, turning it off needs
  your review on the page.
- Send policies belong to the removed connection. A new connection starts with
  DreamLake's default, so review its tool policies again.
- A separate native Slack link through the DreamBot app, used for sending, has
  its own review on the page, from its section link. The terminal never removes it.

DreamBot 0.4.29 and later can ask for this when you request it in your own DreamBot session,
with `dreambot_slack_disconnect_request` and `dreambot_slack_reset_request`.
These tools take no arguments and change nothing. They only ask the terminal to
open its own confirmation in your private foreground session. They are not
offered in Slack, schedules or other sessions. The disconnect and every change
still happen only after you type the code. If no prompt opens, run
`/slack disconnect` or `/slack reset` yourself. The Assistant connections
settings API, `dl apps set` and MCP still cannot disconnect an account.

## CLI

`dl apps status`, `dl apps set` and `dl apps review` need CLI 0.181.0 or later.
Run `dl self-update` if `dl apps set --help` is missing.

```bash
dl apps status --json                  # read the settings
dl apps set slack.history off          # plan only
dl apps set slack.history off --apply  # apply a narrowing change
connection_id=REPLACE_WITH_APP_ID     # an apps.connections[].id from dl apps status --json
dl apps set slack.dm off "app.${connection_id}.tool.slack_send_message" ask --apply --json
dl apps review slack-history           # print the private review link
```

`set` takes up to ten distinct setting and value pairs and sends the value it
read as `expected`. `review` takes `slack`, `slack-history`, `dreamlake-data`, or
`app` followed by a connection ID.

`dl apps set` exits with 0 when every change applied or was unchanged. It exits
with 3 when a change needs review, and with 1 on refusal, conflict or an
unconfirmed result. See the [CLI app reference](https://cli.dreamlake.ai/apps).

## MCP

The [hosted MCP server](https://docs.dreamlake.ai/mcp) (`mcp.dreamlake.ai`) and the
[local stdio MCP adapter](https://docs.dreamlake.ai/lakeshore/agents/mcp) both have two tools:

- `assistant_connections_get` reads the same view (read-only).
- `assistant_connections_change` takes `{ changes, confirm? }`. Without
  `confirm: true` it only plans. With it, it applies.

These are settings tools only. Neither server can search, read or send your Gmail or
Slack messages, confirm a prepared app action or read its receipt. For that, ask
DreamBot or the built-in agent, or use [`dl apps`](https://cli.dreamlake.ai/apps);
the [action receipt](https://docs.dreamlake.ai/agents/apps#receipts-revocation-and-recovery) says whether a
message was sent. You can read it yourself with `dl apps list` and
`dl apps receipt <action-id>`. An app shown as active here can still have an expired
sign-in, and it doesn't show that a message was sent. To restore access, sending or
the sign-in, open the `reviewUrl` from the result.

Both use your own DreamLake login. A DreamBot connection doesn't get them;
DreamBot uses the built-in tools above. After an uncertain apply, the result is
`reconcile-required` with `automaticRetry: false`: read again, and never retry
automatically.

## API

Use these routes with your own DreamLake login. Requests from a DreamBot
delegated token, service account (`dlsa_`) or agent-marked request return
`403 delegation_human_required`. Those agents use the built-in tools, so your
permission mode applies.

```http
GET  /agent/assistant-connections
POST /agent/assistant-connections/changes
     { "changes": [ { "setting": "app.<id>.write", "value": "off", "expected": "on" } ], "apply": true }
```

Responses are `Cache-Control: private, no-store`. The view lists at most 50
apps and 40 write tools per app, so 2103 settings at most. A list that was cut is
flagged with `apps.truncated` or a connection's `toolsTruncated`. A plan, or a
batch that changes nothing, reads your settings once. A batch holds 1–10 distinct
settings. Without `"apply": true` it is a plan only. The existing page routes
`PUT /agent/apps/<namespace>/connections/<id>/grant` and `…/tool-policy` also
refuse delegated and agent-marked requests.

## Safe recipe

1. Read the settings with `dreamlake_assistant_connections`, `assistant_connections_get`
   or `GET /agent/assistant-connections`.
2. Find the requested setting in `settings[]`. If the value is in `direct`, send
   the change with `expected` set to the value you read. Send a plan first if you
   want to show the user what will change.
3. Apply it. Report the `outcome` of each change, not `mode` or `applied`, and use
   `view` for the read-back.
4. For `review_required`, give the user the `reviewUrl` and the exact setting and
   value, for example "turn on **Send** for Gmail". Don't claim it changed. After
   they confirm, read the settings again.
5. On `conflict` or `unconfirmed`, read again before you decide anything. Never
   retry automatically.

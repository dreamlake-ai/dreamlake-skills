# Read or change Assistant connections

Assistant connections decide what the built-in agent and DreamBot may reach:
who answers DMs to the DreamBot Slack app, whether DreamBot may read the
conversation where it is @mentioned, whether it may use the owner's DreamLake
data, and each app's agent access and per-tool policy. They belong to the
signed-in person's personal namespace. An agent may read them and make
reductions the owner asked for. It never widens access: the owner approves
that in the web app. Settings, values and outcomes are defined in
[Assistant connections for agents](../reference/docs-agents-assistant-connections.md#settings);
the CLI commands are in
[agent apps](../reference/cli-apps.md#assistant-connections-settings).

## Pick the interface

Use the one the current session offers; all of them read the same view and
send changes to the same server plan, which applies only reductions.

| Where you run | Read | Plan, then apply |
| --- | --- | --- |
| Terminal with `dl` | `dl apps status` | `dl apps set <setting> <value> …`, then the same with `--apply` |
| Built-in agent (DreamLake Assistant, DreamBot) | `dreamlake_assistant_connections` | `dreamlake_assistant_connections_change`, then the same changes with `apply: true` |
| DreamLake MCP server (hosted or local) | `assistant_connections_get` | `assistant_connections_change`, then the same changes with `confirm: true` |

Never mix interfaces to get around an answer: a refusal or a review result
from one is final for the others too.

If `dl apps set --help` fails, the installed CLI predates these commands:
update it through the setup action of `dreamlake-cli`. If `dl apps status`
says the server does not offer Assistant connections, or no interface is
available, give the user the page instead: the link the CLI printed, or
`https://dreamlake.ai/settings?open=connections` (on another environment, the
same path on that environment's web origin). Do not call HTTP routes yourself.

To search, read or send in a connected app, or to explain an action that failed,
use [Connected apps](connected-apps.md). The MCP tools above only read and change
settings.

## Read

Read first and report in the user's terms: who answers Slack DMs, history on or
off, DreamLake data on or off, each app's access, sends and tool policies. A
section shown only as `unavailable` or `unreadable` is unknown, not off; say so.
The setting names and their direct and review values come from the read.

## Change

1. Confirm what the user wants changed and map it to settings from the read.
   When the CLI is given `--namespace`, it must be the user's personal
   namespace; a refusal there means nothing changed.
2. Plan without applying and show the plan. With MCP or the built-in tools,
   pass `expected` with each value you read; `dl apps set` does this itself.

   ```bash
   dl apps set slack.history off app.<connection-id>.tool.<tool> ask
   ```

3. Apply only the reductions the user asked for (`would_apply` in the plan),
   then read again:

   ```bash
   dl apps set slack.history off app.<connection-id>.tool.<tool> ask --apply
   dl apps status
   ```

4. Report each setting's own outcome and reason
   ([outcomes](../reference/docs-agents-assistant-connections.md#outcomes)).
   Only `applied` changed something; `would_apply` is a plan. Never treat a
   top-level `applied: true` as success.

## Review required

Turning anything on, routing DMs to an agent, a looser tool policy (including
`disable` to `ask`), app access or sends, every change to DreamBot's DreamLake
data, connecting or disconnecting Slack and deleting an app are the owner's
decisions. Give the user the `reviewUrl` from the result, or a section link
from `dl apps review`, and say what they will approve there. Then stop; after
they say they are done, read again and report what changed.

- Never complete a reviewed change another way: no raw API call, another
  interface, browser automation, copied cookies, forged headers or another
  namespace. `dl apps grant` is the person's own command; do not use it to
  widen access on the user's behalf.
- When some changes in one request were applied and others need review, report
  both; do not undo the applied ones unless asked.

## Conflict, unconfirmed or refused

- `conflict`: the setting changed since it was read. Read again, show the user
  the new state and plan from it.
- `unconfirmed`, or no answer to an apply: read again before anything else;
  never repeat the change automatically.
- `refused`: report the reason. `delegation_human_required` means the CLI ran
  with delegated agent credentials; use the built-in tools if offered,
  otherwise hand over the page link. For `app_setting_not_found` or
  `unknown_setting`, read again; the app, tool or setting is not offered.

## Privacy

Reads show states, connection IDs, labels and policies only. Do not ask for or
print Slack tokens, OAuth links or Slack workspace and member identities. Do
not paste review links, app labels or account details into shared channels;
answer about them in the owner's private conversation.

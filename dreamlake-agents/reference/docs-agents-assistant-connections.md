<!-- generated from https://docs.dreamlake.ai/agents/assistant-connections.md at 0.1.314 68af43e1b; do not edit -->

# Assistant connections for agents

The **Assistant connections** page holds these settings:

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
sign-in and assistant consent are not settings here. They always happen on the
page. Your DreamBot permission mode, connection access and pending approvals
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

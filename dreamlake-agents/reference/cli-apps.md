<!-- generated from https://cli.dreamlake.ai/apps.md at 0.202.10 1936b3d4; do not edit -->

# Agent apps

Available in CLI 0.108.0 and later.

This surface requires a server with Agent Apps enabled through the Connection v1 plane, provisioned indexes, and operator-configured provider OAuth clients. Source implementation and fixture tests do not establish production availability. Run `dl apps list` to check the target server; providers marked `ready: false` need operator setup.

App connections belong to your personal namespace. Connecting an account does not grant agent access. Grants apply to DreamLake's built-in agent, and each conversation turn also needs the **Apps** option enabled. Team and project membership do not inherit these accounts.

## Connect and verify

Slack read consent covers accessible public/private conversations, direct messages, and files. Plaud exposes synced recordings, transcripts and existing summaries. Plaud remains read-only. Tokens stay on the server; the CLI opens the existing Connection OAuth browser flow.

```bash cli-help="apps"
dl apps list --json
dl connection oauth create --connector slack-mcp --label "Work Slack" --access read
dl connection oauth create --connector plaud-mcp --label "My Plaud" --access read
```

Use the connection ID from the completed OAuth result or `apps list`. Pass `--namespace <personal-slug>` when your active namespace is an organization.

```bash cli-help="apps grant"
dl apps grant <connection-id>
```

```bash cli-help="apps check"
dl apps check <connection-id> --json
```

`check` verifies authentication and supported tool discovery without reading account content; it does not grant access. `tools` requires an enabled grant and returns reviewed tools with current argument schemas. Unknown provider tools are excluded. Tool names and schemas can change: discover before constructing an input file.

```bash cli-help="apps tools"
dl apps tools <connection-id> --json
```

## Assistant connections settings

`apps status`, `apps set` and `apps review` require CLI 0.181.0 or later and a server with the Assistant connections API. On a server without that API, `status` and `set` change nothing, print the web page link and exit with status 1.

**Assistant connections** holds who answers DMs to the DreamBot Slack app, whether DreamBot may read the conversation where you @mention it, whether DreamBot may use your DreamLake data, and each app's agent access, sends and per-tool policy. These settings belong to your personal namespace. `status` reads them and `set` changes them, with your own DreamLake login; the server refuses changes made with delegated agent credentials. `--namespace` is optional: when given, it must be your personal namespace, otherwise the command refuses and changes nothing.

```bash cli-help="apps status"
dl apps status
dl apps status --json
```

The output lists states, app connection IDs, labels, per-tool policies and every setting `set` accepts, with the values it can reach directly (`direct`) and those only the account owner can approve (`review`). A section the server could not read shows only its `state` (`unavailable` or `unreadable`); its settings are absent, not off. The server lists at most 50 apps and 40 write tools per app; a cut list is marked incomplete in the text output and flagged in JSON with `apps.truncated` or the connection's `toolsTruncated`, and the rest are on the review page. The output never contains Slack workspace names, account labels, tokens or OAuth links.

| Setting | Values | Applied by `set --apply` |
|---|---|---|
| `slack.dm` | `dreambot`, `assistant`, `off` | `off` only |
| `slack.history` | `on`, `off` | `off` only, when history comes from DreamBot's own grant |
| `dreamlake_data` | `on`, `off` | never |
| `app.<connection-id>.access` | `on`, `off` | `off` only |
| `app.<connection-id>.write` | `on`, `off` | `off` only |
| `app.<connection-id>.tool.<tool>` | `allow`, `ask`, `disable` | a stricter policy only (`allow` → `ask` → `disable`) |

`set` takes up to ten distinct setting and value pairs. It first reads the current values and sends each one as the change's expected value: a setting that changed in between is reported as `conflict` and is not changed. Without `--apply` it only reports a plan. With `--apply` the server makes the reductions in the plan. Every other change — turning anything on, routing DMs to an agent, a looser tool policy including `disable` → `ask`, any `dreamlake_data` change — is reported as `review_required` with a private review link and is never applied from the CLI. Connecting or disconnecting Slack and deleting an app are not settings; use the review links.

```bash cli-help="apps set"
dl apps set slack.history off
dl apps set slack.dm off app.<connection-id>.tool.slack_send_message ask --apply --json
```

Each requested setting has one result with `setting`, `from`, `to` and an `outcome`: `would_apply`, `applied`, `unchanged`, `review_required`, `conflict` (read and plan again), `refused` or `unconfirmed`, with a `reason` and, for review, a `reviewUrl`. A change counts as made only when its own result is `applied`; a missing or unrecognised result, or an apply without a response, is `unconfirmed`. After `unconfirmed`, run `dl apps status` before anything else. The exit status is 1 when any change is refused, conflicts or is unconfirmed, otherwise 3 when any change needs review, otherwise 0.

```bash cli-help="apps review"
dl apps review
dl apps review dreamlake-data
dl apps review app <connection-id>
```

`review` prints a private link to the page or one section: `slack` (DM routing and Slack tools), `slack-history`, `dreamlake-data`, or `app` with a connection ID. Links open `/settings?open=connections` for the signed-in person and only select a section; they never start sign-in, consent or a change. Keep them private.

## Read and prepare

Write the discovered tool's arguments to a JSON object in a local file, maximum 16 KiB. Do not put OAuth tokens in that file.

```bash cli-help="apps read"
dl apps read <connection-id> <read-tool> --input-file query.json --json
```

Slack sending needs a separate provider authorization and an explicit grant. This still only lets the agent prepare proposals.

```bash
dl connection oauth reconnect <connection-id> --connector slack-mcp --access read-write
dl apps grant <connection-id> --send
```

```bash cli-help="apps prepare"
dl apps prepare <connection-id> slack_send_message --input-file message.json --json
```

Preparing does not send a message. The response contains an action ID and a browser review path. Review the destination, thread, message, connection and account. Proposals expire after ten minutes; changes to credentials, grants, connection settings or the tool schema invalidate them.

```bash cli-help="apps receipt"
dl apps receipt <action-id> --json
```

```bash cli-help="apps confirm"
dl apps confirm <action-id>
```

`confirm` requires an interactive terminal, displays the exact payload, and defaults to declining. It has no `--yes` option and refuses `--json`. The server atomically claims the proposal: repeating confirmation cannot resend it. A lost provider response or failure to persist the outcome yields `uncertain`; inspect the receipt and Slack before creating a new proposal. Confirmation is never exposed as a model tool.

```bash cli-help="apps cancel"
dl apps cancel <action-id> --json
```

```bash cli-help="apps revoke"
dl apps revoke <connection-id>
```

Revocation stops future agent use, including returning reads whose grants changed while they were running. Already saved conversation content remains. Disable or delete the underlying account through `dl connection` when appropriate; revocation only removes agent access.

## GUI and TypeScript API

Open **Assistant connections** at `/<namespace>/builtin-agent/connections`, or use `/go My connections`. In **Apps for your agent**, connect an account, allow reads and check the connection. Enable **Apps** in the agent composer. Prepared Slack messages appear in the same section for exact review and sending. The account Connections screen manages the account lifecycle.

The TypeScript API provides `client.apps(namespace)` with `list`, `grant`, `check`, `tools`, `read`, `prepare`, `receipt`, `confirm` and `cancel`, and `client.assistantConnections` with `get` and `change(changes, apply)`. It uses explicit DreamLake credentials. The caller must obtain human authorization before `confirm`; do not register that method as an agent tool. Judge each `assistantConnections.change` by each setting's own result; the response's top-level `applied` only echoes the request.

Results and receipts can contain private content. Store exported JSON accordingly. Provider error bodies and OAuth credentials are not part of these results.

<!-- generated from https://cli.dreamlake.ai/apps.md at 0.202.11 5fe3a646; do not edit -->

# Agent apps

Available in CLI 0.108.0 and later.

This surface requires a server with Agent Apps enabled through the Connection v1 plane, provisioned indexes, and operator-configured provider OAuth clients. Source implementation and fixture tests do not establish production availability. Run `dl apps list` to check the target server; providers marked `ready: false` need operator setup.

App connections belong to your personal namespace. A connected account is available to DreamLake's built-in agent at once, for reads and for the writes the provider authorized, until you turn its access or sending off. A web chat turn also needs **Full access** to write. Team and project membership do not inherit these accounts.

## Connect and verify

Slack read consent covers accessible public/private conversations, direct messages, and files. Plaud exposes synced recordings, transcripts and existing summaries. Plaud remains read-only. Gmail sign-in covers searching and reading mail, labels, drafts, sending and moving to Trash in one consent; permanent deletion is not offered. Tokens stay on the server; the CLI opens the existing Connection OAuth browser flow.

```bash cli-help="apps"
dl apps list --json
dl connection oauth create --connector slack-mcp --label "Work Slack" --access read
dl connection oauth create --connector plaud-mcp --label "My Plaud" --access read
dl connection oauth create --connector gmail --label "My Gmail"
```

Use the connection ID from the completed OAuth result or `apps list`. Pass `--namespace <personal-slug>` when your active namespace is an organization.

```bash cli-help="apps grant"
dl apps grant <connection-id>
```

`grant` restores an account whose access you turned off. It allows reads only and turns the account's writes off unless you add `--send`.

```bash cli-help="apps check"
dl apps check <connection-id> --json
```

`check` confirms that DreamLake has a stored sign-in for the account and can list its tools. It reads no account content and grants no access. It is not proof that the app accepts the sign-in now: Gmail's tool list is built into DreamLake, so `check` can succeed without asking Gmail, and `verifiedAt` is only the time of the check. An ordinary read, such as `gmail_list_labels`, shows whether Gmail accepts the sign-in at that moment. Never send a message to test a connection. `tools` needs the account's access to be on and returns reviewed tools with current argument schemas. Unknown provider tools are excluded. Tool names and schemas can change: discover before constructing an input file.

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

## Read and write

Write the discovered tool's arguments to a JSON object in a local file, maximum 16 KiB. Do not put OAuth tokens in that file.

```bash cli-help="apps read"
dl apps read <connection-id> <read-tool> --input-file query.json --json
```

Slack sending needs its own provider authorization. Gmail's sign-in already includes it. If you turned an account's writes off, turn them back on with `--send`.

```bash
dl connection oauth reconnect <connection-id> --connector slack-mcp --access read-write
dl apps grant <connection-id> --send
```

```bash cli-help="apps prepare"
dl apps prepare <connection-id> slack_send_message --input-file message.json --json
```

**`prepare` can send at once.** The tool's policy decides:

- `allow`, the default for most write tools: the write runs immediately, once, and the response carries its outcome.
- `ask`: nothing is sent. The response has `state: "prepared"` and an action ID to review. Check the destination, content, connection and account. The proposal expires after ten minutes, and changes to credentials, grants, connection settings or the tool schema invalidate it.
- `disable`: the write is refused.

To look at one message first, read your input file before you run `prepare`. To have every use of a tool wait for confirmation, change its policy. This is a lasting setting. Without `--apply` the command only shows the plan:

```bash
dl apps set app.<connection-id>.tool.gmail_send ask
dl apps set app.<connection-id>.tool.gmail_send ask --apply
```

### Outcomes

`prepare`, `confirm` and `receipt` report a `state`:

| `state` | Meaning | Do |
|---|---|---|
| `prepared` | Waiting for your review. Nothing was sent. | `dl apps confirm <action-id>` or `cancel`. |
| `completed` | The app accepted it. For an email, Gmail accepted it for sending; this doesn't prove that the recipient got it. | Nothing. |
| `failed` | Not carried out. Nothing was sent or changed. | Act on `error`, below. |
| `uncertain` | It may or may not have taken effect. | Check the account, for an email its **Sent** folder. Do not send it again blindly. |
| `sending` | Still running, or interrupted. After a minute it counts as `uncertain`. | Read the receipt again. |
| `cancelled` | You cancelled it before it ran. Nothing was sent. | Nothing. |

For Gmail, a `failed` action has one of these errors, or a DreamLake refusal such as changed access:

| `error` | Cause | Do |
|---|---|---|
| `app_reauthorization_required` | Gmail no longer accepts the sign-in. | Reconnect: `dl connection oauth reconnect <connection-id> --connector gmail`, or **Settings → Connections**. |
| `app_permission_missing` | The account lacks the permission. | Reconnect only if you declined a permission at sign-in. Otherwise ask the account's administrator. |
| `app_rate_limited` | Gmail's rate or quota limit. | Try again later. Reconnecting doesn't help. |
| `app_request_rejected` | Gmail did not accept the request, for example an invalid address or a message that no longer exists. | Correct the input. |

The same code can also come back from `prepare` as a request error, before any action exists. Nothing was sent then either, and the command says so with the next step. Other apps can report a refusal after dispatch as `uncertain`, so always judge by `state`, not by `error`.

DreamLake dispatches one action at most once and doesn't retry it. Each `prepare` is a new action, so running it again can send the same message again.

`prepare` exits with 0 when the returned `state` is `completed` or `prepared`, and `confirm` when it is `completed` or you decline. Any other returned state exits with 1. CLI 0.202.10 and earlier exit with 0 from `prepare` for every returned receipt, so read `state` rather than rely on the exit status.

When no usable response arrives, or the error isn't a known refusal made before sending (for example a proxy timeout or a missing receipt), the command says that the outcome is unknown. Find the action with `dl apps list` and read its receipt before anything else. If no action is listed, that alone doesn't prove that nothing was sent.

```bash cli-help="apps receipt"
dl apps receipt <action-id> --json
```

```bash cli-help="apps confirm"
dl apps confirm <action-id>
```

`confirm` requires an interactive terminal, displays the exact payload, and defaults to declining. It has no `--yes` option and refuses `--json`. The server atomically claims the proposal: repeating confirmation cannot resend it, it only returns the saved outcome. Confirmation is never exposed as a model tool.

```bash cli-help="apps cancel"
dl apps cancel <action-id> --json
```

```bash cli-help="apps revoke"
dl apps revoke <connection-id>
```

Revocation stops future agent use, including returning reads whose grants changed while they were running. Already saved conversation content remains. Disable or delete the underlying account through `dl connection` when appropriate; revocation only removes agent access.

## GUI and TypeScript API

Open **Settings → Connections**, or use `/go My connections`. Connect an account there and set each write tool to always allow, needs approval or off. In web chat, choose **Full access** for a turn that writes. A write that needs approval appears as a card in the chat.

The TypeScript API provides `client.apps(namespace)` with `list`, `grant`, `check`, `tools`, `read`, `prepare`, `receipt`, `confirm` and `cancel`, and `client.assistantConnections` with `get` and `change(changes, apply)`. It uses explicit DreamLake credentials. The caller must obtain human authorization before `confirm`; do not register that method as an agent tool. `prepare` can carry out the write itself, so check the returned `state` and never repeat a call whose response was lost. Judge each `assistantConnections.change` by each setting's own result; the response's top-level `applied` only echoes the request.

Results and receipts can contain private content, including the message text and an app's own error explanation. Store exported JSON accordingly. OAuth credentials are not part of these results.

## MCP

Neither the hosted DreamLake MCP server nor the local adapter can read or send mail or messages in a connected app, or confirm an action or read its receipt. They only read and tighten the settings above. See [Assistant connections for agents](https://docs.dreamlake.ai/agents/assistant-connections#mcp).

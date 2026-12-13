# Read or change Assistant connections

Assistant connections decide what the built-in agent and DreamBot may reach:
who answers DMs to the DreamBot Slack app, whether DreamBot may read the
conversation where it is @mentioned, whether it may use the owner's DreamLake
data, and each app's agent access and per-tool policy. An agent may read these
settings and make reductions the owner asked for. It never widens its own
access: the owner approves that in the web app.

## Read

```bash
dl apps set --help        # missing: the installed CLI predates these commands
dl apps status
```

If `set` is missing, update the CLI through the setup action of `dreamlake-cli`
or give the owner the page link from `dl apps review`; do not call the HTTP
routes yourself. Report the settings in the user's terms (who answers Slack
DMs, history on or off, data on or off, each app's access, sends and tool
policies). The setting names and their values are in
[Assistant connections settings](../reference/cli-apps.md) and in the `status`
output.

## Change

1. Confirm what the user wants changed and map it to settings from `status`.
2. Plan first, without `--apply`, and show the plan:

   ```bash
   dl apps set slack.history off app.<connection-id>.tool.<tool> ask
   ```

3. Apply only the reductions the user asked for, then read back:

   ```bash
   dl apps set slack.history off app.<connection-id>.tool.<tool> ask --apply
   dl apps status
   ```

4. Report each result's outcome and reason as returned. `would_apply` is a plan,
   not a change; only `applied` changed something.

## Review required (exit 3)

Turning anything on, routing DMs to an agent, a looser tool policy (including
`disable` to `ask`), app access or sends, every change to DreamBot's DreamLake
data, connecting or disconnecting Slack and deleting an app are the owner's
decisions. Give the
user the `reviewUrl` from the result, or a section link from
`dl apps review`, and say what they will approve there. Then stop; after
they say they are done, run `dl apps status` and report what changed.

- Never try to complete a reviewed change another way: no raw API call, browser
  automation, copied cookies, forged headers, another namespace, or a terminal
  driven to answer the owner's prompt. `dl apps grant` prompts only a person at
  an interactive terminal; from an agent it returns the review link.
- When some changes in one request were applied and others need review, report
  both; do not undo the applied ones unless asked.

## Refused, conflict or unconfirmed (exit 1)

- `delegation_human_required`: the command ran with delegated agent
  credentials. Use the Assistant connections tools the built-in agent offers,
  if the deployed tool catalog has them, under the owner's permission mode;
  otherwise hand over the review link.
- `conflict`: the setting changed since it was read. Run `dl apps status`
  again, show the user the new state and plan from it.
- `unconfirmed`: the server could not confirm the change. Run `dl apps status`
  before anything else; never repeat the change blindly.
- `refused`: report the reason. For `app_setting_not_found` or
  `unknown_setting`, re-read `status`; the app, tool or setting is not offered
  for this account.

## Privacy

`status` shows states, connection IDs, labels and policies only. Do not ask for
or print Slack tokens, OAuth links or Slack workspace and member identities, and
do not paste review links, app labels or account details into shared channels;
answer about them in the owner's private conversation.

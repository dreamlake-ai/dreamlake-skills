<!-- generated from https://cli.dreamlake.ai/workflows/attach.md at 0.229.0 ca54989a; do not edit -->

# Attach a running session

`dl workflow attach` shows a Claude Code or Codex session on a canvas while it
works. You change nothing in the session.

Run it on the computer where the agent works. You need Python 3.11 or later and
`dreamlake` 0.84.0 or later (`pip install -U dreamlake`). Sign in with `dl login`.
The options can still change.

## Step 1 — Allow the namespace

A person does this once for each namespace. Replace `acme` with yours:

```bash file="terminal"
ns=acme
dl workflow allow "$ns"
```

The command shows what will be sent, and asks you: the title, your requests, the
agents and their steps, messages between agents, and the results of subagents.

Add `--calls` to also send the answers of the main agent, and tool inputs and
outputs. Use it on `allow` and on `attach`.

## Step 2 — Attach the session

An agent can attach its own session, and get the link:

```bash file="terminal" cli-help="workflow attach"
dl workflow attach --namespace "$ns"
```

For another session, find its ID by title words and attach it:

```bash file="terminal" cli-help="workflow find"
dl workflow find bowl --provider claude
dl workflow attach "$SESSION_ID" --namespace "$ns"
```

## Step 3 — Check or stop it

```bash file="terminal" cli-help="workflow status"
dl workflow status
dl workflow detach "$RUN_ID"
```

- `status` — what this computer reports now.
- `detach` — stops the reporting. The agent goes on, and the run stays on the canvas.
- `dl workflow disallow "$ns"` — takes the permission back and stops every session
  that reports to the namespace.

Attaching the same session again gives the same link.

## Attach at the start

To show which Project the work belongs to, add one line to the `.dreamrc` of the
repository, or use `--under`. This needs `dreamlake` 0.82.1 or later for Python:

```yaml file=".dreamrc"
under: project:acme/grasp-bowl
```

`attach` checks the Project and prints a line with its path and the link. The
[agent instructions of `dl init`](https://cli.dreamlake.ai/agent-rules) ask Claude Code and Codex to do this
at the start.

For a reminder in Claude Code, use this command as a `SessionStart` hook. It prints
nothing in a repository without `under`:

```bash file="terminal"
dl workflow attach --remind
```

## Errors

With `--json` an error is `{"error": {"code", "message"}}` and the exit code is 1.

| Code | What to do |
| --- | --- |
| `consent_required` | Show `text` to the person. After a yes, run `command`. |
| `session_ambiguous` | Choose one of `sessions`. |
| `session_not_found`, `run_not_found` | Use `find` or `status` to get the ID. |
| `already_attached` | The session is at `url`. Detach it to change the target. |
| `not_signed_in` | Run `dl login`. |
| `no_write_access` | Choose a namespace where you can write. |
| `path_unsupported`, `path_not_found` | Correct `under`. Do not guess a path. |
| `record_unsupported` | This session cannot be shown. |
| `session_too_large` | The session is over the limit. Attach a new, shorter session. |
| `busy`, `unavailable` | Try again. |
| `python_missing`, `python_outdated` | Run `command`. |

`detach` and `disallow` also work without a network and after a logout. They cannot
take back what was already sent. An agent that was still working then shows as
`away`.

## Limits

- Linux and macOS. Windows is not supported.
- A direct connection. `HTTP_PROXY` and `HTTPS_PROXY` are not supported.
- About 500 requests, agents and results in one run, and 8 MB. A longer session gives
  `session_too_large`. If a session reaches the limit while it is shown, `status` gives
  `failed` with this error.
- With `--calls`, the newest 300 tool calls. `status` counts the others as
  `callsDropped`.
- A session record of up to 512 MiB on disk.

> **Warning:** Keys and passwords are hidden on your computer before anything is sent. File paths,
> names of people or projects, and other private text are not. Do not attach a session
> with content that the readers must not see.

Pictures, links, commits and the names of branches and repositories are not sent as
such. They can still be part of a text.

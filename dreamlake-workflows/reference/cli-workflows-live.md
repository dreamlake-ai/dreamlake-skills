<!-- generated from https://cli.dreamlake.ai/workflows/live.md at 0.229.0 ddaf09d2; do not edit -->

# Live workflows

Use `dl workflow live` when a program reports work as it runs. Use
[workflow push](cli-workflows.md) to publish a WorkflowSpec for later use.

## Start a session

Sign in with `dl login`. Set `DREAMLAKE_NAMESPACE` to a namespace where
you can write. Use one Bash shell with Node.js 20 or later. The session ID
identifies one run of the workflow.

```bash file="terminal"
ns=${DREAMLAKE_NAMESPACE:?Set your namespace}
name=tool-check-terminal
run=live_$(node -p 'crypto.randomUUID().replaceAll("-", "")')
dl workflow live start "$name" --namespace "$ns" \
  --session "$run" --title "Width check"
```

## Send an update

Send events in order. This batch adds one agent and shows the first
two checks on one progress bar.

```bash file="terminal"
at=$(date +%s)000
ref=$(node -p 'crypto.randomUUID()')
dl workflow live append "$name" --namespace "$ns" \
  --session "$run" --ref "$ref" --file - <<EOF_EVENTS
[
  {"op":"node","id":"check","at":$at,"set":{
    "kind":"agent","title":"Check image widths","status":"working",
    "progress":{"value":0.67,"text":"2 of 3"}
  }}
]
EOF_EVENTS
```

Keep the batch and its `ref` until the server replies. If you lose the
reply, repeat the append with the same events and reference. Use a new
reference for each new batch. The server remembers the last 500.

## Stages of one session

When one agent uses what it learned from the previous input, create a node
per objective. Send these events together with `dl workflow live append`.
The canvas shows the stages in creation order.

```json
[
  {"op":"node","id":"read","at":1780000000000,"set":{"kind":"agent","title":"Read changes","stageOf":"Release manager"}},
  {"op":"node","id":"check","at":1780000000001,"set":{"kind":"agent","title":"Check tests","stageOf":"Release manager"}}
]
```

`dl workflow live show` includes `stageOf` on each stage. Use a name of
1 to 80 characters after trimming. Set it to `null` to remove it.
Omit it for independent calls.

## Record a function

Pass an event array like this to `dl workflow live append`. Each invocation
gets a new ID. Update that ID to finish the call. The first function is
bare. The second records an exact bundle version and its method.

```json
[
  {"op":"node","id":"u1","at":1780000000000,"set":{"kind":"udf","title":"score","status":"done","data":{"score":9}}},
  {"op":"node","id":"u2","at":1780000000001,"set":{"kind":"udf","title":"Preview","status":"working","bundle":"lab/vision","version":"7","method":"render"}},
  {"op":"node","id":"u2","at":1780000000002,"set":{"status":"done"}}
]
```

Use a positive snapshot number as a string or an immutable release tag
such as `"v1.0.0"`. For `your-team/tabletop@1#pick-block:mjlab`, send
`"your-team/tabletop"` and `"1"` separately. The entry and backend stay
with the caller. Record the actual function name in `method`.

Either function can include one `result` in its final update. Use an
[image already uploaded to this workflow](https://docs.dreamlake.ai/workflows/live#record-a-function)
with `src` set to its blob reference, `width`, `height` and optional
`caption`. Review the picture and caption for secrets. Append records
events without executing code. Check `dl workflow live show` for the
stored fields. If the server explicitly rejects these fields as unknown,
remove all four and send the changed batch with a fresh `--ref`.

## Follow a run

```bash file="terminal"
dl workflow live list --namespace "$ns"
dl workflow live list "$name" --namespace "$ns"
dl workflow live show "$name" --namespace "$ns" --session "$run" --json
```

To follow the next update, start a watcher in the background. It exits
when the session ends.

```bash file="terminal"
dl workflow live watch "$name" --namespace "$ns" --session "$run" &
```

| Command | When to use it |
| --- | --- |
| `watch` | Follow changes in the terminal. |
| `send` | Pass a message with `--text`. Use `--node` for one agent. |
| `pause`, `resume`, `stop` | Request a change. Check the program's reply with `show`. |
| `export` | Save the recorded run for review. |

Each command takes the workflow name, `--namespace` and `--session`.
The example has no program listening for controls. A request can stay
at **sent** until a program responds.

## Finish the run

Connect a table to the agent, then mark the agent and session complete.

```bash file="terminal"
at=$(date +%s)000
ref=$(node -p 'crypto.randomUUID()')
dl workflow live append "$name" --namespace "$ns" \
  --session "$run" --ref "$ref" --file - <<EOF_EVENTS
[
  {"op":"node","id":"result","at":$at,"set":{
    "kind":"output","title":"Width check","view":"data",
    "data":{"checked":3,"small":1}
  }},
  {"op":"edge","id":"report","at":$at,"set":{
    "from":"check","to":"result","rel":"output"
  }},
  {"op":"node","id":"check","at":$at,"set":{
    "status":"done","progress":{"value":1,"text":"3 of 3"}
  }},
  {"op":"session","at":$at,"status":"completed"}
]
EOF_EVENTS
dl workflow live export "$name" --namespace "$ns" --session "$run" --json
```

## Show an agent session while it works

`dl workflow attach` shows a Claude Code or Codex session on a canvas. You change
nothing in the session. Run it on the computer where the agent works, with
Python 3.11 or later and `dreamlake` 0.84.0 or later (`pip install -U dreamlake`). Older
versions can show a finished subagent as waiting, or leave out its result.
This feature is provisional. Its options can still change.

First a person allows it, one time for each namespace:

```bash file="terminal"
dl workflow allow "$ns"
```

People with access to the workflow can then read the title of the session, your
requests, the names of the agents, their steps, the messages between agents and
the results of subagents.
Secrets are hidden on your computer before anything is sent. The answers of the
main agent and tool inputs and outputs are sent only with `--calls`, and that
needs its own `dl workflow allow "$ns" --calls`.

The reporter is tested on Linux and macOS. Windows is not
supported. It needs a direct connection: `HTTP_PROXY` and `HTTPS_PROXY` are not
supported, because data that waits in a proxy could still go out after
`disallow`.

A run holds about 500 requests, agents and results together, and 8 MB. A longer
session gives `session_too_large`. If a session reaches the limit while it is
shown, `status` gives `failed` with this error. With `--calls` the canvas keeps
the newest 300 tool calls at most. `status` gives the number of older
calls that are not shown as `callsDropped`. The record of a session on disk can have up
to 512 MiB.

An agent can now attach its own session, and get the link:

```bash file="terminal" cli-help="workflow attach"
dl workflow attach --namespace "$ns"
```

For another session, find its ID by title words and attach it:

```bash file="terminal" cli-help="workflow find"
dl workflow find towel --provider claude
dl workflow attach "$SESSION_ID" --namespace "$ns"
```

To show which Project the work belongs to, add one line to the `.dreamrc` of the
repository, or use `--under`. This needs `dreamlake` 0.82.1 or later for Python:

```yaml file=".dreamrc"
under: project:acme/grasp-bowl
```

`attach` checks that the Project exists and that you can open it. Then it prints a
line with the path and the link for the agent to show. The
[agent instructions of `dl init`](https://cli.dreamlake.ai/agent-rules) ask Claude Code and Codex to do this
at the start. For a stronger reminder in Claude Code, use this command as a
`SessionStart` hook. It prints nothing in a repository without `under`:

```bash file="terminal"
dl workflow attach --remind
```

The canvas follows until you detach. A second `attach` of the same session gives
the same link. To see what still reports, and to stop it:

```bash file="terminal" cli-help="workflow status"
dl workflow status
dl workflow detach "$RUN_ID"
```

`detach` stops only the reporting. The agent goes on and the run stays on the
canvas. `dl workflow disallow "$ns"` takes the permission back and stops all
sessions of this computer that report to the namespace.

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

`detach` and `disallow` also work without a network and after a logout. They stop
new data. They cannot take back what the server already received.
After that the canvas shows an agent that was working as `away`, because it may
still work.

Hiding secrets finds keys and passwords. It does not remove file paths, names of
people or projects, or other private text that a person or an agent wrote. Do
not attach a session with content that the readers must not see.

Pictures, links, commits and the names of branches and repositories are not sent
as such. They can still be part of a text.

## Recover a session

On the machine that recorded the session, install `dreamlake` 0.74.0
or later for Python. Find a local session by title words. Use
`--kind claude` for Claude Code or `--kind codex` for Codex.
If the CLI cannot find the package, set `DREAMLAKE_PYTHON` to its Python executable.

```bash file="terminal"
dl workflow recover find widths --kind codex
```

Set `SESSION_ID` to the full ID you selected. Preview the result locally.

```bash file="terminal"
dl workflow recover show "$SESSION_ID" --namespace "$ns" --dry-run
```

> **Warning:** Check the session, redaction counts, pictures and destination.
>   Private text can survive redaction. Pictures can contain private data.
>   The workflow keeps a history.

Only after review and confirmation, repeat the command without
`--dry-run`. Open the returned link to see the recorded work.
Recovery does not execute the commands again.

## Request an output review

Use an existing output ID. The first command requests a decision and waits up to
60 seconds. The second reads it later. Omit the timeout for an immediate read,
or use `--wait` for an unlimited wait.

```bash
dl workflow live review "$name" --namespace "$ns" --session "$run" --node "$output" --question "Keep this crop?" --timeout 60 --json
dl workflow live review "$name" --namespace "$ns" --session "$run" --node "$output" --json
```

In TypeScript, pass an output or an uploaded LiveImage. Here `reviseCrop` and
`publishCrop` are your own functions.

```ts
let out = agent.image(image);
for (;;) {
  const check = await agent.review(out, { question: "Keep this crop?" });
  if (check.status === "approved") {
    const publisher = session.agent("Publish", { input: out });
    publisher.data({ published: await publishCrop(image) });
    publisher.done();
    break;
  }
  if (check.status !== "rejected") break;
  image = await reviseCrop(image, check.comment);
  const revision = agent.image(image);
  session.connect(out, revision, "depends");
  out = revision;
}
```

The SDK waits by default. Use `timeout` in seconds. A timeout leaves the review
waiting. Use `check.read()` or `session.review(outputId).read()` for a later read.
Only `approved` means yes. Use `check.withdraw()` or `--withdraw` while waiting.
The answer contains the server time, person and act ID. Make each revision a new
output. Older servers refuse the review separately from the buffered graph.
A person needs a canvas with output review controls. The CLI and SDK cannot
answer for them. Neither redacts question text or pictures.

An unlimited wait prints the run URL once on stderr. Waiters on one SDK
connection share the live event stream. Reconnection uses backoff and a
snapshot fallback. A timeout leaves the decision open. Authentication failures,
denied access and missing sessions end the wait. A person must sign in through
the browser to decide. Only the canvas socket can answer or remove a submission.
New outgoing connections are allowed in any state except `reviews` and loops
back through the submitted output. This includes paths through other agents
and stages of its maker. You can remove a downstream agent. Editing a protected
connection or removing the maker fails locally without dropping other work.

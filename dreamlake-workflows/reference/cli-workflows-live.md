<!-- generated from https://cli.dreamlake.ai/workflows/live.md at 0.229.0 ca54989a; do not edit -->

# Stream from the command line

Use `dl workflow live` in a shell script, or in a language without an SDK. This
example compares two ways to grip a bowl. It uses one agent, one progress bar and one
table. `grasp-bowl` is the name of the workflow. You choose it.

<span id="start-a-session" />

## Step 1 — Start a session

Sign in with `dl login`. Set `DREAMLAKE_NAMESPACE` to a namespace where
you can write. Use one Bash shell with Node.js 20 or later. The session ID
identifies one run of the workflow.

```bash file="terminal"
ns=${DREAMLAKE_NAMESPACE:?Set your namespace}
name=grasp-bowl
run=live_$(node -p 'crypto.randomUUID().replaceAll("-", "")')
dl workflow live start "$name" --namespace "$ns" \
  --session "$run" --title "Rim or base"
```

<span id="send-an-update" />

## Step 2 — Send an update

Send events in order. This batch adds one agent and shows on its
progress bar that half of the tries are done.

```bash file="terminal"
at=$(date +%s)000
ref=$(node -p 'crypto.randomUUID()')
dl workflow live append "$name" --namespace "$ns" \
  --session "$run" --ref "$ref" --file - <<EOF_EVENTS
[
  {"op":"node","id":"grips","at":$at,"set":{
    "kind":"agent","title":"Compare grips","status":"working",
    "progress":{"value":0.5,"text":"20 of 40"}
  }}
]
EOF_EVENTS
```

Keep the batch and its `ref` until the server replies. If you lose the
reply, repeat the append with the same events and reference. Use a new
reference for each new batch. The server remembers the last 500.

<span id="finish-the-run" />

## Step 3 — Finish the run

Connect a table to the agent, then mark the agent and session complete.

```bash file="terminal"
at=$(date +%s)000
ref=$(node -p 'crypto.randomUUID()')
dl workflow live append "$name" --namespace "$ns" \
  --session "$run" --ref "$ref" --file - <<EOF_EVENTS
[
  {"op":"node","id":"result","at":$at,"set":{
    "kind":"output","title":"Tries that held, of 20","view":"data",
    "data":{"rim":18,"base":11}
  }},
  {"op":"edge","id":"report","at":$at,"set":{
    "from":"grips","to":"result","rel":"output"
  }},
  {"op":"node","id":"grips","at":$at,"set":{
    "status":"done","progress":{"value":1,"text":"40 of 40"}
  }},
  {"op":"session","at":$at,"status":"completed"}
]
EOF_EVENTS
dl workflow live export "$name" --namespace "$ns" --session "$run" --json
```

## Append from a pipe

```bash file="terminal" cli-help="workflow live append"
echo '[{"op":"node","id":"a","at":1700000000000,
  "set":{"kind":"agent","title":"Compare grips"}}]' |
  dl workflow live append grasp-bowl --session live_12345678 --file -
```

Give `--file` a JSON array of 1 to 256 events (at most 1 MiB), or use `-` for stdin.
All live commands accept `--namespace` and `--json`.

## Related guides

<span id="show-an-agent-session-while-it-works" />
<span id="recover-a-session" />
<span id="stages-of-one-session" />
<span id="record-a-function" />
<span id="follow-a-run" />
<span id="request-an-output-review" />

- [Attach a running session](cli-workflows-attach.md) or [recover a past one](cli-workflows-recover.md).
- [Stages of one session](cli-workflows-reference.md#stages-of-one-session) and [function calls](cli-workflows-reference.md#record-a-function).
- [Watch and control a run](cli-workflows-follow.md).
- [Request a review](cli-workflows-review.md).

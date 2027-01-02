<!-- generated from https://cli.dreamlake.ai/workflows/review.md at 0.229.0 ca54989a; do not edit -->

# Request a review

`dl workflow live review` asks a person about an output. The person approves or
rejects it on the canvas and can write why. Use it when a program must not go on
without a yes.

## From the terminal

```bash file="terminal"
ns=acme
name=grasp-bowl
run=live_12345678
output=grip-1
# Ask, and wait up to 60 seconds for the answer
dl workflow live review "$name" --namespace "$ns" \
  --session "$run" --node "$output" \
  --question "Use this grip?" --timeout 60 --json

# Read the answer later
dl workflow live review "$name" --namespace "$ns" \
  --session "$run" --node "$output" --json
```

- `run` — the [session ID](https://cli.dreamlake.ai/workflows/concepts#read-a-workflow-address).
- `output` — the ID of an `output` node in that session.
- `--timeout` — seconds to wait. The review stays open after a timeout.
- `--wait` — wait without a limit. It prints the address of the run once.
- `--withdraw` — take the question back while it waits.

## From TypeScript

Pass an output or an uploaded LiveImage. Here `changeGrip` and
`liftBowl` are your own functions.

```ts file="review.ts"
let out = agent.image(image);
for (;;) {
  const check = await agent.review(out, { question: "Use this grip?" });
  if (check.status === "approved") {
    const lift = session.agent("Lift the bowl", { input: out });
    lift.data({ held: await liftBowl() });
    lift.done();
    break;
  }
  if (check.status !== "rejected") break;
  image = await changeGrip(image, check.comment);
  const revision = agent.image(image);
  session.connect(out, revision, "depends");
  out = revision;
}
```

`agent.review` waits until a person answers. Add `timeout` in seconds to stop earlier. The
review then stays open.

`check.read()` or `session.review(outputId).read()` reads the answer later.
`check.withdraw()` takes the question back while it waits.

## The answer

| Status | Meaning |
| --- | --- |
| `waiting` | Nobody has answered yet, also after a timeout |
| `approved` | A person pressed the check. Only this means yes. |
| `rejected` | A person pressed the cross. `comment` says why. |
| `withdrawn` | The program took the question back |

The answer also has the person and the time. Lost access, an expired login or a
missing session end the wait with an error, and never count as a yes.

## Rules

- Only a signed-in person can answer, in the browser. The CLI and the SDK cannot.
- An output under review cannot change. Send each revision as a new output.
- The maker of the output and the connections it depends on stay in place. You can
  still add and remove agents after it, but no connection may lead back to it.
- The question and the picture are not checked for secrets.

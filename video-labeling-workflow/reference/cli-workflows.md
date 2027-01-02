<!-- generated from https://cli.dreamlake.ai/workflows.md at 0.229.0 ca54989a; do not edit -->

# Workflows

A robot must lift a bowl. One agent tries to grip the rim. Another agent tries the
base. Each one writes in its own terminal, so your team cannot see the whole task. A
week later, it is hard to say which try gave the final grip.

A workflow puts the whole task on one page. You can see what each agent does while it
works, open its result, and follow the lines back to the step it came from. The page
stays there after the work ends.

## Key concepts

A **workflow** is one task, such as `grasp-bowl`. A **session** is one run of that task.
If you run it on Monday and again on Tuesday, the workflow has two sessions. You can
still open the Monday session after the Tuesday run.

Several agents can work in one session. Each agent, request and result is a **node** on
the page. An **edge** is a line that joins two nodes, for example an agent and the
result it made.

Claude Code and Codex also call a conversation a session. When you show that
conversation here, it becomes one session of a workflow.

## How it works

The work runs on your computer, and each step goes to DreamLake. Your team opens the
workflow in a browser and sees the steps on a **canvas**. A person can also write a
message or approve a result there. If your program waits for an answer, it gets one.

## Choose a use case

| You want to | Page | Command |
| --- | --- | --- |
| Show what your agent does now | [Attach a running session](https://cli.dreamlake.ai/workflows/attach) | `dl workflow attach` |
| Show work that is already done | [Recover a past session](https://cli.dreamlake.ai/workflows/recover) | `dl workflow recover` |
| Show progress from your own program | [Report from a program](https://cli.dreamlake.ai/workflows/program) | Python or TypeScript |
| Send progress from a script | [Stream from the command line](https://cli.dreamlake.ai/workflows/live) | `dl workflow live append` |
| Follow, pause or stop a run | [Watch and control a run](https://cli.dreamlake.ai/workflows/follow) | `dl workflow live watch` |
| Wait until a person approves | [Request a review](https://cli.dreamlake.ai/workflows/review) | `dl workflow live review` |
| Run the same steps again and again | [Push a saved workflow](https://cli.dreamlake.ai/workflows/push) | `dl workflow push` |

## Show a running agent session

Use this when Claude Code or Codex is at work and you want others to follow. Replace
`acme` with your namespace: your own name or your team on DreamLake.

```bash file="terminal"
pip install -U dreamlake
dl login
dl workflow allow acme
dl workflow attach --namespace acme
```

`allow` shows what will be sent and asks you once. `attach` prints a link. Open it to
see the agents on the canvas while they work.

## Show a past agent session

Use this when the work is over. Find the session by a word of its title, and look at a
preview on your computer first.

```bash file="terminal"
dl workflow recover find bowl --kind claude
dl workflow recover show "$SESSION_ID" --namespace acme --dry-run
```

Keys and passwords are hidden, but other private text can remain. If the preview is fine,
repeat the last command without `--dry-run` to send it.

## Report from your program

Use this when you write the program yourself. Add a few lines of Python or TypeScript,
and choose what to show. Python uses your `dl login`. TypeScript reads an API key.

```python file="grasp.py"
import dreamlake.workflow as wf

with wf.session("grasp-bowl", namespace="acme") as s:
    print(s.url)
    grip = s.agent("Compare grips")
    grip.data({"rim": 18, "base": 11}, title="Tries that held, of 20")
    grip.done()
```

```ts file="grasp.ts"
import { session } from "@dreamlake/dreamlake-cli/workflow"

const token = process.env.DREAMLAKE_API_KEY!
const run = session("grasp-bowl", { namespace: "acme", token })
console.log(run.id)
const grip = run.agent("Compare grips")
grip.data({ rim: 18, base: 11 }, "Tries that held, of 20")
grip.done()
await run.close()
```

If the program uses embr, one line shows its agents:

```python file="robot.py"
from dreamlake.workflow.embr import workflow_sink

kernel.use(workflow_sink(namespace="acme", workflow="grasp-bowl"))
```

## Stream from a script

In a shell script or another language, start a session and send each change as JSON.

```bash file="terminal"
dl workflow live start grasp-bowl --namespace acme --session live_12345678
dl workflow live append grasp-bowl --namespace acme \
  --session live_12345678 --file events.json
```

## Push a graph that runs again

Sometimes you know the steps before the work starts. Write them in one file and publish
it. You can then run the same steps as often as you like.

```bash file="terminal"
dl workflow push ./grasp-pipeline.workflow.json --namespace acme
```

## Let your agent do it

Install the workflow skill in Claude Code and Codex:

```bash file="terminal"
dl init
dl skill install dreamlake-workflows --agent all --global
```

Start a new agent session, because an open one may not see the skill. Then ask, for
example: "Show this session on a DreamLake canvas in the namespace acme."

<span id="live-workflows" />
<span id="recover-a-local-run" />
<span id="pushing-a-spec" />
<span id="validation" />
<span id="managing-workflows" />
<span id="run-traces" />
<span id="shared-ribbon-clips" />

## More information

- [Key concepts](https://cli.dreamlake.ai/workflows/concepts) for addresses, nodes and links to a workflow.
- [Install the workflow skill](https://cli.dreamlake.ai/workflows/skill) for Claude Code and Codex.
- [Permission and privacy](https://cli.dreamlake.ai/workflows/privacy) for what is sent.
- [Workflow reference](https://cli.dreamlake.ai/workflows/reference) for all commands and limits.

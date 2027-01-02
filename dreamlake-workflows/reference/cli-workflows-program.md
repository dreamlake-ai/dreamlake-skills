<!-- generated from https://cli.dreamlake.ai/workflows/program.md at 0.229.0 ca54989a; do not edit -->

# Report from a program

Use the SDK when you can change the program. It sends in the background, so the
program does not wait for the network. For Python, sign in with
`dl login`. TypeScript reads an API key that you pass.

## Add a session to a program

```python file="grasp.py"
import dreamlake.workflow as wf

with wf.session("grasp-bowl", namespace="acme") as s:
    print(s.url)
    planner = s.agent("Grasp bowl", intent="Lift the bowl and hold it")
    grip = planner.spawn("Compare grips", intent="Try the rim and the base")
    grip.data({"rim": 18, "base": 11}, title="Tries that held, of 20")
    grip.done()
    planner.done()
```

```ts file="grasp.ts"
import { session } from "@dreamlake/dreamlake-cli/workflow"

const token = process.env.DREAMLAKE_API_KEY!
const run = session("grasp-bowl", { namespace: "acme", token })
console.log(run.id)
const planner = run.agent("Grasp bowl")
planner.prompt("Lift the bowl and hold it")
const grip = planner.spawn("Compare grips")
grip.data({ rim: 18, base: 11 }, "Tries that held, of 20")
grip.done()
planner.done()
await run.close()
```

`grasp-bowl` is the name of the workflow. You choose it. Each start of the program
adds a new [session](https://cli.dreamlake.ai/workflows/concepts#read-a-workflow-address).

Continue with [pictures, charts and messages in Python](https://py.dreamlake.ai/workflow)
or the [TypeScript guide](https://docs.dreamlake.ai/workflows/typescript).

## Show an embr kernel

With `dreamlake` 0.84.1 or later for Python, one line shows the agents of a running
embr kernel.

```bash file="terminal"
dl workflow allow acme
```

```python file="robot.py"
from dreamlake.workflow.embr import workflow_sink

kernel.use(workflow_sink(namespace="acme", workflow="grasp-bowl"))
```

It sends names, times, states and links, and never the payloads. The canvas only
shows the kernel. See the
[Python guide](https://py.dreamlake.ai/workflow#show-a-running-embr-kernel-provisional).

> **Note:** The options of the embr plugin can still change.

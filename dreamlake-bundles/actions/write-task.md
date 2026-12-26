# Write a robot task

Keep everything about a task in one folder: what the robot must do, how it is
scored, and policies that solve it. The robot, scene and starting positions go
in a `kind: env` entry, whose folder holds an `env.py`.

```text
<anywhere>/<task>/
├── instruction.md    # what the agent is told
├── figures/          # pictures both texts show
├── verifier.md       # when an attempt passes, in words
├── score.py          # optional: runs in the simulation, after every step
├── verifier.py       # optional: runs once, at the end
└── oracles/<name>.py # optional: policies that solve it
```

Only the two text files are required. Leave out what the task does not need.

1. **Write `instruction.md`.** State the goal and any limit that a sensible
   person would not expect. Describe entities and results. List steps only when
   the steps themselves are required.
2. **Write `verifier.md`.** Say what must be true at the start, then what must
   be true for a pass. Plain words are enough. Add a number only when the job
   depends on it.
3. **Add pictures.** Show the start, the finished result, and a good attempt
   next to a failed one. Use a 3D embed when the scene is published. Caption
   each one with what must match and what may differ. If a picture cannot be
   made, say which one is missing.
4. **Open every picture and compare it with the text.** Look for flipped,
   cropped or outdated images.
5. **Declare the entry** with `"kind": "task"`, `"uses": ["<path>/<task>/"]`
   and `"deps": {"#<env>": {}}`, so pulling the task alone brings its env. Then
   run `dl bundle check './<bundle>#<task>'`.

## Write the scoring code

Keep writing numbers apart from judging them. Between the two is the ledger, the
file `events.jsonl` that `dreamlake-eval` writes.

| | `score.py` | `verifier.py` |
| --- | --- | --- |
| Runs | In the simulation, after every step | Once, after the episode |
| Sees | The simulation | Only the ledger |
| Writes | A number per step, such as `height_m` or `reward` | The verdict and the few numbers a report shows |

- Put every limit in `verifier.py`, in a named constant. Report the limits that
  the text leaves open to the user. A changed limit can then judge old runs.
- Never repeat a rule, a limit or a metric in a benchmark. A benchmark lists
  tasks, and may pick some of the metrics that they report.
- An unfair start is `not_evaluated`, not a failure.
- If a rule is about order, use the whole ledger. The end state is not enough.
- Test it on an oracle, a robot that does nothing, and one failure for each
  rule. If a bad attempt passes, change the rule and rerun every case.
- An oracle may solve only some starts. Say which. The verifier never reads it.

## Test a coding agent

- Give the agent a folder of its own: the instruction, the pictures it shows
  and the env. Leave out `verifier.md`, `score.py`, `verifier.py`, `oracles/`
  and any README that describes them.
- Score its policy in a container that the agent never enters. Run the policy
  in its own process, as a user that cannot read the task or the ledger.
- Keep the bundle private while the answers matter. To share the task, publish
  the agent's folder as a bundle of its own.

Tasks for agents without a robot can use Harbor's own format. Use the
`dreamlake-harbor` skill for those.

[Publish](publish.md) the bundle when the user asks. See the
[manifest fields](../reference/docs-bundles-reference.md#common-fields).

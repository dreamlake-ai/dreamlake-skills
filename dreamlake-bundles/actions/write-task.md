# Write a robot task

Keep everything about a task in one folder: what the robot must do, how it is
scored, and policies that solve it. The robot, scene and starting positions go
in a `kind: env` entry, whose folder holds an `env.py`. A complete small example to
copy is on https://docs.dreamlake.ai/bundles/robot-tasks/.

```text
<anywhere>/<task>/
├── instruction.md    # what the agent is told
├── figures/          # pictures both texts show
├── verifier.md       # when an attempt passes, in words
├── score.py          # optional: runs in the simulation, after every step
├── verifier.py       # optional: runs once, at the end
└── oracles/<name>.py # optional: policies that solve it
```

Only the two text files are required to write the task down. To score a policy,
`vuer-lab` needs `score.py` and `verifier.py` too. An older task with one
`tests/verifier.py` still runs, but do not write a new one that way.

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
| Holds | `class Score` with `needs`, `__init__(scene)`, `step(scene, ledger)` | `verify(ledger)`, which returns the verdict and a reason |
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

- The agent gets what you hand it, and nothing else: `instruction.md`, the files
  it links and the env. `vuer-lab --bundle . --task <task> handout OUT` makes
  that folder. While its policy runs, it gets only observations.
- Start the name of anything else that must stay hidden with `verifier` or
  `answer`, such as `answers.yaml`. `verifier.py` can read it, and `handout`
  never copies it. `score.py` and `oracles/` are hidden too.
- Score its policy in a container that the agent never enters, as root and
  without a network: `vuer-lab --bundle . --task <task> evaluate policy.py
  --out runs/1`. The policy then runs as a user without rights. Close the bundle's
  files to other users.
- Keep the bundle private while the answers matter. To share the task, publish
  the agent's folder as a bundle of its own.

## Run it and show the result

```bash
vuer-lab --bundle . --task <task> check                 # nop must fail, oracles should pass
vuer-lab --bundle . --task <task> evaluate oracle --episodes 20 --out runs/1 \
  --dash <namespace>/<project>                          # one Dash run for each start
vuer-lab --bundle . --task <task> verify runs/1         # judge again after a new limit
vuer-lab upload runs/1 <namespace>/<source>             # a heatmap of all starts
```

After publishing, [score a policy on new starts](score-policy.md) with one command.

`--dash` works only together with `--out`. Dash and the upload need the `dl` command and
a login. Use `vuer-lab[eval,dash]` 0.2.4 or newer.
On a DreamLake machine in GitHub Actions, leave out `--out`, `--dash` and the upload:
the results are kept by themselves. See the `cicd` action of `dreamlake-lakeshore`.

To control the simulation from another computer, set `VUER_ENV_TOKEN` and run
`vuer-lab --bundle . --task <task> serve`. It listens on 127.0.0.1 only, so use an SSH
tunnel. The client gets what a policy may see and no verdict: score with `evaluate`.

To score a policy that runs on another computer, run `vuer-lab act policy.py` there, with
the same `VUER_ENV_TOKEN`, and give its address to the evaluation:
`vuer-lab --bundle . --task <task> evaluate wss://HOST:8768 --out runs/1`. Outside
127.0.0.1, `act` needs `--host`, `--cert` and `--key`. Give the policy's files to `act` with
`--input`. The simulation, the ledger and the verdict stay with the evaluation.

These tasks are not Harbor tasks. Tasks for agents without a robot can use Harbor's own format. Use the
`dreamlake-harbor` skill for those.

[Publish](publish.md) the bundle when the user asks. See the
[manifest fields](../reference/docs-bundles-reference.md#common-fields).

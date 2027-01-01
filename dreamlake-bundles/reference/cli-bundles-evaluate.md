<!-- generated from https://cli.dreamlake.ai/bundles/evaluate.md at 0.226.0 b15fc661; do not edit -->

# Score a policy on a robot task

`dl bundle run` takes a robot task from a bundle and a policy from your computer. It draws new
starts, runs them on your team's compute, and shows how many the policy passed.

Your computer needs a login and [uv](https://docs.astral.sh/uv/getting-started/installation/).
It needs no simulator, no GPU and no Python package.

```bash cli-help="bundle run"
dl bundle run 'my-team/arm-tasks@3#cube-lift' oracle                   # the task's own solution
dl bundle run 'my-team/arm-tasks@3#cube-lift' policy.py --episodes 100
dl bundle run 'my-team/arm-tasks@3#cube-lift' policy.py --input checkpoint=model.pt --config run.yaml
```

```text
Getting my-team/arm-tasks@3#cube-lift and Vuer Lab
cube-lift-7f3a91c2: 100 starts in 20 runs on my-team/production
100 of 100 starts done
Evaluation  cube-lift-7f3a91c2
Task        my-team/arm-tasks@3#cube-lift
Policy      policy.py  sha256:be74c7b89881…
Starts      drawn at random
Score       87 of 100 starts passed, 87% (95% interval 79% to 92%)
Failed      not_held_above_table 13
Page        https://dreamlake.ai/me/sources/evaluations/cube-lift/cube-lift-7f3a91c2?view=visualize
```

The page has one square for each start. Click one to see its numbers and to play it back.

Find tasks with `dl bundle entries <ns/bundle> --kind task`. A task that can be scored this way has an
`instruction.md` and a `verifier.py`. See [Robot tasks](https://docs.dreamlake.ai/bundles/robot-tasks)
for how to write one.

## The policy

`<policy>` is one of these:

- a `.py` file with a class `Policy`. Each start gets a new one, and the step
  calls it with an observation. It can use NumPy, MuJoCo and PyTorch
- `oracle`, the solution that the task brings. Use it to check the task
- `nop`, which does nothing. A good task gives it 0%

Give the policy its other files with `--input NAME=FILE`. They arrive as arguments of `Policy`, as
paths. Repeat the option for several files.

The policy runs as a user without rights. It cannot read the task, the starts or the score. It can
reach the internet.

## Which starts

Without an option, 20 starts are drawn when you enter the command. So a policy cannot know them
by heart. `--episodes` sets the number, at most 1000.

To compare two policies, give both the same starts with `--seeds 7,11,13`. The result then says
`given` instead of `drawn at random`.

## Which machines

The starts are split into at most 20 runs of 5 or more starts. Fewer starts are left for the last one.
Without `--config` they use the compute that `dl lakeshore use` has chosen. Each run gets 4 CPUs,
8 GiB and an hour.

A run config sets something else. It is a file on your computer, and not part of the bundle:

```yaml
# run.yaml
compute: my-team/production
resources: {cpu: 8, memory: 16GiB, gpu: 1}
timeout_s: 600
```

| Key | Meaning |
| --- | --- |
| `compute` | The compute, as `namespace/connection`. `dl lakeshore list` shows yours. |
| `resources` | `cpu`, `memory`, `gpu` and `disk` of each run. |
| `timeout_s` | The time limit of each run, in seconds. |
| `priority` | Which runs go first if they have to wait. |

## Wait, go on later, or stop

You need not wait for the score. `Ctrl-C` stops only the waiting, and `--detach` does not start it.
Runs that have begun go on without your computer. Later, `result` waits for the rest, starts lost
runs again and fills the page. Until then the page says "Not finished".

```bash cli-help="bundle result"
dl bundle result cube-lift-7f3a91c2
dl bundle result cube-lift-7f3a91c2 --json    # every start, for a program
```

```bash cli-help="bundle cancel"
dl bundle cancel cube-lift-7f3a91c2
```

`result` works on every computer with your login. `cancel` is final: to start again, use a new name.

Choose a name with `--name`. The same command with the same name finds its evaluation again and
starts nothing twice. With another policy, task or run config it is refused.

| Exit code of `run` and `result` | Meaning |
| --- | --- |
| 0 | Every start has a result, whatever the score is. With `--detach`: the runs are submitted. |
| 1 | Starts are without a result, or the command could not run |
| 130 | You stopped the waiting with `Ctrl-C` |

## When something fails

- **A policy that raises an error, hangs or takes all the memory** has failed that start. The
  result says so and quotes the first error.
- **A run that the platform lost** is tried again a few times while you wait.
- **A run that used up its time or its disk** is not tried again, and none of its starts has a
  result. Then there is no score, only the results of the other runs. Raise the limits in the run
  config, and use a new name.

## Where everything is

| Source in your namespace | What is in it |
| --- | --- |
| `evaluations` | One folder for each evaluation, with its page, its numbers and the policy |
| `evaluation-files` | The record of each evaluation, the bundle, the policy, its inputs, and what each run left. `result` and `cancel` need it. |

The first evaluation makes both, and makes them private.

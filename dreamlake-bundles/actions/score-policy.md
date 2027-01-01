# Score a policy on a published task

```bash
dl bundle run 'my-team/arm-tasks@3#cube-lift' oracle                     # first: can the task be solved?
dl bundle run 'my-team/arm-tasks@3#cube-lift' policy.py --episodes 100   # then the policy
```

This runs on the team's compute. The user's computer needs `dl` 0.226.0 or newer and
[uv](https://docs.astral.sh/uv/getting-started/installation/), and no simulator.
Limits and options are in the [CLI reference](../reference/cli-bundles-evaluate.md).

1. Ask which policy to score, and whether it needs a model file. See
   [the policy](../reference/cli-bundles-evaluate.md#the-policy).
2. Choose the compute: `dl lakeshore use my-team/production`, or a
   [run config](../reference/cli-bundles-evaluate.md#which-machines). Ask before you use a team's GPUs.
3. Run `oracle` first. If it does not pass, the task or the compute is the problem, not the policy.
4. Report the score with its interval and its page, and say how many starts were drawn.

- **Compare two policies:** give both the same starts with `--seeds`. Starts drawn at random
  differ each time, so a policy cannot know them by heart.
- **Long evaluations:** add `--detach`, and later run `dl bundle result <name>`, also on another
  computer. Use `dl bundle cancel <name>` to end one. That is final: the same name cannot go on.
- **Interrupted or unsure:** send the same command with the same `--name`. It finds the
  evaluation again and starts nothing twice.
- **Starts without a verdict:** `result` tries lost runs again. A run that used up its time or its
  disk is not tried again. Give it more in the run config, under a new name.
- **A changed task:** only published versions are accepted. [Publish](publish.md) first, or test
  the folder with `vuer-lab evaluate`, as in [Write a task](write-task.md#run-it-and-show-the-result).

The results stay private, in the Source `evaluations` of the user's namespace.

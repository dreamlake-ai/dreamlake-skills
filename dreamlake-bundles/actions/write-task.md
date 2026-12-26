# Write a robot task

Write the task as text and pictures. Leave the robot, scene and starting
positions to a `kind: env` entry, whose folder holds an `env.py`.

```text
tasks/<task>/
├── instruction.md    # what the robot is told
├── verifier.md       # what counts as done
├── figures/          # pictures both files show
└── tests/
    └── verifier.py   # optional: the checks as code
```

Only the two text files are required. `tests/` follows the layout of a Harbor
task.

1. **Write `instruction.md`.** State the goal and any limit the policy will be
   judged on. Describe entities and results. List steps only when the steps
   themselves are required. A longer procedure can be a linked file.
2. **Write `verifier.md`.** Say what must be true at the start, then what must
   be true for a pass. Plain words are enough. Add a number only when the job
   depends on it.
3. **Add pictures.** Show the start, the finished result, and a good attempt
   next to a failed one. Use a 3D embed when the scene is published. Caption
   each one with what must match and what may differ. If a picture cannot be
   made, say which one is missing.
4. **Open every picture and compare it with the text.** Look for flipped,
   cropped or outdated images.
5. **Declare the entry** with `"kind": "task"` and `"uses": ["tasks/<task>/"]`,
   then run `dl bundle check './<bundle>#<task>'`.

## Write the verifier code

When the user wants the checks as code, write `tests/verifier.py` from
`verifier.md`.

- Put each limit that the text leaves open in a named constant at the top.
  Report these choices to the user.
- Test it on a good attempt, a robot that does nothing, and one failure for
  each rule. If a bad attempt passes, change the limit or the rule and rerun
  every case.
- If a rule is about order, check the whole attempt. The end state is not enough.
- If a vision model judges a check, pin the model and prompt with the code.
- Do not show this code to the agent that writes the policy.

## Score coding agents with Harbor

Harbor runs each attempt in a container. When the user wants this, add its
files to the same folder:

| File | Holds |
| --- | --- |
| `task.toml` | Time limits and resources |
| `environment/Dockerfile` | The container the agent works in |
| `tests/test.sh` | Runs the agent's policy with `tests/verifier.py` and writes the score to `/logs/verifier/reward.txt` |
| `solution/solve.sh` | A reference answer that passes |

Keep the checks out of `environment/`, or the agent can read them. Run the
reference answer first: it must pass. An attempt that does nothing must fail.
Use the `dreamlake-harbor` skill to publish and run the benchmark.

[Publish](publish.md) the bundle when the user asks. See the
[manifest fields](../reference/docs-bundles-reference.md#common-fields).

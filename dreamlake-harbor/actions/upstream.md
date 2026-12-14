# Run a public dataset

```sh
dl --version
dl harbor --version
dl harbor dataset list --page 1 --limit 5 --json
dl harbor download "$DATASET_REF" --output-dir "$TASK_DIR"
dl harbor run -d "$DATASET_REF" -a oracle -e "$SANDBOX" --jobs-dir "$JOBS_DIR" --job-name "$JOB_NAME"
```

Use the public registry route when the user asks for an upstream Harbor benchmark.
Verify that the installed command opens the upstream menu and that the requested
sandbox is available to the caller. Select a digest-qualified dataset reference.
Inspect its public instructions, resources and verifier before launching. Choose
an agent and model from the user's request or use the provided reference solution
for an authorized baseline. Record the exact dataset, agent, model and sandbox
with the job ID, trial count, reward and errors.

For a backend comparison, keep the dataset pin, agent, model and trial count
fixed. Run each selected environment under a distinct job name. A configuration
that parses or an account that appears in a provider list only establishes that
step. Claim a scored execution after inspecting the verifier and terminal job
receipt. Report a missing account or unsupported adapter with the environments
that actually produced scores.

For a DreamLake namespace release and enrolled worker, follow
[Run a benchmark](run.md). For a missing executable, use the installation
procedure in dreamlake-cli and inspect the upstream command's help.

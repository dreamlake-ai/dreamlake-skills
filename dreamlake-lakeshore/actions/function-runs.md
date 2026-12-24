# Run a Python function on a remote GPU with DreamLake data

The user has Python code on their computer and data in a DreamLake Source. The
function runs on a machine of the namespace's connected Lakeshore, and its value
comes back. No host enrollment, queue setup, image or data copy is needed. Facts,
limits and error lists are in
[Function runs](https://docs.dreamlake.ai/lakeshore/function-runs); read that page
first, and do not guess a parameter that it does not list.

1. Check the setup. The second command fails if the SDK is too old; then run
   `pip install -U dreamlake-lakeshore` in the user's environment. If nobody is logged
   in, use the `setup` action of `dreamlake-cli`.

   ```bash
   dl namespace status
   python -c "import dreamlake.lakeshore as dls; dls.Source"
   ```

2. Find the exact path. Do not guess it, and do not download the data first.

   ```bash
   dl source list --namespace NAMESPACE
   dl source browse --source SOURCE --namespace NAMESPACE [FOLDER]
   ```

3. Write the script. Import heavy packages inside the function. Ask for what the
   function really needs: no `gpu` for CPU work, a GPU type only if the model needs it,
   and a `timeout_s` that stops a hanging run.

   ```python
   from pathlib import Path
   import dreamlake.lakeshore as dls

   data = dls.Source("NAMESPACE/SOURCE")
   cfg = dls.RunConfig(resources={"cpu": 4, "memory": "32GiB", "gpu": 1}, timeout_s=600)

   @dls.udf(queue="default", config=cfg)
   def stats(path: Path) -> dict:
       import numpy as np, torch
       x = torch.from_numpy(np.load(path)).float().cuda()
       return {"mean": x.mean().item(), "shape": list(x.shape)}

   if __name__ == "__main__":
       print(stats.remote(data / "PATH/IN/SOURCE.npy"))
   ```

   For a missing package use `run_setup=["pip install -q NAME"]`. For several files pass
   `data / "folder"` or `data.glob("*/x.npy")`. The user's own modules are sent
   automatically.

4. Try it on one small file, then run the real input. Keep the process alive until the
   run has started, also with `.submit()`: only this login can renew the download links.

   ```bash
   DREAMLAKE_LOG=info python SCRIPT.py
   ```

   Note the run ID from the `submitted` line.

5. Report the run ID, the returned value and the time it took. "Submitted" is not
   "finished".

## When it fails

- An error with a remote traceback is an error in the function. Fix the code and run
  again. The log is `python -m dreamlake.lakeshore.run_logs RUN_ID`.
- An error without a run ID came before the submit; nothing ran. The message names the
  Source, the login or the code folder to fix.
- Match other errors with
  [the tables](https://docs.dreamlake.ai/lakeshore/function-runs#when-something-goes-wrong).
  For `OutOfMemory` or `Unsatisfiable` change `resources`; do not repeat the same call.
- `WorkerLost`: the function may have run in part. If it changes something outside,
  check that before you submit again.
- The run stays queued: all machines are busy, or no machine serves that queue name. Use
  `default` unless the owner named another queue. Stop a run that is no longer needed
  with `dls.cancel(RUN_ID)`.

## Stop and ask

- `NoLakeshore` or no permission on the Source: tell the user who has to act. Do not
  create a connection, switch the namespace or set `LAKESHORE_URL` to get around it.
- The function needs a secret. Secrets are not supported yet; never put one in `env`, in
  the code or in an argument.
- The result is over 8 MiB, or the user wants files written back to a Source. The
  function has no DreamLake login. Return a smaller value, or upload from the user's
  computer with the `data` action of `dreamlake-cli`.

## Older code

`dl launch` and `dl runnable execute` are switched off, and `runner`, `docker`, `kube`,
`image` and `host_setup` were removed from `RunConfig`. Do not look for a flag that
brings them back;
[change the code](https://docs.dreamlake.ai/lakeshore/function-runs#change-from-the-older-options).
To run a command on one particular host, use
[`dl run --target`](../reference/cli-runs.md).

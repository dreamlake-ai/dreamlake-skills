# Run a Python function on a remote GPU with DreamLake data

The user has Python code on their computer and data in a DreamLake Source. The
function runs on a machine of the [chosen compute connection](#choose-the-compute), and its value
comes back. No host enrollment, queue setup, image or data copy is needed. If each step
depends on the output of the last one, use a [sandbox](sandboxes.md) instead. Facts,
limits and error lists are in
[Function runs](../reference/docs-lakeshore-function-runs.md); read that page
first. The parameters are in the [Python API](../reference/docs-lakeshore-python-api.md);
do not guess one that is in neither page.

1. Check the setup. The second command prints the version of the SDK. If it fails or
   prints less than 0.6.4, run `pip install -U dreamlake-lakeshore` in the user's
   environment. The first one names the compute connection in use, or the default
   namespace if none was chosen. It needs CLI 0.209.0+; if the command is unknown, run `dl self-update`. If nobody
   is logged in, use the `setup` action of `dreamlake-cli`.
   In a personal namespace, the user can start runs. In an organization, these people can:
   its owners, a member who added the connection as a member, and all other members if an
   owner [lets them](#let-members-start-runs). The user can also use a connection that another
   namespace [shares](lakeshore.md#share-a-connection-with-another-namespace) with theirs.

   ```bash
   dl lakeshore status
   python -c "import dreamlake.lakeshore as dls; print(dls.__version__)"
   ```

2. Find the exact path. Do not guess it, and do not download the data first.

   ```bash
   dl source list --namespace NAMESPACE
   dl source browse --source SOURCE --namespace NAMESPACE [FOLDER]
   ```

3. Write the script. Import heavy packages inside the function. Ask for what the
   function really needs: no `gpu` for CPU work, a GPU type only if the model needs it,
   more `memory` than the default (2 GiB, with a GPU 16 GiB) for training without a GPU or
   large data in memory, less `disk` than the default of 50 GiB for many small runs at the
   same time or a machine with a small disk,
   and a realistic `timeout_s`, a little above the expected time: it stops a hanging run,
   and DreamLake plans with it when a large run can start.

   ```python
   from pathlib import Path
   import dreamlake.lakeshore as dls

   data = dls.Source("NAMESPACE/SOURCE")
   cfg = dls.RunConfig(resources={"cpu": 4, "memory": "32GiB", "gpu": 1}, timeout_s=600)

   @dls.udf(config=cfg)
   def stats(path: Path) -> dict:
       import numpy as np, torch
       x = torch.from_numpy(np.load(path)).float().cuda()
       return {"mean": x.mean().item(), "shape": list(x.shape)}

   if __name__ == "__main__":
       print(stats.remote(data / "PATH/IN/SOURCE.npy"))
   ```

   - Missing package: `run_setup=["pip install -q NAME"]`.
   - A system package: [root](root.md), or an image that has it if many runs need it.
   - Another PyTorch, or a container image that the user names, public or private:
     [own images](own-images.md).
   - A token, for example of Hugging Face or Weights & Biases: [secrets](secrets.md). Never put one
     in `env`, `run_setup`, a `pip install` link, an argument, the code or a file.
   - A uv project, or a Python version other than 3.11 to 3.14: `uv` is in the container.
     Call `uv run --frozen main.py` in the function, as in
     [projects with uv](../reference/docs-lakeshore-function-runs.md#projects-with-uv).
   - Several files in one run: `data / "folder"` or `data.glob("*/x.npy")`. One run for
     each file: `for value in stats.map(data.glob("*/x.npy"))`.
   - A script that exists already needs no change:
     [start it from a function](../reference/docs-lakeshore-function-runs.md#start-a-script-that-you-already-have).
   - Work that must not run twice, for example when the program is started again or repeats a
     submit: give it a key, `stats.submit(file, _key="PROJECT/WHAT-DIFFERS")`. A second submit
     with the same key returns the first run, even with other arguments. This needs SDK 0.13.0;
     an older one starts a new run every time. See
     [one run for each key](../reference/docs-lakeshore-function-runs.md#one-run-for-each-key).
   - Start runs under `if __name__ == "__main__":` or in a function, never at the top level
     of a module that the program imports: the run imports it too and fails there.
   - The user's project is sent automatically. Leave files out with `code: exclude:` in
     `.dreamrc`. A folder without Git, `pyproject.toml`, `setup.py` or `.dreamrc`, such as a
     repository from a ZIP file, is no project: a line says that its files stay behind. Then
     run `git init` there, if the user agrees.
   - Let the function save results in the project or in a `dls.Output`, not in `/tmp`, which
     is not kept. Let it download data sets to `/tmp`: in the project they are kept with
     every run.

4. Try it on one small file, then run the real input. Keep the process alive until the
   run has started, also with `.submit()`: only this login can renew the download links.

   ```bash
   DREAMLAKE_LOG=info python SCRIPT.py
   ```

   Note the run ID from the `submitted` line.

5. Files that the function wrote are kept in a private Source of the user. Get them with
   `dls.outputs(RUN_ID)`, which waits until they are saved. `.folder.download()` writes to
   `downloads/`. If you choose another folder, take a new one, never the one with the
   user's scripts. To go on from a checkpoint, pass its Source path to the next run. A
   function that saves over it copies it into the project with `shutil.copy` first.
6. Report the run ID, the returned value, where the files are and the time it took.
   "Submitted" is not "finished".

## When it fails

- An error with a remote traceback is an error in the function. Fix the code and run
  again. The log is `python -m dreamlake.lakeshore.run_logs RUN_ID`; add
  `--compute NAMESPACE/CONNECTION` if the code chose the compute.
- An error without a run ID came before the submit; nothing ran. The message names the
  Source, the login or the code folder to fix.
- Match other errors with
  [the tables](../reference/docs-lakeshore-function-runs.md#when-something-goes-wrong).
  For `OutOfMemory` or `Unsatisfiable` change `resources`; do not repeat the same call. If
  the message says `no compute node in this namespace`, that does not help: tell the user
  that an owner has to [set one up](lakeshore.md#compute-nodes-machines-that-run-functions).
  The line `a process of the run was killed` in another error, such as `exit status 137`,
  means too little `memory` as well.
- Files are missing: `not kept, because it is in /tmp` at the end of the output names them.
  Change where the program saves and run again. After the line `files that your functions
  write are not kept`, the files of each run are lost until a line says `kept again`: solve
  the reason that it gives before a long run.
- `SecretError`: see [secrets](secrets.md#when-it-fails).
- The program stopped during a submit and nobody knows whether the run started: with a key,
  `dls.find_run(KEY)` returns its ID, or `None`. A key stays used after a failed or cancelled
  run; to try again, take a new one.
- `WorkerLost`: the function may have run in part. If it changes something outside,
  check that before you submit again.
- The run stays queued: a line on stderr says why. All machines are busy, or no node
  serves that queue name; such a run never starts. Name no queue, so that the run goes to
  `default`, unless the owner named another one: `@dls.udf(queue="NAME", config=cfg)`. Stop
  a run that is no longer needed with `dls.cancel(RUN_ID)`.
- The line says `is being freed for this run`: the run needs a lot and has waited 5 minutes,
  so a machine is kept free for it. The time in the line is an estimate. Do not cancel and
  submit again; that starts the wait again.
- The line says `has room, but is being freed for run …`: a larger run goes first there. The
  run starts on another machine or later. A shorter `timeout_s`, if it is true, or smaller
  `resources` can let the next run in earlier.
- The user wants a run to go before others that wait: `dls.RunConfig(..., priority=5)`, or for
  one call `f.remote(x, _config={"priority": 5})`. It needs SDK 0.6.3, takes whole numbers
  (default 0, higher goes first) and stops no run that has started. Raise it only if the user
  asks. It does not get a run past a machine that is being freed for a larger one.
  Members who start runs because an owner allows it can use 0 or below; above it the
  submit is refused, and `_config={"priority": 0}` overrides what the function declares.
  Suggest `-1` for a large batch that can wait.
- A `TypeError` says that the run succeeded and names a module that is not imported: if
  the user knows the module, import it in the program and call `dls.result(RUN_ID)`. Do
  not run the function again.
- A `TypeError` before the submit says that a class came out of a result: the program
  passes on a value from `dls.result(RUN_ID)`. Name that class in the function, for example
  `def train(state: State)`, if its code and the global variables that it uses may go to
  the run. Do not get around it with a pickle: an object that the program pickles itself,
  or that a library such as joblib passes to another process, counts as the user's own
  when it is loaded again. Do that only with results of functions that the user trusts;
  otherwise read the result in the new program with `dls.result(RUN_ID)`.
- `SourcePermissionDenied` for a path that came out of a result: ask the user whether the
  function may have this data. Only then write that path as `dls.Source("…")` in the
  program. Never build a Source path from the text of a result to get around the check.

## Choose the compute

Functions run on the compute connection of the default namespace unless another one is
chosen. Never switch the default namespace (`dl su`) for this: it also changes where files go
and what every other command works on. If the user names a cluster, use one of these:

```bash
dl lakeshore list --namespace NAMESPACE       # the connections there
dl lakeshore use NAMESPACE/CONNECTION         # .dreamrc of the repository, else the login
dl lakeshore use --global NAMESPACE/CONNECTION
```

- A `.dreamrc` is usually committed, so the choice in it applies to the user's colleagues too.
  Ask before you write there, or use `--global`.
- For a function that belongs on one cluster: `dls.RunConfig(compute="NAMESPACE/CONNECTION")`,
  or for one call `f.remote(x, _config={"compute": "NAMESPACE/CONNECTION"})`. The code counts
  before the saved choice.
- Another namespace may [share a connection](lakeshore.md#share-a-connection-with-another-namespace)
  with the user's. The code and the data then go to machines of other people, whose members can
  read the log. Ask before you choose it.
- Files without a `dls.Output` go to the default namespace, wherever the function runs.
- For a run of another program that chose the compute in its code, name it:
  `dls.result(RUN_ID, compute="NAMESPACE/CONNECTION")`; `dls.logs`, `dls.outputs` and
  `dls.cancel` take it too.

## Stop and ask

- `NoLakeshore`, `NOT_SUPPORTED`, or no permission on the Source: tell the user who has to
  act. Do not create a connection, choose another one or set `LAKESHORE_URL` to get
  around it.
- `NOT_ALLOWED`: the user can read runs here, but not start them. The message says who can
  change that and with which command. Pass both on to the user, and do not choose another
  connection without asking.
- `RUN_NOT_FOUND`: there is no such run on this connection, or somebody else started it. See
  [choose the compute](#choose-the-compute) if it may be on another one. Members can wait for,
  read and cancel only their own runs. For another one, the user has to ask that person or
  an owner.
- `QUEUE_NOT_ALLOWED` or `NOT_ALLOWED_FOR_MEMBERS`: a member asked for more than members
  may have. The message names it. Leave it out, or ask an owner to start this run.
- The function needs a secret on compute that other people use: see
  [who can read it](secrets.md#stop-and-ask).
- The data or the output is confidential. In an organization every member can read logs,
  errors, setup commands, the names in `env` and `secrets` and the names of the input files. This is about
  the namespace whose compute runs the function. Its owners also read results and can reach the input files on the worker machine. The owners of the
  default namespace can read kept files. Tell
  the user before the first run, and print no data that others should not see. See
  [who can see your runs](../reference/docs-lakeshore-function-runs.md#who-can-see-your-runs).

## Let members start runs

An owner decides this for each connection (CLI 0.204.0+). Switch it on only if the user is
an owner and asks for it: members' code then runs on the organization's machines.

```bash
dl lakeshore list --namespace NAMESPACE
dl lakeshore update CONNECTION --members-may-run on --namespace NAMESPACE
dl lakeshore show CONNECTION --namespace NAMESPACE
```

`show` prints the setting. With `off`, members start no new runs; those that they
submitted go on, and they can still cancel them. The connection must be a management
connection that an owner added. The limits for members are in
[Let members start function runs](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#let-members-start-function-runs).

## Older code

`dl launch` and `dl runnable execute` are switched off, and `runner`, `docker`, `kube` and
`host_setup` were removed from `RunConfig`. Do not look for a flag that brings them back;
[change the code](../reference/docs-lakeshore-function-runs.md#change-from-the-older-options).
`image` in the code is fine if the image [has what a function needs](own-images.md). In a
`.dreamrc`, `image` and all of the removed fields are errors.
To run a command on one particular host, use
[`dl run --target`](../reference/cli-runs.md).

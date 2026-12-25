<!-- generated from https://docs.dreamlake.ai/lakeshore/function-runs.md at 0.1.397 f6a84498b; do not edit -->

# Function runs

  Write a Python function on your own computer. Pass it a file that is already in
  DreamLake. It runs on a remote GPU, prints its output in your terminal, and
  returns its value to your program.

Your computer needs no GPU and no Docker, and it does not have to be registered as
a host. You do not create a queue, copy the data or commit your code first.

## Before you start

- **Python 3.11 to 3.14.** The function runs with the version you start it from.
- **`dreamlake-lakeshore` 0.6 or later.** Older versions do not have function runs.
- **A DreamLake account and a namespace with compute.** An owner adds compute to a
  namespace once, with [Connect Lakeshore to DreamLake](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake).
- **The right to start runs.** Owners of an organization have it in its namespace, and
  everybody has it in their own personal namespace. Other members of an organization can
  only look, except on a compute connection that they added themselves; ask an owner.
- **A file in a [Source](https://docs.dreamlake.ai/sources)** that you may read.

Submitting is tested on Linux. macOS and Windows are not tested yet.

## 1. Install and log in

You do this once. Skip the first line if you already have `dl`.

```bash file="terminal"
curl -fsSL https://dl.dreamlake.ai/install.sh | bash
dl login --no-nymph                  # --no-nymph: do not set up this computer as a worker
dl --global su <namespace>           # the namespace that has the compute
pip install -U dreamlake-lakeshore   # 0.6.1 or later
```

## 2. Find your file

```bash file="terminal"
dl source list --namespace <namespace>
dl source browse --namespace <namespace> --source <source-name>
```

`browse` shows one level. Add a folder at the end of the command to look inside it.

## 3. Run a function on it

Save this as `first_run.py`. Change two things: the Source in `dls.Source(...)` and
the path in the last line. The example expects a `.npy` file with numbers.

```python file="first_run.py"
from pathlib import Path
import dreamlake.lakeshore as dls

data = dls.Source("my-team/robot-logs")          # "namespace/source-name"
cfg = dls.RunConfig(resources={"cpu": 4, "memory": "32GiB", "gpu": 1}, timeout_s=600)

@dls.udf(config=cfg)
def stats(path: Path) -> dict:
    import numpy as np, torch
    print("GPU:", torch.cuda.get_device_name(0))
    x = torch.from_numpy(np.load(path)).float().cuda()
    return {"mean": x.mean().item(), "std": x.std().item(), "shape": list(x.shape)}

if __name__ == "__main__":
    print(stats.remote(data / "run-042/actions.npy"))
```

```bash file="terminal"
python first_run.py
```

First you see where the run goes, then what the function prints while it runs, and then
the value it returned:

```text
dreamlake: using your DreamLake login: runs go to the compute connection 'main' of the namespace 'my-team' (…)
GPU: NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition
{'mean': 0.0131, 'std': 0.4555, 'shape': [50000, 14]}
```

The very first run also says that a private Source was created for the
[files that your functions write](#files-that-a-function-writes).

`numpy` and `torch` are imported inside the function, so you do not need them on
your own computer. The function gets a normal `pathlib.Path`; the file is already
there when it starts.

To see what the platform does and how long each step takes, set `DREAMLAKE_LOG`:

```bash file="terminal"
DREAMLAKE_LOG=info python first_run.py
```

```text
… INFO  run=01MAM2ZY3H763FQTGN4XHH92KA submitted to queue default in 78 ms: cpu=4 memory=32768MiB disk=51200MiB gpu=any:1 …
[dreamlake] queued 0.2 s, starting on gpu-1
[dreamlake] inputs 0.0 s (cached)
[dreamlake] container 0.2 s
GPU: NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition
[dreamlake] function 1.4 s (peak memory 340.0 MiB)
[dreamlake] succeeded, 2.4 s in total
```

`01MAM2Z…` is the **run ID**. Every error ends with it. Keep it if you want to ask
for help or read the log later.

## Say what the function needs

Set `resources` in `RunConfig`. Every key is optional.

| Key | Values | Default |
| --- | --- | --- |
| `cpu` | Cores: `4`, `0.5` | `1` |
| `memory` | `"32GiB"`, `"512MiB"` | `"2GiB"`, with a GPU `"16GiB"` |
| `disk` | Space for temporary files: `"100GiB"` | `"50GiB"` |
| `gpu` | `1`, a type such as `"H100"`, or a type and a number: `"H100:2"` | `0` |

- `gpu: 1` can be any type of GPU. Name the type if your model needs a large one.
- Ask for more `memory` to train without a GPU, or to load large data into memory.
- A machine reserves `disk` for every run. For many small runs at the same time, or on a
  machine with less than about 100 GiB of disk, ask for less, for example `"disk": "5GiB"`.
- `timeout_s` limits the function itself. The default is 600 seconds. Waiting for a
  GPU and downloading the data do not count.
- `run_setup` is a list of shell commands that run before the function.
- `env` sets environment variables.

> **Warning:** There is no way to give a function a secret yet. Do not put a token or a password into
>   `env` or `run_setup`, also not into the link of a `pip install`. Both are stored with the
>   run and [your colleagues can read them](#who-can-see-your-runs). Arguments, code and files
>   are not a safe place either. Use packages, models and data that need no token, or copy
>   them into a Source first.

## Pass data

```python
data = dls.Source("my-team/robot-logs")           # reads nothing yet

one_file.remote(data / "run-042/actions.npy")     # gets a Path
one_folder.remote(data / "run-042")               # gets a Path to a folder
many_files.remote(data.glob("run-*/actions.npy")) # gets a list of Paths
```

A Source path can also be inside a list, a dictionary or a dataclass. The files are
read-only. Before it submits, the SDK checks that they exist and that you may read them.

A function can return a Source path. Your program can pass it to the next run only if you
have written the same path, or a folder above it, in the program yourself. Otherwise a
function could reach data that you never gave it. The error is `SourcePermissionDenied` and
says what to write if the run may have the data.

DreamLake storage, S3-compatible storage, Dropbox, GitHub and public Hugging Face
repositories work. Foxglove, Google Drive, and private or gated Hugging Face
repositories do not.

## Start a script that you already have

The files of your project lie around the function, and it starts in your working
directory. So the script needs no change:

```python file="submit.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(resources={"gpu": 1, "memory": "16GiB"}, timeout_s=7200)

@dls.udf(config=cfg)
def script(*args: str) -> None:
    import subprocess, sys
    subprocess.run([sys.executable, "train.py", *args], check=True)

if __name__ == "__main__":
    script.remote("--steps", "1000")
```

Save it in the same project as `train.py`. The output appears live, the run fails when the
script fails, and the files that the script writes are kept.

## Files that a function writes

They are kept in DreamLake, also when the run fails or is stopped. You change nothing in
the code:

```python
run_id = script.submit("--steps", "1000")
dls.result(run_id)
files = dls.outputs(run_id)          # waits until the files are saved
files.folder.download("results")     # results/script-1/runs/model.pt
```

- **What:** every file that is new or changed in your project folder and in `/workspace`.
  Up to 10,000 files of up to 10 GiB each.
- **Not `/tmp`.** Some programs save their checkpoints there. Give them a folder in the
  project, or a `dls.Output`. If the function leaves 1 MiB or more in `/tmp`, the end of the
  output names the folders and their sizes. Temporary files of tools can be among them.
- **Not hidden files** directly in the project folder or in `/workspace`. Further down they are
  kept, for example `.hydra` in a result folder. Never kept: `.git`, `.venv`, the packages in
  other virtual environments, `__pycache__`, hidden caches, credentials such as `.env`, `.ssh`
  and `.aws`, and what `run_setup` made. Your own files next to those packages are kept.
  A conda environment is not recognized and would be kept: create it in `/tmp`.
- **Data sets that the function downloads** into the project are kept too, again for every run.
  Let it download them to `/tmp`.
- **Where:** in your Source `function-files-<your name>`, in a new folder for each run. The
  output of the run names it. The start time in the name is UTC.
- **If DreamLake does not answer,** a submit without a `dls.Output` waits up to a minute for it,
  and then sends the run although its files will not be kept. A line on your terminal says so,
  and a later one says from which run on files are kept again.
- **To choose the place**, pass `dls.Output("my-team/experiments/ppo")` as an argument. The
  function gets the path of an empty folder, and everything in it is kept. The Source must
  exist and you need the right to edit it.
- The files are Source paths. Pass one to the next run to go on from a checkpoint. The
  input file itself is read-only. A function that saves over it copies it into the project
  first, with `shutil.copy` or `cp`.
- Without a folder, `download()` writes to `downloads` in the current folder. A new
  `downloads` gets a `.gitignore`, so its files are not sent along with your next run.
- If you choose the folder, take one of its own, not the one with your scripts. Python could
  import a downloaded `.py` file there.
- `RunConfig(keep_files=False)` turns this off. Then the files are deleted after the run.

## Many inputs

`.map()` starts one run for each item and gives the values in the same order:

```python
for value in stats.map(data.glob("run-*/actions.npy")):
    print(value)
```

At most 100 runs are open at a time. The first failure ends the batch; with
`return_exceptions=True` you get the exception in place of that value and the batch goes on.
Ctrl-C and `break` cancel the runs that are left.

## Your code and packages

**Your project is sent with the run:** the Git repository of your script, or the nearest
folder with a `pyproject.toml`, `setup.py` or `.dreamrc`. Files go as they are on disk, so
you do not have to commit. The project has the same path in the run, so
`open("config.yaml")` works. `.gitignore` applies. Files that look like credentials, such
as `.env`, stay out.

**From a folder that is no project,** only the modules that the function imports are sent. A
repository that you downloaded as a ZIP file is often such a folder, because it has no `.git`.
A line on your terminal says that its files stay behind. `git init` or a `pyproject.toml` there makes it a project.

**To leave files or folders out,** list them in `.dreamrc`:

```yaml file=".dreamrc"
code:
  exclude: [/docs/, "*.ckpt"]
```

To send only some folders instead, use `mounts`; see
[the fields](https://cli.dreamlake.ai/dreamrc#code-capture-fields).

**Do not start a run at the top level of a module that your program imports.** The run
imports that module too and fails at the same call. Put the call into a function, or under
`if __name__ == "__main__":`.

**Files that change while you submit:** a file that your program empties and writes again in
place can arrive empty. Write a temporary file and rename it with `os.replace`.

**These packages are already there:** PyTorch with CUDA, torchvision, NumPy, SciPy, pandas,
PyArrow, h5py, Pillow, OpenCV, matplotlib, TensorBoard, MuJoCo, Gymnasium, imageio with
ffmpeg, pytest, tqdm, requests and httpx. So are the commands `git`, `g++`, `uv`, `less` and
`zip`.

**Install another one with `run_setup`:**

```python
cfg = dls.RunConfig(resources={"gpu": 1}, run_setup=["pip install -q einops"])
```

The commands run for every run, in the folder where the function starts, so
`pip install -r requirements.txt` and `pip install -e .` work too. They do not run as root:
`apt-get install` fails.

### Projects with uv

The function runs with the Python version that you start your program with. So
`uv run --python 3.13 submit.py` gives Python 3.13 in the run too. In the container `uv run`,
`uv sync` and `uv venv` work without any setup.

**Run your script with its own Python and lock file.** This is also the way for a project that
needs another Python version than 3.11 to 3.14:

```python file="submit.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(resources={"gpu": 1}, timeout_s=3600)

@dls.udf(config=cfg)
def script() -> None:
    import subprocess
    subprocess.run(["uv", "run", "--frozen", "main.py"], check=True)

if __name__ == "__main__":
    script.remote()
```

- In each run `uv` downloads that Python version and the packages. With PyTorch in the lock
  file that is 3 to 4 GB, which can take several minutes. This counts towards `timeout_s`.
- The script does not see the packages of the container, such as PyTorch and NumPy. The lock
  file must name them.
- `submit.py` itself needs Python 3.11 to 3.14. If your project does not allow that, start it
  with `uv run --no-project --python 3.13 --with dreamlake-lakeshore submit.py`. Without
  `--no-project`, uv stops with `incompatible with the project's Python requirement`.

**Or install the locked packages for the function itself:**

```python
run_setup = [
    "uv export -q --frozen --no-dev --no-emit-project --no-hashes -o /tmp/r.txt",
    "pip install -q -r /tmp/r.txt",
]
```

They replace the versions in the container. This can break packages that are already there: an
old NumPy breaks pandas and SciPy, another PyTorch breaks torchvision. Install with `pip`:
`uv pip install --system` fails, because the packages of the container are read-only.

## Wait, stop, come back later

```python
value = stats.remote(path)       # wait, print the output, return the value
run_id = stats.submit(path)      # do not wait

dls.result(run_id)               # wait for the value; works from any program
dls.cancel(run_id)               # stop a waiting or running function
stats.local(path)                # run it here; the files are downloaded once
```

- Ctrl-C while `.remote()` waits stops the remote function too.
- If all GPUs are busy, the run waits in the queue, and `.remote()` waits with it. After
  5 seconds a line says what it waits for.
- Runs wait in the queue `default`. If the owner of the compute gave you another name, write
  `@dls.udf(queue="name", config=cfg)`; then `stats(path)` runs remotely too. With
  `no node that could take this run serves queue "…"` the run never starts: cancel it and
  correct the name.
- **Keep your program running until the run has started.** The download links for your
  data live for a few minutes, and only your login can renew them. This is also true
  for `.submit()`.
- You can call the function from `multiprocessing` and `ProcessPoolExecutor` too, with `fork`,
  `spawn` and `forkserver`. The rule in the next part also applies to a result that another
  process of the pool has read.
- An object that you pickle yourself, or that a library such as joblib passes to another
  process, counts as your own when it is loaded again. Do that only with results of functions
  that you trust. Otherwise read the result in the new program with `dls.result(run_id)`.

### Go on with a result in a new program

A new program can get a result with `dls.result(run_id)` and pass it to the next run. If the
result contains a class of your script, name that class in the function:

```python
from dataclasses import dataclass

@dataclass
class State:
    step: int = 0

@dls.udf
def train(state: State):             # names the class
    state.step += 1
    return state

state = dls.result(run_id)           # of a run that another program started
state = train.remote(state)
```

Without `: State` the last line raises a `TypeError` that names the class and the function, and
nothing is submitted. The reason: the code of the class goes to the run too, with the global
variables that it uses. A result alone must not decide that. In the program that has already
sent the class to a run, `state = train.remote(state)` works without it. The rule does not
apply to classes of installed packages and of modules in your project.

## Who can see your runs

The container keeps a function away from the machine and from other runs. It does not hide
your run from people. In the namespace of an organization:

| Who | What they can see and do |
| --- | --- |
| Every member | The log, error texts, the commands in `run_setup`, the names of the variables in `env`, and the names of the Sources and files that you passed. |
| Every owner | Also the return value and your kept files, although their Source is private. Owners can cancel your runs. |
| Whoever may start runs | Can also run commands on the worker machine, unless [the machine forbids commands](docs-lakeshore-hosts-nymph-permissions.md#commands-and-gates), and so read what lies there: input files, files that are being saved, output, and the values in `env`. |

In your personal namespace there are no other members. Whoever runs the worker machine can
still read what lies there. Files in a `dls.Output` can be read by everybody who may read
that Source.

So print nothing that a colleague should not read, and pass no data that people with access
to the machine must not have.

| What is stored | How long |
| --- | --- |
| Log and return value | 30 days, or less when the space is full |
| Error text, `run_setup`, `env`, names of the inputs | As long as the run is listed; nothing deletes them by itself today |
| Arguments and your code | Until a worker has them. Code over 2 MiB stays in the `code-staging` storage until somebody deletes it |
| Kept files | Until you delete them from the Source |
| Input files on the worker machine | Until newer ones need the room |
| Output on the worker machine | 7 days, or less when it is too much |
| Files on the worker machine that could not be saved yet | About 9 days at most |

## When something goes wrong

An error in your function looks like an error on your own computer. The builtin
exception types work too, so you can write `except ValueError`:

```text
Traceback (most recent call last):
  File "/home/me/first_run.py", line 11, in stats
    raise ValueError("no actions in this file")
ValueError: no actions in this file
Traceback (most recent call last):
  File "/home/me/first_run.py", line 17, in <module>
    print(stats.remote(data / "run-042/actions.npy"))
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
dreamlake.lakeshore.errors.RemoteValueError: ValueError: no actions in this file
[run 01MAM30WW29N9ZE799NFG3W7BY, attempt 0]
```

The first traceback comes from the function, the second from your program. All classes below
are in `dls`: `except dls.OutOfMemory`.

**Before the run is submitted.** Nothing has started, and there is no run ID.

| Error | What to do |
| --- | --- |
| `NotLoggedIn` | Run `dl login`. |
| `NoLakeshore` | The namespace has no compute that you can use, or more than one. The message says which. Choose another namespace with `dl su <namespace>`, or set `DREAMLAKE_LAKESHORE` to one of the names in the message. |
| `ControlPlaneError` with the code `NOT_ALLOWED` | Your account may look at the runs of this compute connection, but not start, wait for or stop them. Ask an owner, or choose another namespace with `dl su <namespace>`. |
| `ControlPlaneError` with the code `NOT_SUPPORTED` | The Lakeshore service is older than function runs. Whoever runs it has to update it. |
| `TypeError`: a class `came out of the result of a function` | Your program passes on a result of an earlier program. [Name the class in the function](#go-on-with-a-result-in-a-new-program). |
| `SourceNotFound` | Check the Source name and the path with `dl source browse`. |
| `SourcePermissionDenied` | Ask the owner of the Source for access. For a `dls.Output` you need the right to edit it. If the path came out of a result, see [Pass data](#pass-data). |
| `SourceUnsupported` | The storage behind this Source gives no download links. Copy the files to DreamLake storage or S3. |
| `TooManyFiles` | Pass fewer files, or pack them into one archive. |
| `CodeShipError` | Your code cannot be sent. The message says why, and shows the largest folders if it is too large. |

**After that.** All of these are `dls.RemoteError`, with `.run_id`, `.last_stage` and
`.remote_traceback`.

| Error | Meaning |
| --- | --- |
| `Unsatisfiable` | No machine is large enough. The message lists what exists. If memory or disk is too small, ask for less: both have [a default](#say-what-the-function-needs). If the message says that no node accepts this kind of function run yet, tell the owner of the compute. |
| `ModuleNotFoundError` | The package is not installed. Add it with `run_setup`. |
| `SetupFailed` | A `run_setup` command failed. The message shows the command. |
| `OutOfMemory`, `DiskLimitExceeded` | Ask for more `memory` or `disk`. |
| `CalledProcessError` with `exit status 137` or `SIGKILL` | A program that your function started was killed. If the memory was not enough, the error says so in a line of its own and names the limit. Ask for more, for example `resources={"memory": "32GiB"}`. |
| `RunTimeout` | The function ran longer than `timeout_s`. |
| `ResultTooLarge` | The return value is over 8 MiB. Write it to a file instead. |
| `InputError` | The data could not be delivered. |
| `RunCancelled` | Someone stopped the run. |
| `WorkerLost` | The machine stopped answering. The run is not repeated; submit it again. |
| `PlatformError` | The platform could not run the function. |

### Read the log

```python
print(dls.logs(run_id))
```

```bash file="terminal"
python -m dreamlake.lakeshore.run_logs <run-id>            # add --follow while it runs
```

The log has everything the function printed and the steps of the platform. It is kept
for up to 30 days, and [everybody in your organization can read it](#who-can-see-your-runs).

## Limits

| Limit | Value |
| --- | --- |
| Return value | 8 MiB. Write larger results to a file |
| Input files | 1,000 for each run |
| Kept files | 10,000 for each run, 10 GiB each |
| Your own code | 2 MiB compressed. Up to 100 MiB if the connected Lakeshore namespace has a storage named `code-staging` |
| Secrets | Not supported yet |
| Log | 8 MiB of output for each run |

- A function can take and return text, bytes, numbers, dates, paths, lists, tuples, sets,
  dictionaries, dataclasses, Enums, NumPy arrays, PyTorch tensors and Pillow images.
- To read a returned array, tensor or image, your computer needs NumPy, PyTorch or Pillow
  too. For one number, return `x.item()`. If the package lies only in the folder of your
  program, import it in the program first. Otherwise reading the result raises a
  `ModuleNotFoundError`.
- A result can contain a class of your own only if your program has imported its module.
  Otherwise a `TypeError` says that the run succeeded and names the module. Import it and
  call `dls.result(run_id)`; nothing has to run again.
- The function has internet access, but it cannot reach private networks.
- The function has no DreamLake login. `dls.run.read()`, `dls.run.write()`,
  `dls.run.publish()` and starting another run do not work inside it.
- A generator sends its values back as one list at the end.

## Change from the older options

A function run always happens in a container that the platform manages. The settings that
chose another place were removed. Using one is an error that names the field.

| Before | Now |
| --- | --- |
| `RunConfig(runner=…, docker=…, kube=…)` | Delete it. Say what the function needs with `resources`. |
| `RunConfig(image=…)` | Delete it. The platform's image is used. Add missing packages with `run_setup`. |
| `RunConfig(host_setup=…)` | Delete it. Use `run_setup`; it runs in the container, before the function. |
| The same fields in `.dreamrc` | Delete them there too. A submit refuses a `.dreamrc` that still has them. |
| `dl launch train.py` | [Start the script from a function](#start-a-script-that-you-already-have). |
| `dl runnable bind` and `dl runnable execute` | Import the function in a script, put `@dls.udf` on it and call `.remote()`. |

`dl launch` and `dl runnable execute` are switched off. The service answers
`HOST_EXECUTION_REMOVED`, also when you use `--mount` or `--target`. Results of earlier
runs stay readable. A service that has not been updated yet may still accept them.

These still run on a host that you own, as before: [`dl run --target`](https://cli.dreamlake.ai/runs),
[`dl runnable run --target`](https://cli.dreamlake.ai/registered-udf),
[private runs](https://docs.dreamlake.ai/lakeshore/private-runs) and terminal sessions.

## Which service gets the run

The SDK uses the first of these that is set:

1. `LAKESHORE_URL`, with `LAKESHORE_CLIENT_TOKEN` and `LAKESHORE_NAMESPACE`: that service.
2. `LAKESHORE_HOME`: a local queue in that folder. Nothing leaves your computer; see
   [Quick start](https://docs.dreamlake.ai/lakeshore/quickstart).
3. `DREAMLAKE_SERVER`, or a login saved by an older Lakeshore client in
   `~/.config/lakeshore/auth.yml`.
4. Your `dl login`. It uses `namespace:` in the nearest `.dreamrc`, then the namespace
   you chose with `dl su`.

If a run goes to the wrong place, look for an old value of 1, 2 or 3 first.

    Try the queue and the worker on one computer, without a server.

    Put your data in DreamLake, or connect the storage you already have.

    For owners: give a namespace its compute.

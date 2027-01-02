<!-- generated from https://docs.dreamlake.ai/lakeshore/function-runs.md at 0.1.472 bb8f1b056; do not edit -->

# Function runs

  I have a few hundred robot demonstrations in DreamLake. Before I train a
  policy, I want to check the actions in one of them. The data is already
  there. Can I run a Python function next to the data and get the result
  back on my laptop?

With Lakeshore, I write the function locally, decorate it with `@dls.udf`,
and call `.remote()`. I pass it a path in a DreamLake [Source](https://docs.dreamlake.ai/sources).
The worker gets a local file, and I get a Python dictionary back. Once this
works for one demonstration, I can use the same function for the rest.

If each step depends on the output of the last one, use a [sandbox](docs-lakeshore-sandboxes.md).
It’s a container that stays open for your commands and files.

## Before you start

You need Python 3.11 through 3.14, `dl` 0.209.0 or newer and
`dreamlake-lakeshore` 0.6.4 or newer, 0.10.0 or newer for [secrets](docs-lakeshore-secrets.md),
0.11.0 or newer for [an image that you choose](docs-lakeshore-own-images.md), and 0.12.0 or newer for
[a private one](docs-lakeshore-own-images.md#use-a-private-image).
The worker uses the Python version you submit from. We’ve tested submission
on Linux. macOS and Windows are untested.

You need a compute connection and a Source you can read. They can belong to
different namespaces. If you are setting this up for your team, an owner can [connect Lakeshore to
DreamLake](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake) once for the namespace and [choose the
machines that run functions](docs-lakeshore-hosts-enroll.md#compute-nodes). [Set up
Lakeshore](docs-lakeshore-setup.md) has all the steps in order.

You can start runs in your personal namespace. Organization owners can start
runs on the organization’s connections. Other members can view runs and can
submit to connections they added themselves. An owner can also [let members
start runs](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#let-members-start-function-runs) on
a connection of the organization. You can also use a connection that another namespace
[shares with yours](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#share-a-connection-with-another-namespace).

Your laptop needs neither a GPU nor Docker. You can leave your changes
uncommitted. You don’t have to register your laptop as a host or set up a queue.

## 1. Install and log in

I’ll use `my-team` for the namespace in this example. Substitute your own
namespace in the commands below. If you already have `dl`, run `dl self-update`
instead of the first line.

```bash file="terminal"
curl -fsSL https://dl.dreamlake.ai/install.sh | bash
dl login
dl lakeshore list --namespace <namespace>             # the compute connections of a namespace
dl lakeshore use --global <namespace>/<connection>    # the one that runs your functions
pip install -U dreamlake-lakeshore                    # 0.6.4 or later
```

## 2. Find your file

My demonstrations are in the `robot-logs` Source. Each run has its own folder
with an `actions.npy` file. Here’s how I find the path to one of them.

```bash file="terminal"
dl source list --namespace <namespace>
dl source browse --namespace <namespace> --source <source-name>
```

`browse` lists one level at a time. Append a folder name to see what’s inside.
In my case the file is `run-042/actions.npy`.

## 3. Run a function on it

Save this as `first_run.py`. Replace `my-team/robot-logs` and
`run-042/actions.npy` with your Source and the path to a numeric NumPy array.
I’m asking for one GPU here so I can check which device PyTorch sees.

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

The first line tells me which compute connection picked up the run.
The GPU name comes from the worker. The last line is the dictionary my
program prints after `stats.remote(...)` returns.

```text
dreamlake: using your DreamLake login: runs go to the compute connection 'main' of the namespace 'my-team' (…)
GPU: NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition
{'mean': 0.0131, 'std': 0.4555, 'shape': [50000, 14]}
```

This recording has 50,000 rows and 14 values per row. The mean and standard
deviation are over the whole array. If you need one value per action channel,
reduce along the first dimension instead.

I import NumPy and PyTorch inside `stats` because only the worker uses them.
By the time the function starts, `path` is an ordinary, read-only
`pathlib.Path`. On the first run you’ll also see where DreamLake created the
private Source for [files your function writes](#files-that-a-function-writes).

If a run takes longer than expected, set `DREAMLAKE_LOG` to see how much time
went into queueing, staging the input, starting the container and running Python.

```bash file="terminal"
DREAMLAKE_LOG=info python first_run.py
```

```text
… INFO  run=01ARZ3NDEKTSV4RRFFQ69G5FAV submitted to queue default in 78 ms: cpu=4 memory=32768MiB disk=51200MiB gpu=any:1 …
[dreamlake] queued 0.2 s, starting on gpu-1
[dreamlake] inputs 0.0 s (cached)
[dreamlake] container 0.2 s
GPU: NVIDIA RTX PRO 6000 Blackwell Max-Q Workstation Edition
[dreamlake] function 1.4 s (peak memory 340.0 MiB)
[dreamlake] succeeded, 2.4 s in total
```

`01ARZ3N…` is the **run ID**. Every error ends with it. Keep it if you want to ask
for help or read the log later.

## Say what the function needs

The function above asks for four CPU cores, 32 GiB of memory and one GPU.
If I switch to NumPy and remove the CUDA calls, I can leave out the GPU.
All the fields in `RunConfig.resources` are optional.

| Key | Values | Default |
| --- | --- | --- |
| `cpu` | Cores: `4`, `0.5` | `1` |
| `memory` | `"32GiB"`, `"512MiB"` | `"2GiB"`, with a GPU `"16GiB"` |
| `disk` | Space for temporary files: `"100GiB"` | `"50GiB"` |
| `gpu` | `1`, a type such as `"H100"`, or a type and a number: `"H100:2"` | `0` |

I use `"gpu": 1` when any GPU will do. If a model needs a particular card,
I specify the type. For a large CPU job, check the memory request. Removing
the GPU lowers the default from 16 GiB to 2 GiB.

The worker reserves disk space for each run. Ten small jobs with the default
settings reserve 500 GiB between them. If each one only needs 5 GiB, set
`"disk": "5GiB"`.

`timeout_s` defaults to 600 seconds and applies to the function. Time spent
waiting for a GPU or downloading the input doesn’t count. Use `run_setup`
for shell commands that run before the function starts and `env` for
environment variables. A token or a password goes into [`secrets`](docs-lakeshore-secrets.md).

I set `timeout_s` a little above the time I expect. DreamLake uses these limits
to work out [when a large run can start](#wait-stop-come-back-later). A limit
that’s far too high makes other people wait longer, and it can keep my own short
run off a machine that has room.

> **Warning:** DreamLake saves `env` and `run_setup` with the run, including any tokens
>   in a package URL. [Other people can read them](#who-can-see-your-runs).
>   Keep credentials out of your arguments, code and files as well. If a
>   function needs a token, store it in your Vault and use
>   [secrets](docs-lakeshore-secrets.md).

## Choose where your functions run

Functions run on the compute connection you chose with `dl lakeshore use`. This
doesn’t touch your default namespace. Other `dl` commands work where they did
before, and the files your functions write still go there.

```bash file="terminal"
dl lakeshore use my-team/gpu-cluster   # run functions there from now on
dl lakeshore status                    # which connection is in use, and where that was set
dl lakeshore reset                     # remove the choice from .dreamrc, or from your login if there is none
```

`reset` changes one place, like `use`. To remove a choice that you saved with
`--global`, run `dl lakeshore reset --global`. If nothing is chosen any more, functions
run on the connection of your default namespace.

If your repository has a `.dreamrc`, `dl lakeshore use` writes
`compute: my-team/gpu-cluster` into it, so everyone who works in that repository uses
the same compute once you commit the file. They need permission to start runs there.
Otherwise it saves the choice for your login. Pass `--local` or
`--global` to decide yourself. This needs `dl` 0.209.0 and
`dreamlake-lakeshore` 0.6.4 or later. An older SDK ignores the choice without telling you.

**Can I set it in my code?** Yes. I do this when a function only works on one cluster,
or when two functions of a program belong in different places.

```python
cfg = dls.RunConfig(compute="my-team/gpu-cluster", resources={"gpu": 1}, timeout_s=600)
```

To change it for one call, use `stats.remote(path, _config={"compute": "my-team/other"})`.

What you write in the code wins over what you saved with `dl`.

**Can I use the compute of another team?** Yes, if an owner there
[shares a connection](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#share-a-connection-with-another-namespace)
with your namespace. You choose it in the same way.

## Pass data

```python
data = dls.Source("my-team/robot-logs")           # reads nothing yet

one_file.remote(data / "run-042/actions.npy")     # gets a Path
one_folder.remote(data / "run-042")               # gets a Path to a folder
many_files.remote(data.glob("run-*/actions.npy")) # gets a list of Paths
```

The SDK checks that the inputs exist and that you can read them before it
submits the run. You can also put Source paths in a list, dictionary or
dataclass. The worker sees read-only files.

Suppose one function returns a path and I pass it to another function.
My program has to name that path or a parent folder explicitly. Otherwise a
function could select files I never intended to give it. If you see
`SourcePermissionDenied`, the message tells you which path to add. Check
that the next function should have access before adding it.

You can read from DreamLake storage, S3-compatible storage, Dropbox, GitHub
and public Hugging Face repositories. Foxglove, Google Drive and private
or gated Hugging Face repositories are unsupported.

## Start a script that you already have

I usually have a `train.py` by the time I need a GPU. I leave it alone and
put the following `submit.py` in the same project. The worker starts in the
same working directory, so relative paths still work.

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

Run `python submit.py` from the folder containing `train.py`. You’ll see
the training output in your terminal. With `check=True`, a nonzero exit
from `train.py` also fails the run.

## Files that a function writes

Suppose my `train.py` saves a checkpoint to `runs/model.pt` every 100 steps.
If I stop training at step 450, I still want the checkpoint from step 400.
DreamLake saves the files my script writes even if the run fails or I stop it.
I can leave `train.py` as it is.

Here’s how I download the results of a successful run. In `submit.py`, replace
the call to `script.remote(...)` under the main guard with these four lines.

```python
run_id = script.submit("--steps", "1000")
dls.result(run_id)
files = dls.outputs(run_id)          # waits until the files are saved
files.folder.download("results")     # results/script-1/runs/model.pt
```

`dls.result(run_id)` waits for the function to finish. Saving the files can
take a little longer. `dls.outputs(run_id)` waits for that too. If the script
wrote `runs/model.pt`, look for it under `results/script-1/runs/model.pt`.

**Where did the checkpoint go?** Each run gets its own folder in your private
Source `function-files-<your name>`. The run output gives you the folder name.
The timestamp in the name is the start of the run in UTC. The Source is in your
default namespace, also when the run used the compute of another one.

To choose a different destination, pass `dls.Output("my-team/experiments/ppo")`
as an argument to your function. The Source must already exist and you need
permission to edit it. The function receives a path to an empty folder.
DreamLake saves everything the function puts there.

**Can I resume training without downloading the model?** Yes. The saved files
have Source paths. Pass the checkpoint path to your next run. The input is
read-only. If your script overwrites the checkpoint, first copy it into the
project with `shutil.copy` or `cp`.

If you call `download()` without a destination, it writes to `downloads` in your
current directory. When it creates that folder, it adds a `.gitignore` to keep
the downloads out of the next submission. If you choose a destination yourself,
give the files their own folder. Python could import a downloaded `.py` file
if you put it beside your scripts.

**Which files does DreamLake save by default?** It saves new and changed files
in the project directory and in `/workspace`, up to 10,000 files per run and
10 GiB per file.

- **Checkpoints.** If your trainer writes to `/tmp`, change its output directory
  to a project folder or a `dls.Output`. DreamLake skips `/tmp`. If at least
  1 MiB remains there, the end of the run log lists the folders and their sizes.
  Some of those files may belong to tools your script ran.
- **Datasets.** If I download a dataset into the project each time I train,
  DreamLake saves another copy with every run. I download it to `/tmp` instead.
- **Hidden files.** DreamLake skips hidden entries directly under the project
  root and `/workspace`. It keeps nested entries such as `runs/.hydra`.
  It always skips `.git`, `.venv`, `__pycache__`, hidden caches, credentials
  such as `.env`, `.ssh` and `.aws`, and files created by `run_setup`.
- **Python environments.** DreamLake skips installed packages in other virtual
  environments and keeps your own files alongside them. It can’t identify
  a conda environment, so create it in `/tmp` to avoid saving the whole thing.

If DreamLake doesn’t respond and you haven’t specified a `dls.Output`, submission
waits up to one minute. It then sends the run and warns you in the terminal
that its files won’t be saved. A later message identifies the first run for
which saving resumes.

To discard the files after the run, set `RunConfig(keep_files=False)`.

## Many inputs

Earlier I computed statistics for `run-042/actions.npy`. Now I want the same
numbers for every run. I can reuse `stats` and pass the matching paths to
`.map()`.

```python
for value in stats.map(data.glob("run-*/actions.npy")):
    print(value)
```

Each file gets its own run. You get the results in input order, even if the
runs finish out of order. Up to 100 runs can be open at once.

By default the first failure ends the batch. Pass `return_exceptions=True`
to keep going. The exception takes the place of that file’s result.
Pressing Ctrl-C or leaving the loop with `break` cancels the remaining runs.

### Many async calls

For an `async def` function, `.map()` is an async iterator. The limit of 100 runs stays:

```python
import asyncio

@dls.udf(config=dls.RunConfig(resources={"cpu": 1}))
async def score(episode: int) -> float: ...

async def main():
    async for value in score.map(range(10_000), return_exceptions=True):
        print(value)

asyncio.run(main())
```

`asyncio.gather` with `.remote()` has **no limit**. It submits every call at once. With thousands of calls:

- **Your computer** can run out of threads and connections. Each waiting call holds about two threads and
  three connections or files. When connections run out, the SDK keeps trying, and everything takes longer.
- **Your team** waits. Runs with the same priority start in the order they were submitted, so a run that
  somebody submits later usually starts after all of yours.

So use `.map()` for many inputs of one function, and `gather` for a few calls, such as different functions
at the same time. If you need `gather` for many, set the limit yourself:

```python
async def main():
    gate = asyncio.Semaphore(100)

    async def one(episode):
        async with gate:
            return await score.remote(episode)

    scores = await asyncio.gather(*(one(e) for e in range(10_000)), return_exceptions=True)
```

If each input takes only seconds, give one run a list of them. Starting a run takes a few
seconds by itself.

## One run for each key

A program that is started again submits the same work again. Give each piece of work a key, and
it runs once. This needs `dreamlake-lakeshore` 0.13.0 or newer.

```python
run_id = train.submit(1000, _key="ablation/lr=0.1")   # starts a run
run_id = train.submit(1000, _key="ablation/lr=0.1")   # the same run, nothing new starts
loss = train.remote(1000, _key="ablation/lr=0.1")     # waits for that run

dls.find_run("ablation/lr=0.1")                       # its ID, or None
```

It works from any computer, and also when two submit at the same moment.

- **Only the key counts.** The arguments and the code are not compared. Put what makes the
  difference into the key.
- A key counts for one queue and one compute connection. If somebody in your team has used it,
  you get their run, or an error if you may not see it. Begin your keys with your project.
- A key stays taken when its run failed or was cancelled. To try again, use a new one, such as
  `"ablation/lr=0.1 #2"`.
- Ctrl-C stops the run only if your program started it.

## Your code and packages

My training script reads its settings with `open("config.yaml")`. How does
the worker find the file?

DreamLake sends the Git repository containing your script, or the nearest
folder with a `pyproject.toml`, `setup.py` or `.dreamrc`. The project has the
same path on the worker. The SDK reads files from disk, so you can try a
change before you commit it. It respects `.gitignore` and skips files that
look like credentials, such as `.env`.

If you downloaded a repository as a ZIP, the extracted folder often has no
`.git`. Without any of the project markers above, the SDK sends only the
modules your function imports. A terminal message tells you the other files
stayed behind. Run `git init` in that folder or add a `pyproject.toml` to
include files such as `config.yaml`.

**Which files should I send?** I keep my training code and settings together,
but I don’t need the docs or old checkpoints on the worker. I exclude them
in `.dreamrc`.

```yaml file=".dreamrc"
code:
  exclude: [/docs/, "*.ckpt"]
```

If you only want to send a few folders, list them in `mounts`. See
[the fields](https://cli.dreamlake.ai/dreamrc#code-capture-fields).

Two details matter when you submit a run.

- Start the run inside a function or under `if __name__ == "__main__":`.
  The worker imports your module too. A top-level submission runs again
  during import and fails.
- If another process rewrites `config.yaml` during submission, the SDK can
  catch it between truncation and the first write. Write a temporary file,
  then use `os.replace` to put it in place.

**Which packages do I need to install?** The container includes PyTorch with
CUDA, torchvision, NumPy, SciPy, pandas, PyArrow, h5py, Pillow, OpenCV,
matplotlib, TensorBoard, MuJoCo, Gymnasium, imageio with ffmpeg, pytest,
tqdm, requests and httpx. It also includes `git`, `g++`, `uv`, `less` and `zip`.

If my model also uses `einops`, I add one command to `run_setup`.

```python
cfg = dls.RunConfig(resources={"gpu": 1}, run_setup=["pip install -q einops"])
```

The commands run before every invocation, in the directory where your
function starts. You can also use `pip install -r requirements.txt` or
`pip install -e .`. The commands run without root privileges, so
`apt-get install` fails unless I set `root=True`.

**What if I need a system package?** I set `RunConfig(root=True)` and install it in
`run_setup`. See [Root and system packages](docs-lakeshore-root.md).

**What if every run needs that package, or another PyTorch?** I choose a container
image that has it, with `RunConfig(image="…")`. It must have the Python version I submit
from. See [Own images](docs-lakeshore-own-images.md). If the image is private, I also name
[my login for its registry](docs-lakeshore-own-images.md#use-a-private-image).

### Projects with uv

If I start my program with `uv run --python 3.13 submit.py`, the function
runs with Python 3.13 too. Inside the container, `uv run`, `uv sync` and
`uv venv` work without additional setup.

**Run the script with its own Python and lock file.** My project pins the
training dependencies in `uv.lock`. I can let `uv` set up the environment
for `main.py` inside the run. This also works when the training script needs
a Python version outside the 3.11 to 3.14 range.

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

The two Python environments have different requirements.

- **`submit.py`** needs Python 3.11 to 3.14. If the project excludes those
  versions, use `uv run --no-project --python 3.13 --with dreamlake-lakeshore submit.py`.
  Omitting `--no-project` in that case gives
  `incompatible with the project's Python requirement`.
- **`main.py`** runs in the project environment. Include every dependency in
  the lock file, even PyTorch and NumPy. The script can’t see the packages
  installed in the container. Each run downloads Python and the packages.
  With PyTorch, that’s 3 to 4 GB and can take several minutes. The download
  counts toward `timeout_s`.

**Install the locked packages for the function itself.** If the decorated
function imports my project’s dependencies directly, I can export them
from the lock file and install them with `run_setup`.

```python
run_setup = [
    "uv export -q --frozen --no-dev --no-emit-project --no-hashes -o /tmp/r.txt",
    "pip install -q -r /tmp/r.txt",
]
```

Use `pip` here. The container’s packages are read-only, so
`uv pip install --system` fails. The versions you install take precedence
over the container’s versions. An older NumPy can break pandas and SciPy,
and a different PyTorch can break torchvision.

## Wait, stop, come back later

If you need the mean and standard deviation before you can continue, call
`.remote()`. If you have other work to do, call `.submit()` and save the run ID.
You can use that ID to get the result from another program.

```python
value = stats.remote(path)       # wait, print the output, return the value
run_id = stats.submit(path)      # do not wait

dls.result(run_id)               # wait for the value; works from any program
dls.cancel(run_id)               # stop a waiting or running function
stats.local(path)                # run it here; the files are downloaded once
```

A program knows where it sent its runs. Another program looks on the connection you
chose with `dl lakeshore use`. If the run went somewhere else because the code said so,
name the connection: `dls.result(run_id, compute="my-team/gpu-cluster")`. `dls.logs`,
`dls.outputs` and `dls.cancel` accept `compute` too.

**How long does my program need to stay open?** Keep it running until the remote
function starts, even with `.submit()`. The download links for your input files
expire after a few minutes. Only your login can renew them.

**What if all the GPUs are busy?** The run waits in the queue. With `.remote()`,
your program waits too. After 5 seconds, you’ll see what the run is waiting for.
Pressing Ctrl-C while `.remote()` waits also stops the remote function.

Runs use the `default` queue. If the compute owner gave you another queue name,
use `@dls.udf(queue="name", config=cfg)`. With this decorator, calling `stats(path)`
also runs the function remotely. If you see
`no node that could take this run serves queue "…"`, cancel the run and correct
the queue name. No worker will pick it up.

**What if my run needs most of a machine?** It may have to wait until several
smaller runs have ended. After 5 minutes, DreamLake picks the machine where it can
start soonest and keeps the room there for it. The message then looks like this:

```text
gpu-1 is being freed for this run; it starts at the latest when the runs there
reach their time limits, about 2026-12-25 09:07 UTC
```

Take the time as an estimate. It comes from the `timeout_s` of the runs on that
machine, and downloading or saving files can add some minutes. If several large
runs wait, they may have to take turns. That can take longer while runs with a
higher priority need room.

A small run can still start on that machine if it fits beside the large one, or if
its `timeout_s` is short enough. Otherwise, it waits for another machine, and you’ll
see `gpu-1 has room, but is being freed for run …`.

**Can an urgent run go first?** Yes. Give the function a priority. This needs SDK
version 0.6.3 or later.

```python
cfg = dls.RunConfig(resources={"gpu": 1}, timeout_s=600, priority=5)
```

When a machine has room, it takes the waiting run with the highest number that fits.
Of two runs with the same number, the one submitted earlier goes first. The default is
`0`, and only whole numbers are allowed. A priority never stops a run that has already
started. To set it for one call only, use
`stats.remote(path, _config={"priority": 5})`.

A machine that is being freed for a large run is an exception. An urgent run usually
starts there only if it fits beside the large one, or if its `timeout_s` is short enough.

If you can start runs because
[an owner lets members do so](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#let-members-start-function-runs),
you can use `0` and numbers below it. If the function you call sets a higher number, pass
`_config={"priority": 0}`. I use `-1` for a big batch that can wait while other people work.

**Can I use a process pool?** Yes. Both `multiprocessing` and `ProcessPoolExecutor`
work with `fork`, `spawn` and `forkserver`. The rule below also applies when
another process in the pool read the result.

If you pickle a result yourself, or a library such as joblib sends it to another
process, the receiving program treats the unpickled object as its own. Only do
this for functions you trust. Otherwise, pass the run ID and call
`dls.result(run_id)` in the receiving program.

### Go on with a result in a new program

Say you trained a model yesterday and saved the run ID. Today you want to use
the returned `State` in another training run. If you defined the class in your
script, name it in the function that takes the result.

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

Why write `: State`? DreamLake sends the class definition and the globals it
uses to the worker. Your program has to choose which code to send. A returned
object can’t make that choice for you.

Without `: State`, the last line raises a `TypeError` naming the class and the
function before DreamLake submits anything. If this program already sent the
class to a run, `state = train.remote(state)` works without the annotation.
Classes from installed packages and modules in your project are exempt.

## Who can see your runs

A container isolates the function from the host and other runs. Who can read
your files and output depends on the namespace and who has access to the worker.

| In an organization | What they can see and do |
| --- | --- |
| Members | Read the log, error messages, `run_setup` commands, the name of the `image`, variable names in `env` and `secrets`, and the names of input Sources and files. The log of a [sandbox](docs-lakeshore-sandboxes.md) has the start of each command, its output, and the paths of files that you copied. |
| Members who may start runs because an owner allows it | Also read the return value of their own runs and cancel them, and nobody else’s. They can use only the sandboxes that they opened. |
| Owners | Also read the return value and cancel runs. They can read kept files in the organization’s namespace, even when the Source is private. |
| Owners, and whoever added the connection as a member | They can run commands in every open sandbox, and so read its secrets. Unless [the machine forbids commands](docs-lakeshore-hosts-nymph-permissions.md#commands-and-gates), they can also run commands on the worker and read input files, files being saved, output, the values in `env`, and [the values of `secrets`](docs-lakeshore-secrets.md#who-can-see-a-secret) while the run is running. |

This is about the namespace whose compute you use, also when it
[shares a connection](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#share-a-connection-with-another-namespace)
with yours. Kept files go to your default namespace, so the owners of that one can read them.

Your personal namespace has no other members. The worker operator can still
read data on the machine. Anyone with read access to the Source you chose for
`dls.Output` can read the files you write there.

Only print what you’d share with your colleagues. Only send data that people
with access to the worker may read.

| What is stored | How long |
| --- | --- |
| Log and return value | Up to 30 days. They may expire sooner if space runs out. |
| Error text, `run_setup`, `env` and input names | As long as the run is listed. There’s currently no automatic deletion. |
| Values of `secrets`, and the login of `image_secret` | Never stored with the run. [A permission to read them once](docs-lakeshore-secrets.md#who-can-see-a-secret) is stored until the run starts. |
| Arguments and code | Until a worker receives them. Code over 2 MiB stays in `code-staging` until someone deletes it. |
| Kept files | Until you delete them from the Source. |
| Input files on the worker | Until newer files need the space. |
| Output on the worker | Up to 7 days, subject to available space. |
| Files the worker couldn’t save yet | Up to about 9 days. |

## When something goes wrong

Suppose `stats` finds an empty file. You can catch the error in your program
with `except ValueError`, just as you would for a local function.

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
[run 01ARZ3NDEKTSV4RRFFQ69G5FAV, attempt 0]
```

The first traceback points to the line in `stats` that raised the exception.
The second shows where your program called `stats.remote`. The last line gives
you the run ID and attempt number. You can catch the errors below through
`dls`, for example with `except dls.OutOfMemory`.

**Before submission** you have no run ID. Nothing has started.

| Error | What to do |
| --- | --- |
| `NotLoggedIn` | Run `dl login`. |
| `NoLakeshore` | The message tells you whether the namespace has no usable compute connection or several, or whether the one you named can’t be used. [Choose one](#choose-where-your-functions-run) with `dl lakeshore use <namespace>/<connection>`. |
| `ControlPlaneError` with `NOT_ALLOWED` | You can view runs on this connection, but you can’t start, wait for or stop them. Ask an owner to [let members start runs](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#let-members-start-function-runs) or [choose another connection](#choose-where-your-functions-run). |
| `ControlPlaneError` with `NOT_SUPPORTED` | Ask the operator to update the Lakeshore service. This version predates function runs, or something that you use, such as `image`, `image_secret` or `root`. |
| `TypeError` saying a class `came out of the result of a function` | You’re passing along a result from another program. [Name the class in the function](#go-on-with-a-result-in-a-new-program). |
| `SecretError` | A path in `secrets` or `image_secret` is wrong. The message lists all of them. See [Secrets](docs-lakeshore-secrets.md#errors) and [Use a private image](docs-lakeshore-own-images.md#if-the-login-does-not-work). |
| `ImageError` | The `image` does not exist, is not for `linux/amd64`, or is private and needs [your login](docs-lakeshore-own-images.md#use-a-private-image), or its registry doesn’t answer. See [Own images](docs-lakeshore-own-images.md#errors). |
| `SourceNotFound` | Check the Source name and path with `dl source browse`. |
| `SourcePermissionDenied` | Ask the Source owner for access. Writing to a `dls.Output` requires edit access. If a previous run returned the path, see [Pass data](#pass-data). |
| `SourceUnsupported` | The Source’s storage can’t issue download links. Copy the files to DreamLake storage or S3. |
| `TooManyFiles` | Pass fewer files or pack them into one archive. |
| `CodeShipError` | The message explains why DreamLake couldn’t send your code. If the package is too large, check the largest folders listed there. |

**After submission** you can catch any of the following errors with
`dls.RemoteError`. Each carries `.run_id`, `.last_stage` and `.remote_traceback`.

| Error | What to check |
| --- | --- |
| `Unsatisfiable` | Compare your request with the machines listed in the message. If no machine has enough memory or disk, ask for less. Both have [a default](#say-what-the-function-needs). If there’s no compute node yet, or none that accepts function runs, ask an owner to [set one up](docs-lakeshore-hosts-enroll.md#compute-nodes). If none can give [`root`](docs-lakeshore-root.md#errors) or run your [`image`](docs-lakeshore-own-images.md#errors), the message says that too. |
| `ModuleNotFoundError` | Install the missing package with `run_setup`. |
| `SetupFailed` | Check the failed `run_setup` command shown in the message. |
| `SecretError` | A secret or the login of `image_secret` was removed or has expired, or you lost access to it. See [Secrets](docs-lakeshore-secrets.md#errors) and [Use a private image](docs-lakeshore-own-images.md#if-the-login-does-not-work). |
| `ImageError` | The machine couldn’t download the `image`, the registry refused your login, or the image doesn’t have your Python version. The function hasn’t started. See [Own images](docs-lakeshore-own-images.md#errors). |
| `OutOfMemory`, `DiskLimitExceeded` | Request more `memory` or `disk`. |
| `CalledProcessError` with `exit status 137` or `SIGKILL` | A subprocess was killed. If it ran out of memory, a separate line names the limit. Request more memory, for example `resources={"memory": "32GiB"}`. |
| `RunTimeout` | The function ran longer than `timeout_s`. |
| `ResultTooLarge` | The return value exceeded 8 MiB. Write it to a file instead. |
| `InputError` | The worker couldn’t receive the input data. |
| `RunCancelled` | Someone stopped the run. |
| `WorkerLost` | The machine stopped responding. Submit the run again. DreamLake doesn’t retry it automatically. |
| `PlatformError` | The platform couldn’t run the function. |

### Read the log

Use the run ID to see what your function printed and which steps the platform
completed. You can read the log in Python or follow it from your terminal.

```python
print(dls.logs(run_id))
```

```bash file="terminal"
python -m dreamlake.lakeshore.run_logs <run-id>            # add --follow while it runs
```

If the code of another program chose the compute, name it here too:
`--compute my-team/gpu-cluster`.

DreamLake keeps the log for up to 30 days. In an organization namespace,
[everybody in your organization can read it](#who-can-see-your-runs).

If a line in the log begins with `[worker:`, some of the output may be
missing. The result of the function is not affected. This can happen after a
problem on the machine, or when a function quickly prints very many lines,
about a million. The log keeps only the first 8 MiB of output. Write large
amounts of data to a [file](#files-that-a-function-writes) instead.

## Limits

| Limit | Value |
| --- | --- |
| Return value | 8 MiB. Write larger results to a file. |
| Input files | 1,000 per run |
| Kept files | 10,000 per run, 10 GiB each |
| Your own code | 2 MiB compressed. Up to 100 MiB if the connected Lakeshore namespace has storage named `code-staging`, with credentials that may read and write objects below `code/`. |
| Secrets | 50 variables per function. See [Secrets](docs-lakeshore-secrets.md#limits). |
| Log | 8 MiB of output per run |

**What can I pass or return?** Functions accept and return text, bytes, numbers,
dates, paths, lists, tuples, sets, dictionaries, dataclasses, Enums, NumPy arrays,
PyTorch tensors and Pillow images. If the function is a generator, you get one
list of all the values when it finishes.

**What do I need on my computer?** To read an array, tensor or image, install
the corresponding package locally too. If you only need a number, return
`x.item()`. If a package exists only in your program’s folder, import it first.
Otherwise reading the result raises a `ModuleNotFoundError`.

For a result that contains a class you defined, your program must import the
module that defines it. If you forgot, a `TypeError` names the module and tells
you the run succeeded. Import the module and call `dls.result(run_id)` again.
You don’t need to rerun the function.

**What can the function reach?** It has internet access and can’t reach private
networks. It has no DreamLake login. You can’t use `dls.run.read()`,
`dls.run.write()` or `dls.run.publish()` inside it or start another run from it.

## Change from the older options

The platform manages the container for every function run. If you still specify
where to run the function, the error names the removed field.

| Before | Now |
| --- | --- |
| `RunConfig(runner=…, docker=…, kube=…)` | Remove these settings. Use `resources` to specify what the function needs. |
| `RunConfig(image=…)` | Keep it if the image [has what a function needs](docs-lakeshore-own-images.md#what-the-image-needs). Otherwise remove it, and add missing packages with `run_setup`. |
| `RunConfig(host_setup=…)` | Replace it with `run_setup`. Setup runs inside the container before your function starts. For `apt-get install`, set [`root=True`](docs-lakeshore-root.md) too. |
| The same fields, or `image`, in `.dreamrc` | Remove them there too. Name an image in the code. Submission fails if the file still contains them. |
| `dl launch train.py` | [Start the script from a function](#start-a-script-that-you-already-have). |
| `dl runnable bind` and `dl runnable execute` | Import the function in a script, decorate it with `@dls.udf` and call `.remote()`. |

The service now returns `HOST_EXECUTION_REMOVED` for `dl launch` and
`dl runnable execute`, even with `--mount` or `--target`. You can still read
earlier results. An older service may still accept those commands.

You can still use a host you own for [`dl run --target`](https://cli.dreamlake.ai/runs),
[`dl runnable run --target`](https://cli.dreamlake.ai/registered-udf),
[private runs](https://docs.dreamlake.ai/lakeshore/private-runs) and terminal sessions.

## Which service gets the run

If a run goes to the wrong place, run `dl lakeshore status` and check the first three
settings below for old values. A function with `compute` in its `RunConfig` runs on that
connection and ignores this list. For all others, the SDK uses the first configuration
it finds, in this order.

1. `LAKESHORE_URL` together with `LAKESHORE_CLIENT_TOKEN` and `LAKESHORE_NAMESPACE`
   selects that service.
2. `LAKESHORE_HOME` selects a local queue in that directory. Everything stays
   on your computer. See [Quick start](https://docs.dreamlake.ai/lakeshore/quickstart).
3. `DREAMLAKE_SERVER` or a login saved by an older Lakeshore client in
   `~/.config/lakeshore/auth.yml`.
4. Your `dl login`. The SDK uses the compute connection in `DREAMLAKE_LAKESHORE`
   (`<namespace>/<connection>`, or only the name of a connection in your default namespace), then
   `compute:` in the nearest `.dreamrc`, then the one you saved with
   `dl lakeshore use --global`. If you haven’t chosen any, it uses the connection of
   your default namespace. That is `namespace:` in the nearest `.dreamrc`, or the
   namespace you selected with `dl su`.

    Try the queue and worker on one computer without a server.

    Put your data in DreamLake or connect storage you already use.

    Give your namespace access to compute as an owner.

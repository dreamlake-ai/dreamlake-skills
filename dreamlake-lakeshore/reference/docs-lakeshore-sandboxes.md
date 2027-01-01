<!-- generated from https://docs.dreamlake.ai/lakeshore/sandboxes.md at 0.1.467 bf912a57c; do not edit -->

# Sandboxes

A sandbox is a container on a remote machine that stays open. Your program runs commands in
it and copies files in and out, until you end it.

```python file="sandbox.py"
import dreamlake.lakeshore as dls

with dls.Sandbox.create() as sb:
    print(sb.exec("python --version").stdout)
```

The end of `with` ends the sandbox, also after an error or Ctrl-C. With a GPU and your own files:

```python
# Open for one hour at most.
cfg = dls.RunConfig(resources={"gpu": 1}, timeout_s=3600)

with dls.Sandbox.create(config=cfg) as sb:
    sb.upload("train.py", "train.py")
    r = sb.exec("python train.py --steps 1000", check=True)
    print(r.stdout)
    sb.download("model.pt", "model.pt")
```

You need `dreamlake-lakeshore` 0.7.0 or newer, 0.8.0 or newer for [`asyncio`](#use-it-with-asyncio),
0.9.0 or newer for [groups](#groups), 0.10.0 or newer for [secrets](docs-lakeshore-secrets.md), 0.11.0 or
newer for [an image that you choose](docs-lakeshore-own-images.md) or for [root](docs-lakeshore-root.md), and 0.12.0 or
newer for [a private image](docs-lakeshore-own-images.md#use-a-private-image). Log in and choose the compute
connection [as for a function run](docs-lakeshore-function-runs.md#1-install-and-log-in).

The [sandbox API for agents](https://docs.dreamlake.ai/agents/sandboxes) is something else: processes directly on a host.

## Sandbox or function

Use a [function](docs-lakeshore-function-runs.md) when you know beforehand what will run. Use a
sandbox when the next step depends on the last one, as for an agent that writes and tests code.

|           | Function                             | Sandbox                                               |
| --------- | ------------------------------------ | ----------------------------------------------------- |
| Your code | Your project is sent with every run. | It starts empty. You upload what you need.            |
| You get   | The return value                     | The output and exit status of each command, and files |
| It ends   | When the function returns            | When you end it, or [at a limit](#when-it-ends)       |

The rest is the same: [resources and their defaults](docs-lakeshore-function-runs.md#say-what-the-function-needs),
[installed packages](docs-lakeshore-function-runs.md#your-code-and-packages), internet access,
the queue, and who may start one. Without `image`, the sandbox has the Python version of the program that
opens it. For other software, choose [another image](docs-lakeshore-own-images.md#use-it-in-a-sandbox),
or install it [as root](docs-lakeshore-root.md#use-it-in-a-sandbox).

## Open a sandbox

`dls.Sandbox.create()` returns when the sandbox is ready. If all machines are busy, it waits and
says why. Ctrl-C cancels it.

| Argument         | Meaning                                                                      | Default                                                 |
| ---------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------- |
| `config`         | A `RunConfig`, or a dict such as `{"resources": {"gpu": 1}}`                 | 1 core, 2 GiB of memory (16 GiB with a GPU), 10 minutes |
| `queue`          | The queue it waits in                                                        | `"default"`                                             |
| `output`         | A `dls.Output`: where [files are kept](#files-that-are-kept)                 | Your private Source                                     |
| `idle_timeout_s` | End it when nobody has used it for this many seconds. `None` turns this off. | `600`                                                   |

In `config` you can set `resources`, `timeout_s`, `env`, `secrets`, `run_setup`,
[`image`](docs-lakeshore-own-images.md), [`image_secret`](docs-lakeshore-own-images.md#use-a-private-image),
[`root`](docs-lakeshore-root.md), `priority`, `compute` and `keep_files`.
`timeout_s` is how long the sandbox may stay open, for all commands together. `run_setup` runs once,
before you get the sandbox.

> **Warning:** Do not put a token or a password into `env`, a command or a file. In an organization, all members
>   can read the start of each command and its output. Store the token in your Vault and use
>   [secrets](docs-lakeshore-secrets.md#use-it-in-a-sandbox).

## Run commands

`exec` waits for the end of the command, like `subprocess.run`.

```python
# A string goes to bash.
r = sb.exec("ls -l | wc -l")

# A list runs as it is, without a shell.
r = sb.exec(["python", "eval.py", "--name", "run 1"])

r = sb.exec("python -m pytest", cwd="project", env={"SEED": "1"},
            timeout_s=60, check=True)
```

- **A command that fails** raises no error. Look at `r.returncode`, or pass `check=True` to get
  `dls.CommandFailed`.
- **A command that takes too long** is stopped after its own `timeout_s`, with
  `dls.CommandTimeout`. The sandbox stays open.
- **Every command is a new process.** Files stay for the next one. `cd` and `export` do not, so
  use `cwd` and `env`.
- **Out of memory:** a process is killed, usually with `returncode` 137, and a message says so.
  The sandbox usually stays open.
- **Ctrl-C** during `exec` stops the command. The sandbox stays open, unless `with` ends it.
- **Your network fails or your computer sleeps:** the command goes on, and `exec` waits until the
  connection is back. No command runs twice. If you come back more than an hour later, the output
  can be missing. If the sandbox has ended by then, `exec` can raise [the reason](#errors) instead.
- **Your login expires:** the next call asks for `dl login`. After that, the same `sb` works again.

`start` returns at once, like `subprocess.Popen`. Use it for live output or several commands at once.

```python
server = sb.start("python serve.py --port 8000")
for line in server.stdout:    # lines as they come
    if "ready" in line:
        break
print(sb.exec("python client.py").stdout)
server.kill()
```

You get a `Process` with `stdout`, `stderr`, `returncode`, `poll()`, `wait(timeout=None)` and
`kill()`. You need not read the output. A command that writes faster than the connection takes it
is slowed down for some seconds, and then output can be missing.

**Output that has arrived is not lost.** After Ctrl-C, you can go on reading where you were. After
the end of the sandbox, a loop gives the lines that are left and then raises. `read()` raises
first: call it again to get the text.

## Copy files

```python
# Between your computer and the sandbox: a file or a folder
sb.upload("project", "project")
sb.download("project/out", "results/run-1")
sb.write_text("config.json", '{"lr": 0.001}')
text = sb.read_text("metrics.json")

# Between DreamLake and the sandbox
sb.upload(dls.Source("my-team/robot-logs") / "run-042", "data")
sb.download("checkpoints", dls.Output("my-team/experiments/ppo"))
```

- **The second argument is the new name.** A file of that name is replaced, a folder is merged.
- **With a `/` at its end, it is the folder to copy into:** `sb.upload("train.py", "src/")` makes
  `src/train.py`.
- **Paths in the sandbox** start at `/workspace`. You can write there and in `/tmp`. On your
  computer, `~` is your home folder.
- **DreamLake files** go straight to the machine and back, not through your computer.
- **A folder is uploaded with everything in it**, also what `.gitignore` names. Files that
  [look like credentials](docs-lakeshore-function-runs.md#your-code-and-packages) and links that lead out
  of the folder are left out, and a message names them. A file that you name yourself is always sent.
- **Large files** between your computer and the sandbox need storage named `code-staging` in the
  connected Lakeshore namespace, with credentials that may read and write objects below `transfer/`.
  Without that storage you can upload 1 MiB and download 8 MiB at a time. For larger files, use a
  `dls.Source` or a `dls.Output`, which need no such storage.

**Where a download to DreamLake goes.** Each sandbox has a folder of its own below the place that
you name, and a file keeps its path from `/workspace` on. A message says where. The last line above
makes:

```text
my-team/experiments/ppo/<date and time>-<random>/<sandbox ID>/checkpoints/…
```

The same path again replaces the older file. If the path is a link, you get the content that it
leads to, under the name of the link. Links inside a folder are left out, and a message names them.

## Files that are kept

DreamLake saves the files that your commands create or change in `/workspace`, also when the
sandbox ends at a limit. They go to your private Source `function-files-<your name>`, or to the
`output` that you chose, in a folder like the one above. Get them after the end of the sandbox:

```python
with dls.Sandbox.create() as sb:
    sb.exec("echo 0.93 > score.txt")

files = dls.outputs(sb.id)          # waits until they are saved
files.folder.download("results")    # results/<sandbox ID>/score.txt
```

**While your program has the sandbox open, `dls.outputs` raises an error.** Leave `with` or call
`sb.terminate()` first. Before the end, use `sb.download`.

Files that you uploaded and nobody changed are not saved, and neither is `/tmp`. The
[rules for functions](docs-lakeshore-function-runs.md#files-that-a-function-writes) say what else is
skipped. To save nothing, set `RunConfig(keep_files=False)`.

`dls.logs(sb.id)` returns the log with the commands and their output.

## When it ends

A sandbox ends for good when one of these happens:

- The `with` block ends, or you call `sb.terminate()` or `dls.cancel(sb.id)`.
- It has been open for `timeout_s`.
- Nobody has used it for `idle_timeout_s`. It is in use while a program that opened it, or found it
  with `get`, is connected, and while a command or a copy runs. A process that a command left in the
  background does not count.
- It uses more disk than it has, the whole container runs out of memory, or its machine fails.

Commands that still run end with it, and `exec` raises the [error](#errors) that says why.

**A computer that sleeps is not connected.** Choose a longer `idle_timeout_s` if you work on a laptop.

**Without `with`, it stays open when your program ends**, until nobody has used it for
`idle_timeout_s` or `timeout_s` is over, whichever comes first. It holds its GPU until then. Note
`sb.id`: the next program needs it.

```python
sb = dls.Sandbox.get(sandbox_id)
print(sb.exec("ls").stdout)
sb.terminate()                      # frees the GPU
```

If the first program named the compute in its code, name it here too:
`dls.Sandbox.get(sandbox_id, compute="my-team/gpu-cluster")`.

## Use it with asyncio

`dls.AsyncSandbox` is the same sandbox for programs that use `asyncio`: the same names, parameters,
results and errors, with `await`. This opens 20 sandboxes at the same time. If there is no room for
all, the others wait:

```python file="many.py"
import asyncio
import dreamlake.lakeshore as dls

async def attempt(seed):
    async with dls.AsyncSandbox.create() as sb:
        r = await sb.exec(["python", "-c", f"print({seed} ** 2)"], check=True)
        return int(r.stdout)

async def main():
    print(await asyncio.gather(*(attempt(seed) for seed in range(20))))

asyncio.run(main())
```

Lines of output come with `async for`:

```python
server = await sb.start("python serve.py --port 8000")
async for line in server.stdout:
    if "ready" in line:
        break
await server.kill()
```

- **Without `async with`:** `sb = await dls.AsyncSandbox.create()`, and `await sb.terminate()` in a
  `finally`. Otherwise the sandbox stays open after an error or a cancel.
- **`sb.id` and `server.returncode` are plain values.** All methods need `await`, also `poll()`.
- **Cancelling a task stops what it does:** the command of an `exec`, a sandbox that is not open yet,
  a copy. `asyncio.timeout()` and `TaskGroup` cancel in the same way. If you cancel `wait()` or a
  read, the command goes on, and no output is lost.
- **Without a network, nothing can be stopped.** Cancelling a command then takes about 10 seconds, and
  the end of `async with` about 20. A message says what may still run.
- **Other calls block**, such as `dls.outputs`, `dls.logs`, `dls.cancel` and the download of a
  `dls.Source`. Use a thread: `await asyncio.to_thread(dls.outputs, sb.id)`, after the end of the
  sandbox.
- **Hundreds at the same time need many connections:** about two for each sandbox with a running
  command. If your system does not allow so many, a message says so. Run `ulimit -n 8192` in the shell
  first. macOS usually allows 256.

## Groups

Use a group when one task needs several containers that talk to each other and are otherwise apart,
such as a server and the program that tests it. Its sandboxes start together on one machine and
reach each other by name. Each has its own files, processes, memory, variables and `localhost`.

```python file="group.py"
import dreamlake.lakeshore as dls

# HTTP/1.1 keeps connections open.
SERVER = "python -m http.server 8000 --bind 0.0.0.0 --protocol HTTP/1.1"
CLIENT = """
import time
import requests

with requests.Session() as http:
    while True:
        try:
            print(http.get("http://server:8000/hello.txt").text)
            break
        except requests.ConnectionError:    # the server is not ready yet
            time.sleep(0.2)
"""

small = {"resources": {"memory": "1GiB", "disk": "5GiB"}}
members = {"server": small, "client": small}

with dls.SandboxGroup.create(members, config={"timeout_s": 1800}) as g:
    g["server"].write_text("hello.txt", "Hello from the server")
    g["server"].start(SERVER)
    g["client"].write_text("client.py", CLIENT)
    r = g["client"].exec("python client.py", check=True, timeout_s=60)
    print(r.stdout)
```

`g["server"]` is a sandbox with everything on this page. The end of `with` ends the whole group.
If the server never answers, `print(dls.logs(g.id))` shows why.

`resources`, `env`, [`secrets`](docs-lakeshore-secrets.md#use-it-in-a-sandbox), `run_setup`,
[`image`](docs-lakeshore-own-images.md#use-it-in-a-group),
[`image_secret`](docs-lakeshore-own-images.md#in-a-sandbox-and-in-a-group) and
[`root`](docs-lakeshore-root.md#use-it-in-a-group) are for each sandbox. Everything else is for the whole group:
`timeout_s`, `priority`, `compute` and `keep_files` in `config`, and `queue`, `output` and
`idle_timeout_s` as [for one sandbox](#open-a-sandbox).

- **Name all sandboxes at the start.** You cannot add one later. A name has up to 32 lowercase
  letters, digits and `-`, and begins with a letter.
- **One machine must have room for all of them.** Each gets 50 GiB of disk if you do not ask for
  less, so six of them need 300 GiB. All GPUs of a group are of one type.
- **`create` returns when all are ready.** If one cannot start or its `run_setup` fails, the group
  ends, and the error names it.
- **A server must listen on `0.0.0.0`**, not only on `localhost`. `create` does not wait for it, so
  let the client try again until it answers. Nothing outside the group can connect to it.
- **Keep connections open.** Use one `requests.Session` or `httpx.Client` for many requests, and a
  server that keeps them open too. The number of new connections is [limited](#limits). Above that,
  a new one fails at once with "Network is unreachable", and open ones go on.

**End one of them** before you fetch a result that it could still change:

```python
# Returns when nothing runs in the client any more.
g["client"].terminate()
# result.json is a file that your server wrote.
g["server"].download("result.json", "result.json")
```

The others go on. A server may still be working on a request that it received before that. If this
can change the result, wait until it is done.

Later commands in the ended sandbox raise `RunCancelled`. It cannot start again, and its resources
stay reserved until the group ends. If `terminate()` raises an error, the sandbox may still run:
call it again.

**The group ends** for the same reasons as [one sandbox](#when-it-ends), and also when one of its
sandboxes fails, for example because it uses more disk than it has. The error names it.

**The group has one ID**, `g.id`, and `g["server"].id` is the same one. So `dls.cancel` ends the whole
group. The [files that are kept](#files-that-are-kept) come from `dls.outputs(g.id)`, in a folder for
each name, such as `<group ID>/server/…`. In `dls.logs(g.id)`, every line says which sandbox it is
from. If the group has secrets, read
[who must not get this log](docs-lakeshore-secrets.md#use-it-in-a-sandbox). `dls.SandboxGroup.get(group_id)`
finds an open group from another program.

With `asyncio`, use `dls.AsyncSandboxGroup`:

```python
async with dls.AsyncSandboxGroup.create(members) as g:
    r = await g["client"].exec("python --version")
```

## Limits

| Limit                                      | Value                                                                                              |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| Commands and copies at the same time       | 64 in a sandbox, 256 in a group. More wait for their turn.                                         |
| Sandboxes in a group                       | 16                                                                                                 |
| Connections from one sandbox to the others | In a group of 2: 4,096 open, and 12,288 new ones in two minutes. In a group of 6: 1,365 and 4,096. |
| Output of `exec`                           | The last 8 MiB of `stdout` and of `stderr`. For more, use `start` or write to a file.              |
| Output of `start` that you have not read   | The last 64 MiB of each                                                                            |
| Output while your program is not connected | The last 8 MiB of each                                                                             |
| The log of a sandbox or a group            | About 2,500 commands and 8 MiB of output. In a group, each sandbox has an equal part.              |
| Upload from a `dls.Source`                 | 1,000 files at a time                                                                              |
| Not supported                              | Keyboard input, ports that are open to the outside                                                 |

## Errors

| Error                                    | What it means                                                                                                                                                                         |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `CommandFailed`                          | The command failed and you asked for `check=True`. The error has `returncode`, `stdout` and `stderr`.                                                                                 |
| `CommandTimeout`                         | The command ran longer than its own `timeout_s`.                                                                                                                                      |
| `TimeoutError` from `wait(timeout)`      | The command has not ended yet. It goes on.                                                                                                                                            |
| `FileNotFoundError`                      | The file, the `cwd` or the program in a list does not exist. In a string, a missing program is `returncode` 127.                                                                      |
| `PermissionError`                        | A copy names a path outside `/workspace` and `/tmp`.                                                                                                                                  |
| `RunCancelled`                           | The sandbox was ended or cancelled.                                                                                                                                                   |
| `RunTimeout`                             | The sandbox was open for `timeout_s`, or nobody used it for `idle_timeout_s`.                                                                                                         |
| `DiskLimitExceeded`, `OutOfMemory`       | The sandbox needed more than its `disk` or `memory`, and has ended. Ask for more.                                                                                                     |
| `WorkerLost`, `PlatformError`            | The machine stopped responding, or the sandbox failed there. Create a new one.                                                                                                        |
| `Unsatisfiable`                          | No machine is large enough, or none can run sandboxes. The message says what is missing.                                                                                              |
| `SecretError`                            | A path in `secrets` or `image_secret` is wrong, or was removed. See [Secrets](docs-lakeshore-secrets.md#errors) and [Use a private image](docs-lakeshore-own-images.md#if-the-login-does-not-work). |
| `ImageError`                             | The `image` cannot be used. The message says why. See [Own images](docs-lakeshore-own-images.md#errors).                                                                                     |
| `SetupFailed`                            | A command in `run_setup` failed.                                                                                                                                                      |
| `RuntimeError` from `dls.outputs`        | The sandbox is [still open](#files-that-are-kept) in this program.                                                                                                                    |
| `ControlPlaneError` with `NOT_SUPPORTED` | The Lakeshore service does not know sandboxes, groups, secrets, images or root. Ask its operator to update it.                                                                        |
| `ControlPlaneError` with `NO_STORAGE`    | The file is too large without [`code-staging`](#copy-files).                                                                                                                          |

Errors about the login, the compute connection and Sources are
[those of a function run](docs-lakeshore-function-runs.md#when-something-goes-wrong).

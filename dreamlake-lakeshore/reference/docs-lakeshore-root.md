<!-- generated from https://docs.dreamlake.ai/lakeshore/root.md at 0.1.469 2409760e7; do not edit -->

# Root and system packages

A function or a sandbox normally runs as an ordinary user, who cannot change the system of the
container. With `RunConfig(root=True)` it is root in its container. Use this for:

- **a system package:** `apt-get install`
- **a tool that installs itself into the system:** `npm install -g`
- **a program that must start as root**, such as nginx

Leave it out for everything else. A Python package only needs
[`pip install` in `run_setup`](docs-lakeshore-function-runs.md#your-code-and-packages).

Every run starts with a fresh container and installs the package again, also every input of a `.map()`. If
you always need the same one, use [an image that has it](docs-lakeshore-own-images.md). After its first download, it
starts faster, and it needs no root.

You need `dreamlake-lakeshore` 0.11.0 or newer. First
[install it, log in and choose a compute connection](docs-lakeshore-function-runs.md#1-install-and-log-in),
as for every function run.

Not every machine can give root. If no machine of your connection can, the submit says so, and nothing
runs.

## Use it in a function

`run_setup` runs as root too, before the function:

```python file="ffmpeg.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(
    root=True,
    run_setup=["apt-get update && apt-get install -y ffmpeg"],
)

@dls.udf(config=cfg)
def where() -> str:
    import shutil
    return shutil.which("ffmpeg")

if __name__ == "__main__":
    print(where.remote())
```

The run first shows everything that `apt-get` prints. The last line is the result:

```text
/usr/bin/ffmpeg
```

Always run `apt-get update` first. Without it, `apt-get` does not find the package.

## Use it in a sandbox

Here a command installs the package:

```python file="sandbox.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(root=True)

with dls.Sandbox.create(config=cfg) as sb:
    sb.exec("apt-get update && apt-get install -y sqlite3", check=True)
    r = sb.exec("sqlite3 :memory: 'select 40 + 2'", check=True)
    print(r.stdout)    # 42
```

`dls.AsyncSandbox` takes the same `config`.

## Use it in a group

In a [group](docs-lakeshore-sandboxes.md#groups), say it for each sandbox that needs it. Here only the web
server is root, in [an image of its own](docs-lakeshore-own-images.md):

```python file="group.py"
import dreamlake.lakeshore as dls

FETCH = "import requests; print(requests.get('http://web').status_code)"

members = {
    "web": dls.RunConfig(image="nginx:1.27", root=True),
    "client": {},
}

with dls.SandboxGroup.create(members) as g:
    g["web"].exec("nginx", check=True)
    r = g["client"].exec(["python", "-c", FETCH], check=True)
    print(r.stdout)    # 200
```

In the `config` of the whole group, `root` is an error.

## Use a GPU

Ask for the GPU as always. Nothing but `root=True` changes:
`dls.RunConfig(root=True, resources={"gpu": 1})`.

PyTorch in the platform's image uses the GPU. So does PyTorch in
[an image of your own](docs-lakeshore-own-images.md#use-a-gpu).

## What root can do

- **Write everywhere in the container**, except in input files. What it writes counts toward `disk`, also
  an installed package. The image itself does not.
- **Run programs as another user**, with `su`. `/workspace` belongs to root, so give that user a folder
  first: `install -d -o postgres /workspace/db`. A script that calls `sudo` needs the package `sudo`.

**Only the usual files are kept:** those in `/workspace`, and for a function also those in your project.
Everything else is gone with the container, so write results there. `sb.upload` and `sb.download` take
only paths in `/workspace` and `/tmp`, also with root. Use a command to copy a file from there to another
folder.

The log, secrets and [who can see a run](docs-lakeshore-function-runs.md#who-can-see-your-runs) are the same as
without root. `.local()` and the [local queue](https://docs.dreamlake.ai/lakeshore/quickstart) ignore `root`.

## What root cannot do

You are root in this one container only, not on the machine and not in other sandboxes. These fail, for
example with `Operation not permitted` or `Read-only file system`:

- mounting a file system, making a device or loading a kernel module
- changing settings of the kernel with `sysctl`, or of the network
- `systemctl`, and Docker inside the container

## Start a service

A service does not start by itself, also not after `apt-get install`. Start its program with a command,
for example `nginx` and not `systemctl start nginx`.

- **nginx from `apt-get`** also listens on IPv6, which some machines do not have. It fails there with
  `Address family not supported by protocol`. Remove the lines for IPv6 before you start it:

  ```bash
  sed -i '/\[::\]/d' /etc/nginx/sites-available/default
  ```

- **PostgreSQL and some other servers refuse to run as root.** In the image `postgres:17`, the command
  `docker-entrypoint.sh postgres` works as in Docker: it changes to another user itself. For other
  programs, use `su postgres -c '…'`. Or leave out root, as in
  [this example](docs-lakeshore-own-images.md#use-it-in-a-group).

## Errors

| Error                                                                                                        | What to do                                                                                                                                                                                                 |
| ------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `Read-only file system` or `Permission denied` from `apt-get`                                                | The run has no root. Set `root=True`.                                                                                                                                                                      |
| `SetupFailed`                                                                                                | A command in `run_setup` failed, such as `apt-get`. The message names it, and the log says why.                                                                                                            |
| `DiskLimitExceeded`                                                                                          | Packages and files need more than `disk`. Ask for more.                                                                                                                                                    |
| `PlatformError` that says `submit it again`                                                                  | The part of the machine that runs containers with root has ended. Submit again.                                                                                                                            |
| `ValueError` with `root must be True or False`                                                               | Write `True`, not `1` or `"yes"`.                                                                                                                                                                          |
| `TypeError` with `unexpected keyword argument 'root'`, or `ValueError` with `cannot be said for one sandbox` | The SDK is older than 0.11.0. Run `pip install -U dreamlake-lakeshore`.                                                                                                                                    |
| `ControlPlaneError` with `NOT_SUPPORTED`, or `Unsatisfiable` with `no machine here can run … root yet`       | The Lakeshore service or its machines cannot give root yet. The message says which. Ask the people who run your Lakeshore service. Until then, use [an image that has the package](docs-lakeshore-own-images.md). |

## Limits

| Limit                             | Value                                                                                                                           |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Connections to the internet       | 4,096 open, and 12,288 new ones in two minutes. One more fails with `Network is unreachable`.                                   |
| The same without TCP, such as DNS | 1,024 open, and 3,072 new ones in three minutes                                                                                 |
| In a group                        | All sandboxes share these numbers. Each has at least an eighth.                                                                 |
| Speed of downloads                | Up to about 1 Gbit/s. On a very fast line, one connection to a server nearby can be much slower. Several at the same time help. |

This is for connections that your code opens itself, for example with `pip install`. Files that DreamLake
moves do not count: a `dls.Source`, results, files that are kept, and `upload` and `download` of a sandbox.

A run with an image of your own has these limits too, also without root. All such runs on one machine share
the speed of downloads, so one can be slower while others download.

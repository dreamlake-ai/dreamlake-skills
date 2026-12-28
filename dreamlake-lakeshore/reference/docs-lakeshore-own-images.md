<!-- generated from https://docs.dreamlake.ai/lakeshore/own-images.md at 0.1.440 0cbdd9b58; do not edit -->

# Own images

A function or a sandbox normally runs in the platform's image. If it needs other software, such as a
database, a system package or another version of PyTorch, name a public container image in
`RunConfig(image=…)`.

If only a Python package is missing, [`run_setup`](docs-lakeshore-function-runs.md#your-code-and-packages) is
usually enough.

You need `dreamlake-lakeshore` 0.11.0 or newer. First
[install it, log in and choose a compute connection](docs-lakeshore-function-runs.md#1-install-and-log-in),
as for every function run. To use an image that exists, your computer needs no Docker.

Not every machine can run other images yet. If no machine of your connection can, the submit says so,
and nothing runs.

## Use it in a function

The image must have the Python version that you submit from. `python --version` prints yours. If it is
not 3.12, change the number in the name of the image.

```python file="system.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(image="python:3.12-slim-bookworm")

@dls.udf(config=cfg)
def system() -> str:
    import platform
    return platform.freedesktop_os_release()["PRETTY_NAME"]

if __name__ == "__main__":
    print(system.remote())
```

```text
Debian GNU/Linux 12 (bookworm)
```

## Use it in a sandbox

A sandbox needs no Python in its image.

```python file="node.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(image="node:22-slim")

with dls.Sandbox.create(config=cfg) as sb:
    print(sb.exec("node --version", check=True).stdout)
```

`dls.AsyncSandbox` takes the same `config`.

## Use it in a group

In a [group](docs-lakeshore-sandboxes.md#groups), name the image of each sandbox. Here one is a PostgreSQL
server, and the other one sends it a query:

```python file="group.py"
import dreamlake.lakeshore as dls

START = """
initdb --auth=trust -U app -D /tmp/db > /dev/null
echo 'host all all all trust' >> /tmp/db/pg_hba.conf
pg_ctl -D /tmp/db -l log -w -o "-k /tmp -c listen_addresses='*'" start
"""

QUERY = """
import psycopg
with psycopg.connect("host=db user=app dbname=postgres") as db:
    print(db.execute("select 40 + 2").fetchone()[0])
"""

members = {
    "db": dls.RunConfig(image="postgres:17"),
    "app": dls.RunConfig(
        image="python:3.12-slim-bookworm",
        run_setup=["pip install -q 'psycopg[binary]'"],
    ),
}

with dls.SandboxGroup.create(members) as g:
    g["db"].exec(START, check=True)
    r = g["app"].exec(["python", "-c", QUERY], check=True)
    print(r.stdout)    # 42
```

The database needs no password, because nothing outside the group can reach it. A sandbox without `image`
gets the platform's. In the `config` of the whole group, `image` is an error.

## Use a GPU

The machine supplies the driver, and the image everything else, such as CUDA and PyTorch.

```python file="gpu.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(
    image="pytorch/pytorch:2.7.1-cuda12.8-cudnn9-runtime",
    resources={"gpu": 1},
)

@dls.udf(config=cfg)
def gpu() -> str:
    import torch
    return torch.cuda.get_device_name(0)

if __name__ == "__main__":
    print(gpu.remote())
```

This image has Python 3.11. If you have another version, let [uv](https://docs.astral.sh/uv/) supply it:

```bash file="terminal"
uv run --no-project --python 3.11 --with dreamlake-lakeshore gpu.py
```

Add `--with NAME` for every other package that your script imports on your computer.

If PyTorch says `no kernel image is available for execution on the device`, it is too old for this
GPU. Choose an image with a newer one.

## What the image needs

- **Every image** must be public and for `linux/amd64`, and have at most 40 GiB unpacked.
- **For a function**, it also needs Python 3.11 to 3.14 and glibc. The Python must be the same minor
  version as yours, such as 3.12. Images of Debian and Ubuntu have glibc, images of Alpine Linux do not.
  `dreamlake-lakeshore` need not be in it.
- **The Python that counts** is `python3` or `python` in the `PATH` that the image sets with `ENV`. It
  must not be below `/root`, also if you set `root=True`: most images close this folder to other users. This
  is where uv puts a Python that it installs as root.
- **For a sandbox**, it needs nothing more. Alpine Linux works too.

**The name** is the one that `docker pull` takes. A short one, such as `postgres:17`, is an image on
Docker Hub. For another registry, begin with its name: `ghcr.io/my-team/tools:1.0`. The registry must be
on the public internet and use HTTPS. Your computer must reach it too.

**If no public image has what you need**, install it [as root](docs-lakeshore-root.md) in every run, or build an
image. To build one, you need Docker and an account at a registry. This `Dockerfile` adds a system package:

```dockerfile file="Dockerfile"
FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y ffmpeg
```

```bash file="terminal"
docker login ghcr.io
docker build --platform linux/amd64 -t ghcr.io/my-team/tools:1.0 .
docker push ghcr.io/my-team/tools:1.0
```

Then make it public in the settings of the registry. On ghcr.io, a new package is private. Everybody can
download a public image, so put no password, token or private code into it.

## What the platform decides

- **Of the image's settings, only `ENV` counts.** `ENTRYPOINT`, `CMD`, `USER` and `WORKDIR` do not. So a
  database or a server in the image does not start by itself: start it with a command. What an entrypoint
  or a `.bashrc` sets up is missing too, such as an active conda environment. In a ROS image, begin the
  command with `source /opt/ros/jazzy/setup.bash &&`.
- **You are an ordinary user**, unless you set [`root=True`](docs-lakeshore-root.md). Without it, `apt-get install`
  fails, and you can write only in `/workspace` and `/tmp`, and a function also in your project. Tell a
  server to keep its files there.
- **Variables:** `env` and [`secrets`](docs-lakeshore-secrets.md) replace those of the image. `HOME`, `TMPDIR` and
  some others come from the platform.
- **Packages:** only those of the image are there, not
  [those of the platform's image](docs-lakeshore-function-runs.md#your-code-and-packages).

Resources, time limits, the log and the files that are kept are the same as without `image`. The network is
the same too, up to [its limits](#limits).
The image does not count toward `disk`.

## With other settings

- **`run_setup` runs in the image.** `pip install` needs an image with pip. `python:…` has it, plain
  Ubuntu and ROS images do not. Without [root](docs-lakeshore-root.md), it also fails if the image keeps its
  Python in a virtual environment that only root can write.
- **Secrets:** every program of the image that runs can read the `secrets` of the function or sandbox. Give
  them only to an image that you trust.
- **NumPy:** pass an array as an argument, not as a global variable. A global array from NumPy 2 cannot be
  loaded if the image has NumPy 1.
- **`.local()` and the [local queue](https://docs.dreamlake.ai/lakeshore/quickstart)** ignore `image`.
- **In a `.dreamrc`**, `image` is an error. Name it in the code.

In an organization, all members can see the name and the version of the image of a run.

## The first run downloads it

A machine downloads the image before its first run with it. That takes seconds for a small image and some
minutes for one of several GB. A message says how far it is, here broken into three lines:

```text
dreamlake: sandbox 01ARZ3NDEKTSV4RRFFQ69G5FAV waits until its machine
has downloaded the image docker.io/library/postgres:17: 111.8 MiB
of 159.7 MiB
```

This time does not count toward `timeout_s`. `dls.Sandbox.create` returns after the download. Later runs
on that machine start without it. When the machine needs the room, it deletes the images that were not
used for the longest time. Another machine downloads the image again.

## A tag or one exact version

`postgres:17` is a tag. Its owner can give it to a newer image at any time. A name without a tag means
`latest`.

When you submit, your program asks the registry which version the tag stands for, and the run gets exactly
that one. The program asks again after an hour, or after a run failed with `ImageError`. Until then, all its
runs get the same version, also those of a `.map()`. A `.map()` that goes on submitting for more than an
hour can get a newer one. A digest prevents that.

To get the same version every time, add its digest: `postgres:17@sha256:…`, with all 64 characters. The tag
is only a note then. This prints the digest of a tag, and so does the website of most registries:

```bash file="terminal"
docker buildx imagetools inspect postgres:17
```

Take the first one, below `Name`.

## Errors

If an image cannot be used, the submit raises `dls.ImageError`, and nothing runs. In a group, the message
lists all the wrong ones. An `ImageError` with a run ID comes from the machine. The function or the sandbox
has not started then.

| Error                                                                                                                        | What to do                                                                                                                                                                                       |
| ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `ImageError`: `has no such image, or it is private`                                                                          | Check the name. If the image is yours, [make it public](#what-the-image-needs).                                                                                                                  |
| `ImageError`: `has no such image, or not the tag …`, or `… not this version of it`                                           | Check the tag or the digest on the website of the registry.                                                                                                                                      |
| `ImageError`: `it is not for linux/amd64`                                                                                    | Build it with `--platform linux/amd64`, or choose another one.                                                                                                                                   |
| `ImageError`: `takes no more requests from your network for now`, or `allows no more downloads from this machine for now`    | The registry has a limit. Try again later, or name a copy in another registry. For `python:3.12-slim`, that is `public.ecr.aws/docker/library/python:3.12-slim`.                                 |
| `ImageError`: `does not answer`, or `answers too slowly`                                                                     | Without a run ID: check your network and the name of the registry, then submit again. With a run ID, the machine could not reach the registry. Submit again later.                               |
| `ImageError`: `is not in the public internet`                                                                                | Push the image to a public registry.                                                                                                                                                             |
| `ImageError`: `The image has Python 3.11, and the function was submitted with Python 3.12`                                   | Choose an image with your version, or [submit from the other one](#use-a-gpu).                                                                                                                   |
| `ImageError`: `The image has no glibc`, `The image has no Python`, or `The Python of the image does not start`               | Choose an image with Python that is made from Debian or Ubuntu, or use a [sandbox](docs-lakeshore-sandboxes.md).                                                                                        |
| `ImageError`: `the image is larger than 43 GB unpacked`, or `unpacked at most 40 GiB are possible`                           | Make it smaller. 43 GB and 40 GiB are the same size.                                                                                                                                             |
| `ImageError`: `does not have … any more`, or `does not give out … without a login`                                           | The image was deleted or made private after you submitted. Submit again. If that fails too, choose another tag.                                                                                  |
| `ImageError`: `the download of … was stopped after …`                                                                        | Submit again. Layers that are complete stay on the machine for some time.                                                                                                                        |
| `ImageError`: `there is no room for …`                                                                                       | Other images or files fill the machine. Try again later, or ask its operator.                                                                                                                    |
| `ImageError`: `the image cannot be used with a GPU: …`                                                                       | The message says why. If it says `Another try can help`, submit again. If not, correct the image or choose another one, or submit without a GPU.                                                 |
| `ModuleNotFoundError` in the function                                                                                        | The image does not have the package. Add it with `run_setup`, or to the image.                                                                                                                   |
| `ValueError` that begins with `image`, or `sandbox '…': image`                                                               | The name has the wrong form. Write it without `https://`, without a login and with lowercase letters before the tag. A digest needs all 64 characters.                                           |
| `ValueError` that says that `image` `was removed`, or `cannot be said for one sandbox`                                       | The SDK is older than 0.11.0. Run `pip install -U dreamlake-lakeshore`.                                                                                                                          |
| `ControlPlaneError` with `NOT_SUPPORTED`, or `Unsatisfiable` with `no machine here can run … with an image of their own yet` | The Lakeshore service or its machines cannot run other images yet. The message says which. Ask the people who run your Lakeshore service. Until then, use the platform's image with `run_setup`. |

`error.retryable` is `True` if the registry did not answer the submit, or takes no more requests for now.
Wait, then submit again. For an error with a run ID it is always `False`, also where the table says to
submit again.

## Limits

| Limit                 | Value                                                                                                                          |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Size of an image      | 40 GiB unpacked                                                                                                                |
| Time for one download | 30 minutes, and one second more for each 2 MB to download. That is about 2 hours for 10 GB.                                    |
| Internet              | For your own code: 4,096 open connections, and downloads with up to about 1 Gbit/s. See [all numbers](docs-lakeshore-root.md#limits). |
| Not supported         | Private images                                                                                                                 |

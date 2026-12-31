<!-- generated from https://docs.dreamlake.ai/lakeshore/own-images.md at 0.1.461 c5da7f6bc; do not edit -->

# Own images

A function or a sandbox normally runs in the platform's image. If it needs other software, such as a
database, a system package or another version of PyTorch, name a container image in `RunConfig(image=…)`.
For an image that only you or your team can download, see [Use a private image](#use-a-private-image).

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

## Use a private image

A private image needs your login for its registry. Store the login in your
[DreamLake Vault](docs-lakeshore-secrets.md) once, and name it with `image_secret`. This needs
`dreamlake-lakeshore` 0.12.0 or newer: `pip install -U dreamlake-lakeshore`. As for secrets, the Vault needs
a `dl login` and takes no API token.

These are the three steps for GitHub (`ghcr.io`). For [another registry](#other-registries), only the user
name and the password are different.

### 1. Make a token that can only read

Open [New personal access token (classic)](https://github.com/settings/tokens/new?scopes=read:packages) on
GitHub. Select `read:packages` and nothing else. Click **Generate token** and copy it. GitHub shows it only
once. A fine-grained token does not work with `ghcr.io`.

If the image belongs to an organization that uses single sign-on, click **Configure SSO** next to the new
token, then **Authorize** for this organization.

### 2. Store it in your Vault

The entry has two fields, `username` and `password`. In this command, replace `my-github-name` with your
user name on GitHub, and `alice` with your personal namespace, which `dl profile` prints. The command asks
for the token and does not show it:

```bash file="terminal"
python3 -c '
import getpass, json
user = "my-github-name"
token = getpass.getpass("Token: ")
print(json.dumps({"username": user, "password": token}))
' | dl vault add --name alice/ghcr --stdin-json
```

`HTTP 404` means that the path does not begin with your namespace, and `HTTP 409` that
[there is such an entry already](#when-the-token-ends).

### 3. Name it beside the image

```python file="private.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(
    image="ghcr.io/my-team/app:1.4",
    image_secret="alice/ghcr",
)

@dls.udf(config=cfg)
def version() -> str:
    import platform
    return platform.python_version()

if __name__ == "__main__":
    print(version.remote())
```

A private image must have [the same things](#what-the-image-needs) as a public one. For a function, that is
also the Python version that you submit from.

### When the token ends

Make a new token. Then look up the revision of the entry. This does not print the token:

```bash file="terminal"
dl vault show --name alice/ghcr
```

Run the command of [step 2](#2-store-it-in-your-vault) again, with this number at its end:
`--stdin-json --if-match <revision>`. Keep `--stdin-json`: without it, one text replaces both fields. Runs
that have not started get the new token.

For a shared entry, begin both commands with `dl vault --scope org:<id>`.

### With a team

For a login that everybody in a team or an organization can use, [store the entry in its
Vault](docs-lakeshore-secrets.md#share-a-secret-with-a-team-or-an-organization). In the code, only the path is
different: `image_secret="my-team/ghcr"`. In the command of step 2, write
`dl vault --scope org:<id> add --name my-team/ghcr --stdin-json`. `dl vault scopes` prints the ID and the
prefix.

Every member can read the token there, so it must be one that can only read.

### Other registries

The command of step 2 stores these too. Change `user`, and give each registry an entry of its own, such as
`alice/docker-hub`.

| Registry                         | `username`                      | `password`                                                                                 |
| -------------------------------- | ------------------------------- | ------------------------------------------------------------------------------------------ |
| Docker Hub                       | your Docker ID                  | a personal access token with **Repo Read-only**, not the default **Repo Public Read-only** |
| GitLab, `registry.gitlab.com`    | the user name of a deploy token | the deploy token, with `read_registry`                                                     |
| NVIDIA, `nvcr.io`                | `$oauthtoken`                   | a personal API key for **Private Registry**                                                |
| Google, `…-docker.pkg.dev`       | `_json_key`                     | the JSON key of a service account with the role **Artifact Registry Reader**               |
| Any other on the public internet | what `docker login` takes there | what `docker login` takes there                                                            |

The key of Google has many lines. This reads it from `key.json`:

```bash file="terminal"
python3 -c '
import json
key = open("key.json").read()
print(json.dumps({"username": "_json_key", "password": key}))
' | dl vault add --name alice/google --stdin-json
```

Private images of AWS (ECR) are not supported, because its passwords end after 12 hours. Copy the image to
another registry.

### In a sandbox and in a group

`dls.Sandbox.create(config=cfg)` takes the same `cfg`. In a group, name the login of each sandbox that needs
one. The others do not get it.

```python file="private_group.py"
import dreamlake.lakeshore as dls

members = {
    "app": dls.RunConfig(
        image="ghcr.io/my-team/app:1.4",
        image_secret="my-team/ghcr",
    ),
    "db": dls.RunConfig(
        image="alice/db:17",
        image_secret="alice/docker-hub",
    ),
    "test": {},
}

with dls.SandboxGroup.create(members) as g:
    for name in g:
        r = g[name].exec("cat /etc/os-release", check=True)
        print(name, r.stdout.splitlines()[0])
```

In the `config` of the whole group, `image_secret` is an error.

### When the login is checked

- **When you submit,** your program asks the registry with this login. If something is wrong, you get the
  error at once, and nothing runs. A yes counts for an hour in the same program.
- **When a run starts,** the machine asks the registry again, also if it has the image already. A yes counts
  for 10 minutes on that machine, for all runs with this login and this image. If the images
  of the run take longer to arrive, the machine asks once more before the start.
- **The registry must answer.** If it does not, the run fails after 5 minutes. If it asks for a longer pause,
  the run fails at once. With `image_secret`, this also counts for a public image. While your program waits
  for such a run, it says so once, here broken into two lines:

  ```text
  dreamlake: run 01ARZ3NDEKTSV4RRFFQ69G5FAV: waiting for ghcr.io
  to confirm the login of image_secret
  ```

- **If the registry refuses the login,** that counts for one minute on that machine. If you give the same
  token more rights, wait a minute, then submit again. A new token in the entry counts at once.
- **If you withdraw the token,** runs can still start for about 10 minutes on a machine that has the image. A run
  with `secrets` gets their values after the registry's yes. That can take up to 5 minutes, so such a run can
  start about 15 minutes after the yes. What has started goes on.

### What the login is used for

- **Your code does not get the login.** It is in no variable, file or command of the run. If your code
  needs it, name it in [`secrets`](docs-lakeshore-secrets.md) too.
- **While the image downloads, the login is in the memory of the machine.** Everybody who can log in to the
  machine or run commands on it could read it then. So store a token that can only read.
- **A public image takes `image_secret` too.** Docker Hub then counts the downloads for your account, not for
  your network.
- **For another image in one call,** such as `version.remote(_config={"image": …})`, the login stays only if
  the image is in the same registry. If not, name `image_secret` there too.
- **[The limits of secrets](docs-lakeshore-secrets.md#limits)** count for `image_secret` too.

### Who can read a private image

The image stays on the machine for some time, like every other one. Another run gets it only with a login
that may read it. Everybody who administers the machine, or can
[run commands on it](docs-lakeshore-function-runs.md#who-can-see-your-runs), can read it there.

### If the login does not work

| Error                                                                                                             | What to do                                                                                                                                                                                                                 |
| ----------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `SecretError`: `there is no such entry, or your account has no access to it`                                      | Check the path with `dl vault list`. For a shared one, use `dl vault --scope org:<id> list`.                                                                                                                               |
| `SecretError`: `the entry has no field`, or `is empty`                                                            | The entry needs both `username` and `password`. [Replace it](#when-the-token-ends).                                                                                                                                        |
| `SecretError`: `the entry has expired`                                                                            | Make a new token if it has ended too. [Replace the entry](#when-the-token-ends), and add `--expires-in 90d` for a new date.                                                                                                |
| `SecretError` with a run ID                                                                                       | The message has the reason. The entry was deleted, has expired or has other fields now; you lost the access; the run waited too long; or DreamLake did not answer for 5 minutes. Repair it and submit again.               |
| `ImageError`: `refuses the login in …`                                                                            | The user name or the token is wrong or has expired. If the message adds `or this login may not read the image`, check its rights too. Make a new token and [replace the entry](#when-the-token-ends).                      |
| `ImageError`: `has no such image or tag, or the login in … may not read it`                                       | Many registries do not say which it is. Check the name and the tag. Then check that this account can open the image on the website of the registry, and that the token can read it.                                        |
| One of the last two, and the image belongs to an organization on GitHub with single sign-on                       | [Authorize the token](#1-make-a-token-that-can-only-read) for the organization.                                                                                                                                            |
| `ImageError`: `has no such image, or it is private`                                                               | There is no `image_secret`. Name it, or correct the name of the image.                                                                                                                                                     |
| `ImageError`: `takes no more requests from the login in … for now`                                                | The registry has a limit for this account. Try again later, or name a copy in another registry.                                                                                                                            |
| `ImageError`: `AWS ECR (…) is not possible yet`                                                                   | Copy the image to [another registry](#other-registries).                                                                                                                                                                   |
| `ImageError` with a run ID: `does not give out … for the login of image_secret`                                   | The token was withdrawn, or the image deleted, after you submitted. Repair it and submit again.                                                                                                                            |
| `ImageError` with a run ID: `starts only after the registry has confirmed the login`                              | The registry did not answer, or takes no more requests for now. Submit again later.                                                                                                                                        |
| `ValueError`: `` `image_secret` is the login for the registry of `image` ``                                       | Name the `image` too.                                                                                                                                                                                                      |
| `TypeError` with `unexpected keyword argument 'image_secret'`                                                     | The SDK is older than 0.12.0. Run `pip install -U dreamlake-lakeshore`. In a dict, an older SDK says that `image_secret` `has no effect`, that a sandbox `has no use` for it, or that it `cannot be said for one sandbox`. |
| `ControlPlaneError` with `NOT_SUPPORTED`, or `Unsatisfiable` with `no machine here can run … a private image yet` | The Lakeshore service or its machines cannot use private images yet. The message says which. Ask the people who run your Lakeshore service.                                                                                |

## What the image needs

- **Every image** must be for `linux/amd64` and have at most 40 GiB unpacked.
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

**If no image has what you need**, install it [as root](docs-lakeshore-root.md) in every run, or build an image.
DreamLake does not build images. To build one, you need Docker and an account at a registry. This `Dockerfile` adds a system package:

```dockerfile file="Dockerfile"
FROM python:3.12-slim-bookworm
RUN apt-get update && apt-get install -y ffmpeg
```

```bash file="terminal"
docker login ghcr.io
docker build --platform linux/amd64 -t ghcr.io/my-team/tools:1.0 .
docker push ghcr.io/my-team/tools:1.0
```

For ghcr.io, `docker login` asks for your user name and a token (classic) with `write:packages`. Do not store
this one in the Vault for `image_secret`: a run needs only `read:packages`.

On ghcr.io, a new package is private. [Name your login](#use-a-private-image), or make the image public in
the settings of the registry. Everybody can download a public image, so put no password, token or private
code into it.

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
- **`.local()` and the [local queue](https://docs.dreamlake.ai/lakeshore/quickstart)** ignore `image` and `image_secret`.
- **In a `.dreamrc`**, both are an error. Name them in the code.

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
on that machine start without the download. For a private image,
[the registry is still asked](#when-the-login-is-checked). When the machine needs the room, it deletes the
images that were not used for the longest time. Another machine downloads the image again.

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
has not started then. Errors about `image_secret` are
[in a table of their own](#if-the-login-does-not-work).

| Error                                                                                                                        | What to do                                                                                                                                                                                                                 |
| ---------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ImageError`: `has no such image, or it is private`                                                                          | Check the name. If the image is private, [name your login](#use-a-private-image).                                                                                                                                          |
| `ImageError`: `has no such image, or not the tag …`, or `… not this version of it`                                           | Check the tag or the digest on the website of the registry.                                                                                                                                                                |
| `ImageError`: `it is not for linux/amd64`                                                                                    | Build it with `--platform linux/amd64`, or choose another one.                                                                                                                                                             |
| `ImageError`: `takes no more requests from your network for now`, or `allows no more downloads from this machine for now`    | The registry has a limit. Try again later, [name your login](#use-a-private-image) for a higher one, or name a copy in another registry. For `python:3.12-slim`, that is `public.ecr.aws/docker/library/python:3.12-slim`. |
| `ImageError`: `does not answer`, or `answers too slowly`                                                                     | Without a run ID: check your network and the name of the registry, then submit again. With a run ID, the machine could not reach the registry. Submit again later.                                                         |
| `ImageError`: `is not in the public internet`                                                                                | Push the image to a registry on the public internet. It can stay private there.                                                                                                                                            |
| `ImageError`: `The image has Python 3.11, and the function was submitted with Python 3.12`                                   | Choose an image with your version, or [submit from the other one](#use-a-gpu).                                                                                                                                             |
| `ImageError`: `The image has no glibc`, `The image has no Python`, or `The Python of the image does not start`               | Choose an image with Python that is made from Debian or Ubuntu, or use a [sandbox](docs-lakeshore-sandboxes.md).                                                                                                                  |
| `ImageError`: `the image is larger than 43 GB unpacked`, or `unpacked at most 40 GiB are possible`                           | Make it smaller. 43 GB and 40 GiB are the same size.                                                                                                                                                                       |
| `ImageError`: `does not have … any more`, or `does not give out … without a login`                                           | The image was deleted or made private after you submitted. Submit again. If that fails too, choose another tag, or [name your login](#use-a-private-image).                                                                |
| `ImageError`: `the download of … was stopped after …`                                                                        | Submit again. Layers that are complete stay on the machine for some time.                                                                                                                                                  |
| `ImageError`: `there is no room for …`                                                                                       | Other images or files fill the machine. Try again later, or ask its operator.                                                                                                                                              |
| `ImageError`: `the image cannot be used with a GPU: …`                                                                       | The message says why. If it says `Another try can help`, submit again. If not, correct the image or choose another one, or submit without a GPU.                                                                           |
| `ModuleNotFoundError` in the function                                                                                        | The image does not have the package. Add it with `run_setup`, or to the image.                                                                                                                                             |
| `ValueError` that begins with `image`, or `sandbox '…': image`                                                               | The name has the wrong form. Write it without `https://`, without a login and with lowercase letters before the tag. A digest needs all 64 characters.                                                                     |
| `ValueError` that says that `image` `was removed`, or `cannot be said for one sandbox`                                       | The SDK is older than 0.11.0. Run `pip install -U dreamlake-lakeshore`.                                                                                                                                                    |
| `ControlPlaneError` with `NOT_SUPPORTED`, or `Unsatisfiable` with `no machine here can run … with an image of their own yet` | The Lakeshore service or its machines cannot run other images yet. The message says which. Ask the people who run your Lakeshore service. Until then, use the platform's image with `run_setup`.                           |

`error.retryable` is `True` if the registry did not answer the submit, or takes no more requests for now.
Wait, then submit again. For an error with a run ID it is always `False`, also where the table says to
submit again.

## Limits

| Limit                 | Value                                                                                                                          |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------ |
| Size of an image      | 40 GiB unpacked                                                                                                                |
| Time for one download | 30 minutes, and one second more for each 2 MB to download. That is about 2 hours for 10 GB.                                    |
| Internet              | For your own code: 4,096 open connections, and downloads with up to about 1 Gbit/s. See [all numbers](docs-lakeshore-root.md#limits). |
| Not supported         | Private images of AWS (ECR), and registries that are not on the public internet                                                |

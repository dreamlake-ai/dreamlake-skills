# Run a function or a sandbox in another container image

The platform's image does not have what the work needs, for example a database, a system package or
another PyTorch. The code names a container image, public or private, and the function or the sandbox
runs in it. What an image needs, limits and errors are in
[Own images](https://docs.dreamlake.ai/lakeshore/own-images.md). Read that page first.

1. Look whether `run_setup=["pip install -q NAME"]` is enough. If it is, use no other image: the
   platform's has PyTorch, NumPy and more, and starts without a download. If only a system package is
   missing, and few runs need it, [root](root.md) is enough.
2. Check the setup as in step 1 of [function runs](function-runs.md). The SDK must be 0.11.0 or
   newer: `pip install -U dreamlake-lakeshore`. An older one says that `image` was removed.
3. Choose the image. Use the one that the user names, or an official one of the program. Take a tag
   with a version, not `latest`. It must be for `linux/amd64` and have at most 40 GiB unpacked.
   - For a function: the same Python minor version as the program that submits it (3.11 to 3.14), and
     glibc, so no Alpine Linux. If they differ, choose another tag, or submit with
     `uv run --no-project --python 3.11 --with dreamlake-lakeshore SCRIPT.py`. Add `--with NAME` for
     every other package that the script imports.
   - For a sandbox: nothing more, not even Python.
   - A private image needs a login: [name it with `image_secret`](#a-private-image). Never put it into
     the name of the image.
   - If no image has what is needed, one must be built and pushed. DreamLake builds none.
     [Ask the user](#stop-and-ask) first. For a function, do not put its Python below `/root`.
4. Name it in the code. In a `.dreamrc` it is an error.

   ```python
   import dreamlake.lakeshore as dls

   cfg = dls.RunConfig(image="python:3.12-slim")

   @dls.udf(config=cfg)
   def check() -> str:
       import platform
       return platform.python_version()

   if __name__ == "__main__":
       print(check.remote())
   ```

   - `dls.Sandbox.create(config=cfg)` takes the same `cfg`. In a
     [group](sandboxes.md#several-containers-for-one-task), give `image` to each sandbox that needs
     one, not to the whole group.
   - The packages of the platform's image are not there. Install what the image lacks with
     `run_setup`. That needs pip in the image; plain Ubuntu and ROS images have none.
   - Without [`root=True`](root.md), `apt-get install` fails, and only `/workspace`, `/tmp` and the
     function's project can be written.
   - `ENTRYPOINT`, `CMD`, `USER` and `WORKDIR` do not count. Start a server with a command, let it
     listen on `0.0.0.0`, and give it a folder in `/tmp` or `/workspace` for its files. What an
     entrypoint sets up is missing: in a ROS image, run `source /opt/ros/jazzy/setup.bash` first, in the
     same command.
   - Bring large data with a `dls.Source`: what the code downloads itself comes with about
     1 Gbit/s at most. Runs with an own image or root on one machine
     share the speed of downloads, so one can be slower while others download.
   - For results that must be repeatable, add the digest: `NAME:TAG@sha256:…`.
5. Expect a wait. The first run on each machine downloads the image, which takes minutes for several
   GB. A line on stderr says how far it is. The time does not count toward `timeout_s`. Do not cancel
   and submit again: that only takes longer.
6. Report the name of the image with the result.

## A private image

The user stores the login for the registry in the DreamLake Vault, and the code names the entry. The run
does not get the login.

1. The SDK must be 0.12.0 or newer: `pip install -U dreamlake-lakeshore`. The Vault needs a `dl login`; it
   takes no API token.
2. Look for the entry. This prints names and no values:

   ```bash
   dl vault list -p NAMESPACE --to-json
   ```

   For an entry of an organization or a team, do it as in step 2 of [secrets](secrets.md). If several fit,
   ask the user which one to use. Never run `dl vault get`.

   If none fits, ask the user to make a token that can only read, and to store it. They run this in their
   own terminal and type the token there. Never ask for it in the conversation. Never take a login from
   another place either: not from `gh auth token`, `~/.docker/config.json`, a variable or a file. If the
   user pastes a token into the conversation, do not use or repeat it. Ask them to revoke it and to make a
   new one. Replace `USER` with their user name at the registry.

   ```bash
   python3 -c '
   import getpass, json
   user = "USER"
   token = getpass.getpass("Token: ")
   print(json.dumps({"username": user, "password": token}))
   ' | dl vault add --name NAMESPACE/ghcr --stdin-json
   ```

   For GitHub, the token is a personal access token (classic) with `read:packages` only. If the image
   belongs to an organization with single sign-on, the user must also authorize the token for it. What
   Docker Hub, GitLab, NVIDIA and Google need is in
   [Other registries](https://docs.dreamlake.ai/lakeshore/own-images.md#other-registries). Private images
   of AWS (ECR) are not supported.
3. Name the entry beside the image. Always write `RunConfig(image_secret=…)`, not a dict.

   ```python
   import dreamlake.lakeshore as dls

   cfg = dls.RunConfig(
       image="ghcr.io/my-team/app:1.4",
       image_secret="NAMESPACE/ghcr",
   )

   @dls.udf(config=cfg)
   def check() -> str:
       import platform
       return platform.python_version()

   if __name__ == "__main__":
       print(check.remote())
   ```

   - `dls.Sandbox.create(config=cfg)` takes the same `cfg`. In a group, give each sandbox its own
     `image_secret`, not the whole group.
   - If the code in the run needs the login too, name it in [`secrets`](secrets.md) as well.
   - The registry must answer when a run starts, also if the machine has the image already.
     Its yes counts for 10 minutes on that machine.
   - If Docker Hub limits the downloads of a public image, `image_secret` helps too: the downloads then
     count for the account of the user.

## When it fails

- `SecretError` that names `image_secret`: the entry is not there, the user has no access to it, it has
  expired, or a field is missing. Tell the user which entry to repair. The fields are `username` and
  `password`.
- `ImageError` with `refuses the login`: the user name or the token is wrong or has expired. The user makes
  a new token and runs the command of step 2 of [a private image](#a-private-image) again in their own
  terminal, with `--if-match REVISION` at its end. `dl vault show --name NAMESPACE/ghcr` prints the revision and no value. Without `--stdin-json`, one
  text replaces both fields.
- `ImageError` with `or the login in … may not read it`: many registries do not say which it is. Check the
  name and the tag. Then ask the user whether this account may read the image. On GitHub, an organization
  with single sign-on must authorize the token. After the same token got more rights, wait a minute before
  you submit again.
- `ImageError` with `or it is private`: there is no `image_secret`. Name it, or correct the name.
- `ImageError` with a run ID and `for the login of image_secret`: the token was withdrawn or the image
  deleted meanwhile. With `starts only after the registry has confirmed the login`: the registry did not
  answer. Submit again later.

- `ImageError` without a run ID: nothing was submitted. The message names each wrong image and the
  reason. Correct the name, or choose another image. If `error.retryable` is true, wait and try again;
  for a limit of the registry, name a copy of the image in another registry.
- `ImageError` with a run ID: nothing has started. The message says why, for example that the image has
  another Python version, no glibc or more than 40 GiB. After a download that took too long, submit
  again: complete layers stay. If the registry `allows no more downloads` or `does not answer`, or
  `there is no room for` the image, wait and submit again. `error.retryable` is always false here. If the
  image is not there `any more`, submit again, then choose another tag.
- `ModuleNotFoundError`: the image does not have the package. Add it with `run_setup`.
- `NOT_SUPPORTED`, or `no machine here can run …` with `an image of their own yet` or `a private image
  yet`: tell the user who has to act. The message says it.

## Stop and ask

- Before the first run with a private image on compute that other people use. The image stays on the
  machine for some time, and everybody who administers the machine or can run commands on it can read it.
- Before you push an image or make one public. The user runs `docker login` in their own terminal.
  Everybody can download a public one, so it must hold no password, no token and no private code.
- Before you give `secrets` to an image that is neither the user's nor an official one. Its programs can
  read them.

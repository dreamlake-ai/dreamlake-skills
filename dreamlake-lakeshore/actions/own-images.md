# Run a function or a sandbox in another container image

The platform's image does not have what the work needs, for example a database, a system package or
another PyTorch. The code names a public container image, and the function or the sandbox runs in it.
What an image needs, limits and errors are in
[Own images](https://docs.dreamlake.ai/lakeshore/own-images.md). Read that page first.

1. Look whether `run_setup=["pip install -q NAME"]` is enough. If it is, use no other image: the
   platform's has PyTorch, NumPy and more, and starts without a download. If only a system package is
   missing, and few runs need it, [root](root.md) is enough.
2. Check the setup as in step 1 of [function runs](function-runs.md). The SDK must be 0.11.0 or
   newer: `pip install -U dreamlake-lakeshore`. An older one says that `image` was removed.
3. Choose the image. Use the one that the user names, or an official one of the program. Take a tag
   with a version, not `latest`. It must be public, for `linux/amd64`, and have at most 40 GiB
   unpacked.
   - For a function: the same Python minor version as the program that submits it (3.11 to 3.14), and
     glibc, so no Alpine Linux. If they differ, choose another tag, or submit with
     `uv run --no-project --python 3.11 --with dreamlake-lakeshore SCRIPT.py`. Add `--with NAME` for
     every other package that the script imports.
   - For a sandbox: nothing more, not even Python.
   - Private images are not supported. Never put a login into the name.
   - If no public image has what is needed, one must be built and pushed. [Ask the user](#stop-and-ask)
     first. For a function, do not put its Python below `/root`.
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

## When it fails

- `ImageError` without a run ID: nothing was submitted. The message names each wrong image and the
  reason. Correct the name, or choose another image. If `error.retryable` is true, wait and try again;
  for a limit of the registry, name a copy of the image in another registry.
- `ImageError` with a run ID: nothing has started. The message says why, for example that the image has
  another Python version, no glibc or more than 40 GiB. After a download that took too long, submit
  again: complete layers stay. If the registry `allows no more downloads` or `does not answer`, or
  `there is no room for` the image, wait and submit again. `error.retryable` is always false here. If the
  image is not there `any more`, submit again, then choose another tag.
- `ModuleNotFoundError`: the image does not have the package. Add it with `run_setup`.
- `NOT_SUPPORTED`, or `no machine here can run … with an image of their own yet`: tell the user who
  has to act. The message says it.

## Stop and ask

- Before you push an image or make one public. Everybody can download it then. It must hold no
  password, no token and no private code.
- Before you give `secrets` to an image that is neither the user's nor an official one. Its programs can
  read them.

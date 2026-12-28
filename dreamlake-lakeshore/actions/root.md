# Give a function or a sandbox root

The work needs a system package, a tool that installs itself into the system (`npm install -g`), or a
program that must start as root. With `RunConfig(root=True)` the function or the sandbox is root in its
container. What root can and cannot do, limits and errors are in
[Root and system packages](https://docs.dreamlake.ai/lakeshore/root.md). Read that page first.

1. Look for a way without root. The default is an ordinary user, and that is right for most work.
   - A Python package: `run_setup=["pip install -q NAME"]`.
   - A package that every run needs, or many runs with `.map()`: use an [image](own-images.md) that has
     it. With root, each run installs it again.
2. Check the setup as in step 1 of [function runs](function-runs.md). The SDK must be 0.11.0 or newer:
   `pip install -U dreamlake-lakeshore`.
3. Set `root=True` in the code, and install the package in `run_setup`. Always run `apt-get update`
   first, in the same command.

   ```python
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

   - `dls.Sandbox.create(config=cfg)` takes the same `cfg`. In a sandbox, a command can install
     packages too: `sb.exec("apt-get update && apt-get install -y NAME", check=True)`.
   - In a [group](sandboxes.md#several-containers-for-one-task), give `root` only to the sandboxes that
     need it, not to the whole group.
   - It works with an `image` too. The Python of a function must still not be below `/root`.
   - For a GPU, add `resources={"gpu": 1}` as always. Nothing but `root=True` changes.
   - Write results to `/workspace` or the function's project. Everything else is gone at the end, also
     what was installed. Packages count toward `disk`.
   - Bring large data with a `dls.Source`: what the code downloads itself comes with about
     1 Gbit/s at most. Runs with root or an own image on one machine
     share the speed of downloads, so one can be slower while others download.
   - Start a service with its own command, not with `systemctl`. Run a program that refuses root with
     `su USER -c '…'`, and give that user a folder: `install -d -o USER /workspace/NAME`.
4. Report that the run had root, and why.

## When it fails

- `Read-only file system` or `Permission denied` from `apt-get`: the run has no root. Set `root=True`.
- `SetupFailed`: read the log for the message of `apt-get`.
- `Operation not permitted`, or `Read-only file system` for a kernel setting: root does not help with
  mounts, devices, kernel settings, the network configuration, `systemd` or Docker in the container. Do
  not look for a way around it. Tell the user.
- `Address family not supported by protocol` from nginx: remove the lines with `[::]` from its
  configuration.
- `unexpected keyword argument 'root'`: the SDK is older than 0.11.0.
- `NOT_SUPPORTED`, or `no machine here can run … root yet`: tell the user who has to act. The message
  says it. Until then, use an [image](own-images.md) that has the package.

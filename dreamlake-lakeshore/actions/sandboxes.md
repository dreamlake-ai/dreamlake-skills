# Run commands in a sandbox

A sandbox is a container on a machine of the
[chosen compute connection](function-runs.md#choose-the-compute). It stays open and takes
commands and files. Use it when the next step depends on the output of the last one. If you
know beforehand what will run, use a [function](function-runs.md).

Facts, limits and errors are in [Sandboxes](https://docs.dreamlake.ai/lakeshore/sandboxes.md).
Read that page first, and do not guess a parameter that it does not list. The sandboxes under
`docs.dreamlake.ai/agents/sandboxes` are something else: processes on a host, without isolation.

1. Check the setup as in step 1 of [function runs](function-runs.md). The SDK must be 0.7.0 or
   newer, for `asyncio` 0.8.0 or newer, and for a [group](#several-containers-for-one-task) 0.9.0
   or newer: `pip install -U dreamlake-lakeshore`.
2. Write the script. Ask only for the resources that the commands need, and set `timeout_s` for
   all of them together. No code is sent by itself: upload what the commands need.

   ```python
   import dreamlake.lakeshore as dls

   cfg = dls.RunConfig(resources={"gpu": 1}, timeout_s=3600)

   with dls.Sandbox.create(config=cfg) as sb:
       print("sandbox", sb.id)
       sb.upload("LOCAL_FOLDER", "project")
       sb.upload(dls.Source("NAMESPACE/SOURCE") / "PATH/IN/SOURCE", "data")
       r = sb.exec("python main.py ../data", cwd="project")
       print(r.returncode, r.stdout, r.stderr)
       sb.download("project/out", "LOCAL_RESULTS")
   ```

   - Look at `returncode` after every command, or pass `check=True`. A command that fails
     raises nothing by itself.
   - `cd` and `export` do not last until the next command. Use `cwd` and `env`.
   - A command needs a token: [secrets](secrets.md).
   - A command needs a program that is not there: install it as [root](root.md), or use an
     [image](own-images.md) that has it. The user names a container image: [own images](own-images.md).
   - For live output, or a server that runs meanwhile: `sb.start(…)`.
   - For a program that uses `asyncio`, or for many sandboxes at the same time:
     `dls.AsyncSandbox`. It has the same names, with `await` and `async with`. Other calls block,
     such as `dls.outputs`, `dls.logs`, `dls.cancel` and the download of a `dls.Source`: write
     `await asyncio.to_thread(…)`.
   - The second argument of `upload` and `download` is the new name. With a `/` at its end, it is
     the folder to copy into.
   - Read which files `upload` left out: those that look like credentials stay behind, and stderr
     names them.
   - `sb.download("project/out", dls.Output("NAMESPACE/SOURCE/FOLDER"))` saves in DreamLake, in a
     folder of this sandbox. Take the place from the message.
3. If each step is a program of its own, create the sandbox without `with` and note `sb.id`. The
   next program finds it with `dls.Sandbox.get("SANDBOX_ID")`. Between the programs it ends after
   10 minutes without use: set `idle_timeout_s` in `create` if a step may come later. `timeout_s`
   covers all steps together and is 10 minutes unless you set it. The sandbox holds its GPU until
   it ends, so call `sb.terminate()` in the last step, also when a step fails.
4. Report the sandbox ID, the exit status, the result and where the files are.
   `dls.outputs("SANDBOX_ID")` returns the files that commands changed in `/workspace`, and
   `dls.logs("SANDBOX_ID")` the log. Call `dls.outputs` only after the `with` block or
   `sb.terminate()`: while the program has the sandbox open, it is an error. Before the end, use
   `sb.download`.

## Several containers for one task

Use `dls.SandboxGroup` when the containers must reach each other over the network, such as a server
and the program that tests it. If they do not talk to each other, open single sandboxes: a group
needs one machine with room for all of them.

```python
members = {
    "server": {"resources": {"cpu": 1, "disk": "5GiB"}},
    "client": {"resources": {"cpu": 1, "disk": "5GiB"}, "env": {"SERVER": "http://server:8000"}},
}
with dls.SandboxGroup.create(members, config={"timeout_s": 3600}) as g:
    print("group", g.id)
    g["server"].start("python -m http.server 8000 --bind 0.0.0.0 --protocol HTTP/1.1")
    g["client"].upload("client.py", "client.py")
    r = g["client"].exec("python client.py", timeout_s=600)
    print(r.returncode, r.stdout, r.stderr)
```

Run commands and copy files in `g["server"]` as in step 2. The page has a complete example under
"Groups". Mind these:

- **The server listens on `0.0.0.0`**, or the others cannot reach it. `create` and `start` do not
  wait for it: let the client try again until it answers. The platform's image has
  no `curl`; use Python.
- **Name every sandbox in `create`.** None can be added or started again later.
- **Set `disk` for each.** The default is 50 GiB for each, and one machine must have it for all.
- **Keep connections open**, with one `requests.Session` or `httpx.Client`, and a server that keeps
  them open too. With a new connection for each request, a busy client gets "Network is
  unreachable".
- **End a sandbox before you fetch what it could still change:** `g["client"].terminate()`, then
  `g["server"].download(…)`. The others go on. If the server may still be working on a request,
  wait for that too. If `terminate()` raises, call it again first.
- **The group has one ID.** `dls.outputs(g.id)` has a folder for each name, and
  `dls.SandboxGroup.get("GROUP_ID")` finds the group from another program.
- For `asyncio`, use `dls.AsyncSandboxGroup`.

## When it fails

- `RunTimeout`: the sandbox was open for `timeout_s`, or nobody used it for `idle_timeout_s`. It
  cannot be opened again. Get the files with `dls.outputs`, then create a new one.
- `returncode` 137: usually too little `memory`. The sandbox is usually still open, but its
  resources cannot change. Create a new one with more.
- `NO_STORAGE`: the file is too large to upload from here. Put it in a Source and upload that.
  For a download, use a `dls.Output`.
- `NOT_SUPPORTED`, or `Unsatisfiable` with `no machine here can run … yet`: tell the user
  who has to act. The message says it. Do not run the commands on a host instead.
- Other errors are [those of a function run](function-runs.md#when-it-fails).

## Stop and ask

The [rules for function runs](function-runs.md#stop-and-ask) hold here too. Never put a secret
into a command, `env` or a file. In an organization every member can read the start of each
command and its output: tell the user before you work with confidential data.

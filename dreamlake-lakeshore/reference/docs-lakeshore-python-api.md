<!-- generated from https://docs.dreamlake.ai/lakeshore/python-api.md at 0.1.467 bf912a57c; do not edit -->

# Python API

  The names you use most in `dreamlake.lakeshore`, with their parameters and defaults. The
  guides explain them with examples.

```bash
pip install -U dreamlake-lakeshore
```

```python
import dreamlake.lakeshore as dls
```

This page describes version 0.13.0. In your editor or in Python, `help(dls.result)` shows the full text.

## Define and call a function

`@dls.udf(queue=None, transport="auto", config=None)` turns a function into one that Lakeshore can run. It
works without parentheses too. `config` is a `RunConfig` or a dictionary with the same fields.

| Call | What it does |
| --- | --- |
| `f.local(*args)` | Runs it here and returns the value. |
| `f.remote(*args)` | Submits it, waits and returns the value. |
| `f.submit(*args)` | Submits it and returns the run ID, a string. |
| `f.map(*iterables, kwargs=None, order_outputs=True, return_exceptions=False)` | One run for each input. See [Many inputs](docs-lakeshore-function-runs.md#many-inputs). |

`remote` and `submit` accept `_config={…}` to change the settings for one call, and `_key="…"` for
[one run for each key](docs-lakeshore-function-runs.md#one-run-for-each-key).

## RunConfig

`dls.RunConfig(…)`. All fields are optional. See
[Say what the function needs](docs-lakeshore-function-runs.md#say-what-the-function-needs).

| Field | Default | Meaning |
| --- | --- | --- |
| `resources` | `{}` | `cpu`, `memory`, `disk` and `gpu` |
| `timeout_s` | `600` | Seconds the function may run |
| `env` | `{}` | Environment variables. Not for secrets. |
| `secrets` | `{}` | Environment variables from your Vault, `{"NAME": "path"}`. See [Secrets](docs-lakeshore-secrets.md). |
| `run_setup` | `[]` | Shell commands that run before the function |
| `image` | `None` | A container image, such as `"python:3.12-slim"`, instead of the platform’s. See [Own images](docs-lakeshore-own-images.md). |
| `image_secret` | `None` | The entry of your Vault with the login for a private `image`, `"my-team/ghcr"`. See [Use a private image](docs-lakeshore-own-images.md#use-a-private-image). |
| `root` | `False` | Root in the container, for `apt-get install`. See [Root and system packages](docs-lakeshore-root.md). |
| `priority` | `0` | A higher number goes first |
| `compute` | `None` | `"<namespace>/<connection>"`, if not the one you chose with `dl` |
| `keep_files` | `True` | Save the files that the function writes |

## Work with a run

These need only the run ID and work from any program. If the run went to a connection that is not
the chosen one, add `compute="<namespace>/<connection>"`.

| Function | What it does |
| --- | --- |
| `dls.result(run_id, timeout=None)` | Waits for the value. Raises the error of a failed run. |
| `dls.logs(run_id, follow=False, stages=True)` | The log. `stages=False` leaves only what the function printed. |
| `dls.outputs(run_id, timeout_s=None)` | Waits until the files are saved and returns them. |
| `dls.find_run(key, queue="default")` | The ID of the run that was submitted with `_key=key`, or `None`. |
| `dls.cancel(run_id)` | Stops a waiting or running function. `False` if it had already ended. |

`TimeoutError` means that you stopped waiting; the run goes on. A run that reached its own limit raises
`dls.RunTimeout`. All errors of a run are a `dls.RemoteError`:
[the list](docs-lakeshore-function-runs.md#when-something-goes-wrong).

## Data

| Name | What it is |
| --- | --- |
| `dls.Source("team/name")` | A DreamLake Source. `source / "folder/file"` and `source.glob("*.npy")` are inputs for a function. See [Pass data](docs-lakeshore-function-runs.md#pass-data). |
| `dls.Output("team/name/folder")` | Where a function saves its files. See [Files that a function writes](docs-lakeshore-function-runs.md#files-that-a-function-writes). |
| `dls.scope(sub)`, `dls.run` | The working folder in a function. See [Scopes](https://docs.dreamlake.ai/lakeshore/patterns#scopes-and-key-based-returns). |

## Sandboxes

`dls.Sandbox`, `dls.AsyncSandbox`, `dls.SandboxGroup` and `dls.AsyncSandboxGroup` are in
[Sandboxes](docs-lakeshore-sandboxes.md).

## Local queue and worker

These are for the [local queue](https://docs.dreamlake.ai/lakeshore/quickstart). On a service, compute nodes take the runs.

| Name | What it does |
| --- | --- |
| `dls.Dispatch(path=":memory:")` | A queue service in this process, or in an SQLite file |
| `dls.SyncQueue(name, dispatch=None)` | One queue |
| `dls.Queue(name, dispatch=None)` | The same with `await`, for `asyncio` |
| `dls.run_worker(q, once=False, retries=1, stop=None)` | Runs the functions of a queue. Returns how many jobs it ran. |

A `SyncQueue` has these methods:

| Method | What it does |
| --- | --- |
| `submit(payload, key=None, priority=0.0)` | Adds a job and returns its ID. The same `key` returns the first ID again. |
| `result(id, timeout=30.0)` | Waits for the result |
| `call(payload, timeout=30.0)` | `submit` and `result` in one step |
| `claim()` | Takes one job, or returns `None`. A job has `id`, `payload`, `attempt` and `queue`. |
| `ack(job, result=None)`, `nack(job, error=…, retry=True)` | Says how the job ended |
| `working()` | `with q.working() as job:` claims and ends a job |
| `post(id, value, final=False)`, `stream(id, since=-1)` | Send and read values while the job runs |
| `cancel(id)`, `count(state="queued")` | Cancel a waiting job, count jobs |

See [Task queue](https://docs.dreamlake.ai/lakeshore/queues/task-queue) for examples.

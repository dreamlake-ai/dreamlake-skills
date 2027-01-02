<!-- generated from https://cli.dreamlake.ai/snapshot-launch.md at 0.229.0 ca54989a; do not edit -->

# Code snapshots

`dl snapshot` archives the code of this repository, uploads it and registers it with the
**Lakeshore control plane**. It prints the id of the snapshot.

```bash file="terminal"
dl snapshot
```

> **Warning:** The service refuses `dl launch` with `HOST_EXECUTION_REMOVED`, with `--server` and with
> `--mount`. To run Python on a remote machine, use a
> [function run](https://docs.dreamlake.ai/lakeshore/function-runs). It sends your code by
> itself, so you do not need a snapshot for it.

## Inspect and run a UDF

First [inspect providers, queues and free capacity](https://cli.dreamlake.ai/queues#inspect-capacity-before-a-function-run).
The first tab is read-only. Save the Python tab as `submit.py`. Use the
final tab only when the target and permissions are correct. The connection
is scoped to one process. The UDF takes a bare queue name.

```bash
# inspect_and_run_a_udf.sh
dl lakeshore list --namespace my-team
dl provider list --namespace my-team
dl queues list lab --namespace my-team
dl queues workers lab --namespace my-team
```

```python
# inspect_and_run_a_udf.py
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(resources={"cpu": 4, "memory": "8GiB"}, timeout_s=120)

@dls.udf(queue="default", config=cfg)
def add(a: int, b: int) -> int:
    return a + b

if __name__ == "__main__":
    run_id = add.submit(2, 3)
    print(run_id, flush=True)
    print(dls.result(run_id))
```

```bash
# inspect_and_run_a_udf.sh
DREAMLAKE_LAKESHORE=my-team/lab python submit.py
dl queues jobs lab --namespace my-team --limit 10
```

The submitter prints the run ID, then waits for the result `5`. Reconnect with
`dls.result(run_id)` on the same connection. To exercise only the Python
body, call `add.local(2, 3)` instead of submitting.

## Change from `dl launch`

Before:

```bash file="terminal"
dl launch train.py --queue default --arg --epochs --arg 3
```

Now add a second file to the same project. `train.py` needs no change:

```python file="submit.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(resources={"cpu": 4, "memory": "16GiB"}, timeout_s=3600)


@dls.udf(config=cfg)
def script(*args: str) -> None:
    import subprocess, sys
    subprocess.run([sys.executable, "train.py", *args], check=True)


if __name__ == "__main__":
    script.remote("--epochs", "3")
```

```bash file="terminal"
pip install -U dreamlake-lakeshore    # 0.6.1 or later
dl login
python submit.py
```

What the script prints appears in your terminal, and the files that it writes are kept in
DreamLake, but not those in `/tmp`. See
[which files are kept](https://docs.dreamlake.ai/lakeshore/function-runs#files-that-a-function-writes).

| `dl launch` | Function run |
| --- | --- |
| `--queue` | `@dls.udf(queue="…")`, or nothing for the queue `default`. A run on a queue that no worker serves waits, and after 5 seconds a line says so. |
| `--arg` | Arguments of the function. |
| `--snapshot` | Not needed. The files are sent as they are on disk. |
| `--no-wait` | `run_id = script.submit("--epochs", "3")`. `dls.result(run_id)` waits for the value, also in another program. |
| `--mount` | Not needed. The run uses your `dl login`. With several connections, [choose one](https://cli.dreamlake.ai/lakeshore-connections#choose-the-cluster-for-your-python-functions). |
| `--timeout-seconds` | `timeout_s` in `RunConfig`. It stops the run. |
| Exit code of the script | With `check=True` a script that fails raises an error in your program. |

The worker does not need your script's packages any more: the run has PyTorch, NumPy and
others, and `run_setup=["pip install -r requirements.txt"]` adds more. Never put a token
into `run_setup` or `env`: there is no way for secrets yet, and
[other members of your organization can read them](https://docs.dreamlake.ai/lakeshore/function-runs#who-can-see-your-runs).
See [Function runs](https://docs.dreamlake.ai/lakeshore/function-runs) for data, logs,
errors and limits.

To run a command on a machine that you own, use [`dl run --target`](https://cli.dreamlake.ai/runs).

Results of earlier launches stay readable. A service that has not been updated yet may
still accept `dl launch`.

## `snapshot`

The command needs the control plane's URL in `--server` (or `$LAKESHORE_URL`) and its token
in `$LAKESHORE_CLIENT_TOKEN`. It does not need `dl login`. It runs through the Python SDK,
so the Python on your PATH must have `dreamlake-lakeshore` 0.5.0 or later. The archive goes
to the namespace's `code-staging` storage.

With no `code:` block in `.dreamrc`, the repository you are standing in is
archived with `git archive HEAD`: **committed files only**. A dirty tree is
refused rather than shipped half-done. Commit first, or declare the code you
want shipped in a `code:` block (below).

```text file="output"
snapshot
  server:     http://localhost:8080
  namespace:  default
  remote:     git@github.com:you/proj.git
  commit:     a1b2c3d
✓ registered 665f0a1b2c3d4e5f60718293  (4.1 MB, kit-local)
```

The server and namespace are printed **before** the write, never after. If you
are about to hit the wrong control plane, the line that tells you has to come
first.

Snapshots **dedupe on `(remote, commit)`**. Re-running on an unchanged tree
uploads nothing and gives you back the same id — and says so, because an
operator who just edited a file and expected an upload needs to know the tree
was clean:

```text file="output"
⚠ snapshot already registered — unchanged  (4.1 MB, kit-local)
  id:         665f0a1b2c3d4e5f60718293
```

| Flag | Meaning |
| --- | --- |
| `--server <url>` | control plane base URL (default `$LAKESHORE_URL`) |
| `--namespace <slug>` | control-plane namespace (default `$LAKESHORE_NAMESPACE`, else `default`) |
| `--json` | one `{ status, id, remote, commit, sizeBytes, … }` object instead of prose |

## Choosing the code: `.dreamrc` `code:`

A `code:` block decides what ships: one or more directories or files, from
inside or outside the repository, each placed at a chosen path. Relative
paths resolve from the `.dreamrc` file, so the result does not depend on the
directory you start from. Files are taken as they are on disk, with VCS
directories and your excludes removed.

```yaml file=".dreamrc"
code:
  mounts:
    - local_path: hello
      target: hello
      pypath: true
      exclude: ["*.pkl", "results/"]
    - local_path: ../shared-lib
      target: libs/shared
      pypath: true
```

[Function runs](https://docs.dreamlake.ai/lakeshore/function-runs) use the same block:
with it, they send these folders instead of the whole project. Every folder keeps its
original path there, so `target` has no meaning for them.

Every `local_path` is a path on **this** machine, the one the terminal is open on, resolved
from the directory that contains `.dreamrc`. The full key table and the bounds are in the
SDK's [code mounts reference](https://github.com/dreamlake-ai/dreamlake-lakeshore/blob/main/docs/code-mounts.md).

## Related

- [Function runs](https://docs.dreamlake.ai/lakeshore/function-runs)
- [Provider lifecycle](cli-provider-lifecycle.md): which provider started the workers of a queue

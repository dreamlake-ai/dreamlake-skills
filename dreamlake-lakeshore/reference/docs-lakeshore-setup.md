<!-- generated from https://docs.dreamlake.ai/lakeshore/setup.md at 0.1.467 bf912a57c; do not edit -->

# Set up Lakeshore

  Connect one Linux machine to DreamLake and run a Python function on it from your
  laptop. You do steps 1 to 4 once. After that, everyone on the team needs only
  steps 5 and 6.

If your team already has a compute connection with a compute node, go to
[step 5](#5-run-a-function). To try a queue without any server, use the
[Quick start](https://docs.dreamlake.ai/lakeshore/quickstart).

You need:

- an **owner** of the DreamLake namespace, here `my-team`. In your personal namespace, that is you.
- a **Lakeshore service**: its HTTPS address, a namespace on it and an access token. Ask the people who run
  it, or [host your own](https://docs.dreamlake.ai/lakeshore/setting-up-lakeshore-service).
- a **Linux machine** with Docker and more than 100 GB of free disk space. A GPU is optional.
- **Python 3.11 through 3.14** on your laptop.

## 1. Install the CLI and log in

Do this on your laptop and on the machine:

```bash file="terminal"
curl -fsSL https://dl.dreamlake.ai/install.sh | bash
dl login
```

Login authenticates your user. Register the worker separately in step 3.

## 2. Connect the service

Look whether your namespace has a connection:

```bash file="terminal"
dl lakeshore list --namespace my-team
```

You need one with the access mode `management`. If there is none, add it. The command asks for
the access token:

```bash file="terminal"
dl lakeshore connect --name lab --server https://lakeshore.example.com \
  --namespace my-team --lakeshore-namespace lab --access management
```

The token must be allowed to enroll machines. For this and for the rights of team members, see
[Connect Lakeshore to DreamLake](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake).

## 3. Enroll the machine

On the machine, as the user that will run the worker:

```bash file="terminal"
dl install --plugin nymph
dl nymph setup --name my-team/lab/gpu-node-01 --allow upload
dl hosts status my-team/lab/gpu-node-01
```

The first command installs [Nymph](https://cli.dreamlake.ai/nymph).
Function runs need version 0.1.89 or newer. For an existing worker check
`dl plugin info nymph` and its service definition before changing anything.
An externally managed worker keeps its own installer. A new enrollment
leaves coding history collection off. To save local conversations separately
see [Session Sync](https://docs.dreamlake.ai/session-sync).

The name is `<namespace>/<group>/<host>`; choose the last two parts yourself. Function runs need
`--allow upload`. `dl nymph setup` starts the worker as a background service. `dl hosts status`
should say `Connection: online`. If setup says that user lingering is off, add `--enable-linger`: then the
worker runs while you are logged out. Add `--dry-run` to the setup command to see the plan and change nothing.

If you prefer to do this from your laptop over SSH, see [Enroll a host](docs-lakeshore-hosts-enroll.md).

## 4. Make it a compute node

A new machine takes no function runs until two things are on:

1. **In the worker, on the machine:** follow
   [Turn on function runs in the worker](docs-lakeshore-hosts-enroll.md#turn-on-function-runs-in-the-worker).
   It checks Docker, gets an image and adds three lines to the worker's configuration.
2. **In DreamLake, as an owner:** find the ID of the worker and switch it on.

```bash file="terminal"
dl queues workers lab --namespace my-team
dl queues worker-compute lab <worker-id> --enable --namespace my-team
dl queues worker-compute lab <worker-id> --namespace my-team
```

`lab` is the name of the connection. The last command shows the setting. If the machine gets no
runs yet, it says why.

## 5. Run a function

On your laptop, choose the connection and install the Python SDK:

```bash file="terminal"
dl lakeshore use --global my-team/lab
pip install -U dreamlake-lakeshore
```

`import dreamlake.lakeshore` comes from the package `dreamlake-lakeshore`. The package `dreamlake`
does not contain it. You can install both in one environment.

```python file="first_run.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(resources={"cpu": 1, "memory": "2GiB", "disk": "5GiB"}, timeout_s=60)

@dls.udf(config=cfg)
def add(a: int, b: int) -> int:
    print("hello from the worker")
    return a + b

if __name__ == "__main__":
    run_id = add.submit(2, 3)
    print("run:", run_id)
    print("result:", dls.result(run_id))
```

```bash file="terminal"
python first_run.py
```

The last line is `result: 5`. Your Python version needs an image on the machine: with Python 3.12, that is
the entry `"3.12"` from step 4.

Members of an organization can start runs after an owner
[lets them](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#let-members-start-function-runs).

## 6. Look at the run

```bash file="terminal"
python -m dreamlake.lakeshore.run_logs <run-id>    # what it printed and what the platform did
dl queues jobs lab --namespace my-team             # the runs on this connection
```

## If a run waits or is refused

`dls.result()` and `.remote()` say after some seconds what the run waits for.

| Message | What to do |
| --- | --- |
| `no compute node in this namespace yet` | Do the second part of [step 4](#4-make-it-a-compute-node). |
| `… would fit, but is not switched on as a compute node` | The same, for the machine that is named. |
| `no compute node in this namespace accepts this kind of function run yet` | Do the first part of [step 4](#4-make-it-a-compute-node), or upgrade the worker. |
| `no single node is large enough for …` | Ask for less, or for a Python version that the machine has an image for. The message lists what there is. |
| `waiting for a node to come online` | Check the machine with `dl hosts status`. |
| `… not taking new runs (switched off or draining)` | Somebody paused the worker. See `dl queues worker-claims --help`. |
| `no node that could take this run serves queue "…"` | Cancel the run with `dls.cancel(run_id)` and use the queue `default`. |
| `waiting for …`, a resource such as memory or GPUs | Other runs use it. Your run starts when there is room. |
| `next in line; a node with room will pick it up` | Nothing. It starts soon. |

If the worker offers nothing although its configuration is right, its log on the machine gives the reason,
for example an image that is missing:

```bash file="terminal"
journalctl --user -u 'dreamlake-host-*' -n 100
```

Errors before the run is submitted, and errors of your function, are in
[When something goes wrong](docs-lakeshore-function-runs.md#when-something-goes-wrong).

    GPUs, data from DreamLake, files and many inputs.

    A container that stays open for your commands.

    The functions and classes of the SDK in short.

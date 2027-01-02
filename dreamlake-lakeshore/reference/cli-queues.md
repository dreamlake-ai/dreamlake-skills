<!-- generated from https://cli.dreamlake.ai/queues.md at 0.229.0 ca54989a; do not edit -->

# Inspect queues, workers and jobs

Before you submit a function, check which connection has a worker that can run it.
Use your namespace in place of `my-team` and your connection name in place of `lab`.

```bash
# check_queue.sh
dl login
dl lakeshore list --namespace my-team
dl queues list lab --namespace my-team
dl queues workers lab --namespace my-team
```

Look for `default` in the queue list and an active compute worker that claims
jobs from it. If you have no connection, [connect a service](https://cli.dreamlake.ai/lakeshore-connections).
For a complete Python example, [run a function](https://cli.dreamlake.ai/snapshot-launch#inspect-and-run-a-udf).

## Compare queues across connections

Omit the connection to list each registered connection in the namespace under
its own heading. Include it to inspect one service. These reads leave the
selected Python compute target unchanged. Use `--plain` to print a table or
`--json` for scripts. In a terminal, type to filter, move with the arrow keys,
press Enter for a row or Ctrl-R to refresh. Escape closes the browser.

The grouped calls below require a CLI with an optional prefix in
`dl queues list --help` and SDKs with the corresponding discovery methods.
On older clients pass the connection explicitly. The TypeScript examples
take a token from the calling environment. Each **Agent tool** tab gives the
input to the read-only `lakeshore_list` MCP tool where available. Search on
jobs applies to the requested page. Run-only shares are listed separately
with `dl lakeshore list --shared`. They do not grant queue inspection.

```bash cli-help="queues list"
# compare_queues_across_connections.sh
dl queues list --namespace my-team
dl queues list lab --namespace my-team --plain
dl queues list --namespace my-team --json
```

```python
# list_queues.py
from dreamlake import DreamLakeClient

dl = DreamLakeClient()
for group in dl.queues.list("my-team"):
    if "error" in group:
        print(group["connection"], group["error"])
        continue
    for queue in group["queues"]:
        print(group["connection"], queue["name"], queue["kind"])
```

```ts
// list_queues.ts
import { createClient } from '@dreamlake/dreamlake-cli/api'

const dl = createClient({
  remote: 'https://api.dreamlake.ai',
  token: process.env.DREAMLAKE_API_KEY!,
})
for (const group of await dl.queues('my-team').list()) {
  if ('error' in group) console.warn(group.connection, group.error)
  else for (const q of group.queues) console.log(group.connection, q.name, q.kind)
}
```

```json
{
  "namespace": "my-team",
  "resource": "queues"
}
```

With no prefix the CLI returns a JSON array of groups. Each contains
`connection` plus `queues`, `workers`, `jobs` or `error`. An unavailable
connection leaves the other groups visible and sets a nonzero exit status.
A named CLI request keeps its original response shape. The SDKs return a
group array for either scope and raise on failure of a named connection.

## Find the default queue in each namespace

A DreamLake namespace owns connections. Each connection points at a namespace
on a Lakeshore server. For example, `research/lab/default` and
`robotics/training/default` are useful **display labels** for two routes.
The queue name passed to `@dls.udf(queue="default")` is just `default`.
Select the route separately, for example with
`dls.RunConfig(compute="research/lab")`.

Replace the example namespaces and connections with ones you can inspect.
Compare the returned queue IDs. Two connections pointing at the same server
and Lakeshore namespace can report the same queue ID. Count the shared
capacity once. Different display labels do not guarantee isolated scheduling.

```bash
# compare_defaults.sh
dl queues list lab --namespace research --json |
  jq '.[] | select(.name == "default") | {route:"research/lab/default", id, kind}'
dl queues list training --namespace robotics --json |
  jq '.[] | select(.name == "default") | {route:"robotics/training/default", id, kind}'
```

```python
# compare_defaults.py
from dreamlake import DreamLakeClient

dl = DreamLakeClient()
for ns, conn in [("research", "lab"), ("robotics", "training")]:
    for queue in dl.queues.list(ns, connection=conn)[0]["queues"]:
        if queue["name"] == "default":
            print(f"{ns}/{conn}/default", queue["id"], queue["kind"])
```

```ts
// compare_defaults.ts
import { createClient } from '@dreamlake/dreamlake-cli/api'

const dl = createClient({
  remote: 'https://api.dreamlake.ai',
  token: process.env.DREAMLAKE_API_KEY!,
})
for (const [ns, conn] of [['research', 'lab'], ['robotics', 'training']]) {
  const [group] = await dl.queues(ns).list(conn)
  if ('error' in group) throw new Error(group.error)
  for (const q of group.queues) {
    if (q.name === 'default') console.log(ns + '/' + conn + '/default', q.id, q.kind)
  }
}
```

```json
{
  "namespace": "research",
  "resource": "queues",
  "connection": "lab",
  "search": "default"
}
```

For the agent comparison, repeat the call with `namespace` set to
`robotics` and `connection` to `training`. Match the exact name `default`
in each result. The [jobs view](#follow-jobs) shows your own submissions by
default even when the queue is shared. Use `--team` to inspect accessible team jobs.

## Inspect capacity before a function run

The provider list shows DreamLake registrations. A live queue’s `providerRef`
refers to a provider on the Lakeshore server. Ask the operator to confirm
which machines serve the queue before relying on a name match.
`memberCount` includes registrations that cannot claim a function run.
Check active compute workers, their claim settings and the free resources
reported for your queue. The examples read capacity without starting a job.

```bash cli-help="queues workers"
# inspect_capacity_before_a_function_run.sh
dl provider list --namespace my-team
dl queues workers --namespace my-team
dl queues workers lab --namespace my-team --json |
  jq '.[] | select(.state == "active" and .claimJobs and .compute_node
                  and .sandbox.queue == "default") |
      {hostname,lastSeenAt,free:.sandbox.free,gpu:.sandbox.gpu_type}'
```

```python
# inspect_capacity.py
from dreamlake import DreamLakeClient

dl = DreamLakeClient()
ns, conn = "my-team", "lab"
for p in dl.providers.list(ns)["providers"]:
    print(p["name"], p["kind"])
for q in dl.queues.list(ns, conn)[0]["queues"]:
    print(q["name"], q["kind"], q.get("providerRef"))
for w in dl.queues.workers(ns, conn)[0]["workers"]:
    capacity = w.get("sandbox") or {}
    if (w["state"] == "active" and w.get("compute_node")
            and w.get("claimJobs") and capacity.get("queue") == "default"):
        print(w["hostname"], capacity["free"])
```

```ts
// inspect_capacity.ts
import { createClient } from '@dreamlake/dreamlake-cli/api'

const dl = createClient({
  remote: 'https://api.dreamlake.ai',
  token: process.env.DREAMLAKE_API_KEY!,
})
const providers = await dl.providers('my-team').list()
for (const p of providers.providers) console.log(p.name, p.kind)
const queues = dl.queues('my-team')
for (const group of await queues.list('lab')) {
  if ('queues' in group) for (const q of group.queues) console.log(q.name, q.kind, q.providerRef)
}
for (const group of await queues.workers('lab')) {
  if ('workers' in group) for (const w of group.workers) {
    const capacity = w.sandbox as {queue: string, free: unknown} | undefined
    if (w.state === 'active' && w.compute_node && w.claimJobs && capacity?.queue === 'default')
      console.log(w.hostname, capacity.free)
  }
}
```

```json
{
  "namespace": "my-team",
  "resource": "workers",
  "connection": "lab",
  "limit": 25
}
```

For a function requesting 4 CPUs and 8 GiB, a worker with 28,000 free
CPU millicores and 81,920 MiB free RAM fits at most seven such runs.
Also check free disk, Python compatibility and any GPU requirement. The
report is a snapshot. A worker with a single free GPU fits at most one
whole-GPU run. See the [UDF example](https://cli.dreamlake.ai/snapshot-launch#inspect-and-run-a-udf).

## Follow jobs

The jobs view starts with **My jobs**. The server identifies your submissions
before pagination. Press **Ctrl-T** in the jobs browser to switch between My jobs
and Team jobs, or pass `--team` for a single command. The switch is temporary.
Team jobs includes only work visible through your authorized connection.
A change of view never changes submission routing or permissions.

When an older server omits the personal scope marker, the client reports an
error and hides the rows. Use a compatible server for personal results. Request
the team view only when you want that broader listing. The same choice is
available as `scope="team"` in Python and `scope: "team"` in TypeScript and MCP.

Limits and offsets apply per connection. Compare submission and claim
timestamps for queue delay. Use the job's `runConfig.sandbox` for the
requested resources. Only print the fields needed for inspection.

```bash cli-help="queues jobs"
# follow_jobs.sh
dl queues jobs --namespace my-team --limit 10
dl queues jobs lab --namespace my-team --team --plain
dl queues jobs lab --namespace my-team --limit 10 --json |
  jq '.invocations[] | {id,state,queueName,resources:.runConfig.sandbox}'
```

```python
# list_jobs.py
from dreamlake import DreamLakeClient

dl = DreamLakeClient()
for group in dl.queues.jobs("my-team", limit=10):
    if "error" in group:
        print(group["connection"], group["error"])
        continue
    jobs = group["jobs"]
    for row in jobs if isinstance(jobs, list) else jobs["invocations"]:
        print(group["connection"], row["id"], row["state"])
```

```ts
// list_jobs.ts
import { createClient } from '@dreamlake/dreamlake-cli/api'

const dl = createClient({
  remote: 'https://api.dreamlake.ai',
  token: process.env.DREAMLAKE_API_KEY!,
})
for (const group of await dl.queues('my-team').jobs(undefined, {limit: 10})) {
  if ('error' in group) console.warn(group.connection, group.error)
  else for (const job of Array.isArray(group.jobs) ? group.jobs : group.jobs.invocations)
    console.log(group.connection, job.id, job.state)
}
```

```json
{
  "namespace": "my-team",
  "resource": "jobs",
  "scope": "mine",
  "connection": "lab",
  "limit": 10
}
```

## Host, worker and queue access are separate layers

**Fabric — Add Host** establishes machine identity, connectivity and management,
including SSH, browser terminals and remote commands. Go directly to
[host enrollment](cli-host-enrollment.md#fabric-add-host). It requires an authorized
execution connection in the host's DreamLake owner namespace, with no queue
creation or queue mount prerequisite.

**Runtime — worker process** associates a process with a selected queue and
consumes jobs. Configure the worker and queue association using the deployed
Lakeshore tooling, start consumption, then verify a small submitted job completes.
See the [Lakeshore documentation](https://docs.dreamlake.ai/lakeshore/) for your
deployment's worker and submission API/SDK. Host enrollment does not perform
these Runtime steps.

**Queue mount — client access configuration** lets a client access queue
collections. The commands below do not register a Host, register or start a
worker, or submit a job. Reuse an existing authorized connection, or create a
personal queue mount when that inspection registration is needed.

These are not disjoint machine categories. The same Host can support general
development and also run one or more queue-consuming worker processes. A queue
mount's inability to Add Host does not mean Add Host is globally unavailable.
Function runs go only to machines that an owner has made
[compute nodes](#choose-which-machines-run-functions).

## Configure optional queue inspection access

The queue commands are present in CLI 0.81.0. Availability also depends on the
DreamLake server. Check `dl --version` and `dl queues --help`;
a successful listing does not establish enrollment or job execution capability.

1. **Check your DreamLake login.** These commands use the same environment and
   account as your other DreamLake commands. The first version supports personal
   DreamLake namespaces.

   ```bash
   dl auth env list
   dl profile
   ```

2. **Mount your Lakeshore server.** Use its HTTPS URL and choose a short prefix.
   The command prints the selected DreamLake server and namespace, then asks for
   the namespace on Lakeshore and an access token in a hidden prompt.

   ```bash
   dl queues mount --uri "$LAKESHORE_URL" --prefix lab
   ```

   Paste a **Lakeshore access token**, created by your Lakeshore administrator.
   The server admin token is for creating access tokens; do not paste it here.
   DreamLake verifies the access token and stores it in your DreamLake Vault.
   The CLI does not read an admin token or reuse a saved Lakeshore CLI login.

   Your DreamLake namespace and Lakeshore namespace are separate. For example,
   `--namespace bob --lakeshore-namespace default` stores the mount in
   DreamLake's `bob` and accesses Lakeshore's `default`. Neither is inferred
   from the other.

3. **Look inside the server.** `lab` identifies your mount. Queue names appear as
   `lab/training`, for example; the prefix does not rename the remote queue.

   ```bash
   dl queues inspect lab
   dl queues list lab
   dl queues jobs lab
   dl queues workers lab
   ```

`inspect` performs a live connection check. The other commands read current
collections through DreamLake; the Lakeshore access token stays on the
DreamLake server. DreamLake controls who can use the mount, while the
Lakeshore token determines what that server permits. A prefix is a name, not
an authorization boundary.

For scripts, provide both namespaces explicitly and read a token from stdin:

```bash
cat /path/to/lakeshore-access-token | dl queues mount \
  --uri "$LAKESHORE_URL" --prefix lab \
  --namespace bob --lakeshore-namespace default --token-stdin --json
```

The file must contain an **access token**, not the server admin token.

To list registrations, replace an expired or revoked access token, or remove a
mount:

```bash
dl queues mounts
dl queues token lab
dl queues unmount lab
```

`token` prompts for a replacement token; it also accepts `--token-stdin`.
`unmount` removes the DreamLake registration. It leaves the server running,
retains its Vault entry, and does not revoke the remote token. Replacing a token
also retains the old Vault entry. Revoke unused tokens on Lakeshore separately.

All commands support `--namespace <DreamLake namespace>` and `--json`.
`mounts` supports `--page` and `--page-size`; `jobs` supports `--limit` and
`--offset`.

Mounting a server does not submit jobs or change worker assignments. To run a Python function on a
connected server, see [Function runs](https://docs.dreamlake.ai/lakeshore/function-runs).

## Ownership, execution, and namespace names

A connection has several independent identifiers:

| Identifier | Meaning |
| --- | --- |
| DreamLake namespace | Account or organization that owns the registration |
| Connection name/prefix | Label for that registration; changing it does not rename remote resources |
| Lakeshore URL | Control plane deployment |
| Lakeshore namespace | Server-side scope selected by the access token |
| DreamLake project | Separate project authorization; not inferred from the prefix or remote namespace |

Vault-backed `queues mount` currently accepts only the signed-in user's personal
DreamLake namespace. On the production API checked on 2026-10-18, an org mount
was rejected with HTTP 400. An org Vault existing does not establish support for
org queue mounts. Do not silently create personal copies when the user requests
one org-owned connection, or pass an admin credential as its access token.

The Lakeshores page has a separate connection-registration flow used for
execution connections. Every member can register one under the org through that
flow.
This uses the connection credential store, not the personal queue-mount Vault
adapter. Registering it does not grant every member execution or host enrollment
rights. Verify the returned permissions and each intended operation separately.

An execution connection and matching owner namespace are necessary but not
sufficient. Its credential must explicitly authorize minting host-enrollment
grants on the deployed control plane. A normal namespace access token, an
`authMode: token` response, or a `legacy` connection label does not prove this
authority. Verify the deployed enrollment API and its credential capabilities
before claiming readiness; local source containing a scoped capability does not
prove that production supports it. Do not distribute the global admin token to
users as a workaround. If enrollment fails at grant minting, retain the existing
host identity and request ID, diagnose the authorization failure, and use the
supported retry flow after it is resolved. Do not rename or recreate the host
to bypass it.

A queue mount provides collection inspection. It is not an execution connection:
`hosts enroll --lakeshore-id` rejects a queue mount with
`queue_mount_execution_unsupported`. Obtain an explicitly authorized execution
connection before enrollment; a successful queue probe does not prove SSH,
worker enrollment, or workload readiness.

The execution connection's **DreamLake owner namespace must match the host name's
namespace**. For example, an execution connection owned by `acme` can be selected
for `acme/workstations/alice-mac`, subject to enrollment permissions. It cannot be
selected for `alice/workstations/alice-mac`: that host requires an execution
connection owned by `alice`. The enrollment lookup filters by owner namespace
before matching `--lakeshore-id`, so a cross-namespace ID can return
`lakeshore_not_found` even when the user can view that shared connection. A shared
Lakeshore URL, remote namespace, or token does not remove this ownership boundary.
Do not change the host's intended owner just to bypass it. See
[host enrollment](cli-host-enrollment.md).

Before changing a remote namespace name, inspect the deployed API and record its
immutable ID. Renaming a DreamLake connection label does not change that name.
Only use a supported in-place rename that preserves the ID, resources and token
bindings; verify both the new name and compatibility for active clients.
Do not delete/recreate a namespace to simulate rename. A local implementation or
merged commit is not proof the deployed API supports the operation. If the API
rejects the name field, leave the running namespace intact and report the release
dependency. Keep connection setup pending until the intended name is verified.

When a setup attempt fails ambiguously, list connections before retrying and
retain the original credential receipt securely. Never mint another token just
to retry registration. Tokens created for abandoned attempts should be revoked
explicitly after checking that no connection uses them.

## Stop a worker from claiming jobs

Requires CLI 0.92.0 or later. On a Lakeshore control plane or DreamLake
deployment without the worker job-claim switch, the command reports that the
switch is unavailable, and nothing changes.

A management-only host, such as a launch server, can stay reachable without
consuming any queue. Take the worker ID from `dl queues workers lab`:

```bash cli-help="queues worker-claims"
dl queues worker-claims lab WORKER_ID --namespace bob
dl queues worker-claims lab WORKER_ID --namespace bob --disable
dl queues worker-claims lab WORKER_ID --namespace bob --enable --json
```

Without a flag, the command shows the current value. `--disable` stops the
worker from claiming new queued jobs and tracked runs from every queue,
including `default`, its memberships and pool siblings. Heartbeat, control
commands, setup and remote exec keep working. The value is stored by the
control plane, so it survives daemon restarts and reconnects. Nymph needs no
configuration change. The command always reads the stored value back and prints
that, not the requested one.

Only future claims change. A job the worker already claimed keeps running; cancel
it separately if needed. A long poll already in progress stops claiming at its
next attempt. Changing the switch needs `lakeshore:use` on the mount.

## Choose which machines run functions

> Requires a Lakeshore control plane and a DreamLake server that know compute
> nodes. Otherwise the command says so, and nothing changes.

A machine is only a host until an owner makes it a compute node: a machine that
is meant to serve function runs. Take the worker ID from `dl queues workers lab`,
where the column `compute_node` shows which workers are compute nodes:

```bash cli-help="queues worker-compute"
dl queues worker-compute lab WORKER_ID --namespace bob
dl queues worker-compute lab WORKER_ID --namespace bob --enable
dl queues worker-compute lab WORKER_ID --namespace bob --disable --json
```

Without a flag, the command shows the current value. If the machine is a compute
node and gets no function runs now, it also says why, for example that the
machine is offline or that its worker offers no container resources. The switch
alone does not make a worker offer resources; that is part of the worker’s own
configuration.

The value survives restarts and updates of the worker. It is off again after an
owner removes the worker or revokes its keys, and for a new enrollment. After
`--disable`, runs that are already on the machine go on. Commands that somebody
starts on the machine by name work either way. Changing the switch needs
`lakeshore:use` on the mount, as for `worker-claims`.

## Pin a worker to dedicated queues

> Requires CLI 0.94.0 or later, and a Lakeshore control plane and DreamLake
> server with the worker queue pin. Otherwise the command reports that the control plane
> predates it, and nothing changes.

A pinned worker claims queued jobs **only** from its pinned queues. Its poll
queue (`default` for a Nymph without `DREAMLAKE_QUEUE`), its memberships and
pool siblings are ignored, and nothing is created automatically. Create the
queue first:

```bash cli-help="queues create"
dl queues create lab fixture --namespace bob
dl queues create lab sampler --kind boltzmann --temperature 0.5 --namespace bob
```

FIFO (default) and priority queues take the highest priority first, oldest first on ties. FILO reverses that tie break. Boltzmann samples eligible jobs with weight exp(priority / temperature). A smaller positive temperature favors higher priorities. The queue stays active with operator-managed capacity. Ordering requires a control plane that implements the selected policy.

```bash cli-help="queues worker-pin"
dl queues worker-pin lab WORKER_ID --namespace bob
dl queues worker-pin lab WORKER_ID --namespace bob --queue fixture --host bob/dev/worker
dl queues worker-pin lab WORKER_ID --namespace bob --clear --host bob/dev/worker --json
```

Without `--queue` or `--clear`, the command shows the stored pin. Changing it
needs `lakeshore:use` on the mount **and** ownership of the worker's host:
`--host` names that host, and it must be bound to `WORKER_ID` on this mount.
The control plane rejects `default`, wildcards, unknown queues and inactive
queues. While a pinned queue is archived or drained, the worker claims nothing;
it never falls back to another queue. The pin survives restarts and reconnects.
Tracked runs, heartbeat, control and exec are unaffected, and a disabled
`worker-claims` switch still stops all claims.

Pin a worker while its claims are disabled, read the pin back, then enable
claims. To undo, reverse the order: disable claims and confirm `claimJobs:
false` **before** clearing the pin or moving to a control plane without the pin.
Otherwise the worker would claim from its poll queue again.

## Queues that start their own workers (unreleased)

> **Not released.** These options and commands are off unless you set
> `DREAMLAKE_ELASTIC_QUEUES=1`. They also need a DreamLake server and a Lakeshore
> control plane that let a queue start workers in Kubernetes, with elasticity
> switched on there. Without that, the queue is saved and starts nothing.

Such a queue starts a worker in a Kubernetes cluster when a run waits, and stops
all its workers when none does. You need:

- the right to [launch machines](https://docs.dreamlake.ai/workspaces/access-rules)
  (`machines.launch`) in the organization. You need not be an owner, if an owner lets
  members start function runs on the connection.
- the name of a Kubernetes provider on the control plane. An owner adds it and can
  tell you its name; `dl provider list` shows other providers, those of DreamLake.

```bash
export DREAMLAKE_ELASTIC_QUEUES=1
dl queues create lab gpu --provider cluster --max-workers 4 \
  --cpus 4 --memory-mib 16384 --disk-mib 51200 --gpus 1 --python 3.12 --namespace acme
dl queues list lab --namespace acme
dl queues inspect lab gpu --namespace acme
dl queues pause lab gpu --namespace acme
dl queues resume lab gpu --namespace acme
```

`--max-workers` is the most that run at a time for this queue. The other sizes are
for each worker, and a run must fit into one. The control plane has its own upper limits.
`create` stops if the provider does not exist or is not a Kubernetes one. It needs a
connection with management access: one made with `dl queues mount` cannot read providers.
The list and
`inspect` show who created the queue and through which token, if the control plane records it.

`pause` stops the queue from starting workers. Runs that have begun go on, and
waiting runs wait until `resume`. With `--json` you get the queue as the control
plane stores it.

## Maintaining the setup guide

Correct discovered setup mistakes in this source guide and its task action,
then regenerate and check the DreamLake skill references. Keep account-specific
URLs, token values and operational receipts in the team's private Memo, not in
public skills. Update that Memo in place with its current revision, preserve
linked setup-example directives, and read back the saved content. Track source,
CLI release, docs publication, skill synchronization and live verification
separately; never convert an unverified step into a success claim.

## Read Slurm scheduler jobs

`queues slurm` requires CLI 0.57.0 or later and a DreamLake deployment with
the Slurm inventory API. Availability depends on both deployments. Existing
`queues jobs <prefix>` lists Lakeshore invocations; `jobs list` lists externally
reported tracking records. Use the Slurm commands below for scheduler jobs.

Discover configured clusters in your authorized DreamLake namespace:

```bash cli-help="queues slurm clusters"
dl queues slurm clusters --namespace bob
```

Pass an exact cluster ID from that listing:

```bash cli-help="queues slurm jobs"
dl queues slurm jobs CLUSTER_ID --namespace bob
dl queues slurm jobs CLUSTER_ID --namespace bob --details
dl queues slurm jobs CLUSTER_ID --namespace bob --json
```

The default table shows scheduler job ID, user, job name, partition and observed
state for every job in the authorized snapshot. No user filter is added. The
snapshot's scope, effective Unix user, workload visibility and completeness
remain visible; configured clusters and scheduler-visible jobs do not imply
access to every cluster or every user's jobs.

`--details` shows user ID, reason, account, QoS, priority, scheduler CPU and node
counts, memory per CPU and per node in MiB, requested/allocated/per-node TRES,
submission/start/end timestamps, time limit in minutes, queue IDs, verified
allocated node IDs, canonical job and attempt IDs, revision, array identifiers
and restart count. TRES strings retain the scheduler's resource and GPU labels;
the CLI does not infer a GPU total or convert per-unit memory into total memory.
Scheduler node counts are distinct from verified allocation mappings. Start and
end times can be forecasts; they do not prove execution started or finished.

Missing, unset or invalid fields display `Unknown`, including details absent on
older servers. `--json` preserves the entire server snapshot and all allowed
fields, including raw timestamps, freshness, cache provenance and errors.

Human output includes observation, last-success and read times. Reading does not
renew the observation. The server marks observations stale after 120 seconds or
on cache/refresh errors, and unavailable after 24 hours. Stale output remains
historical; it never establishes the current scheduler state. An unavailable or
incomplete workload returns a nonzero exit code and an unknown job count rather
than an empty list. These commands inspect inventory only; they do not submit,
cancel or modify scheduler jobs.

Starting with CLI 0.70.1, known inventory failures include a safe error code and recovery direction in
stderr. For `slurm_worker_identity_denied`, an administrator should compare the
configured worker binding, enrollment identity and heartbeat freshness. An online
host alone does not establish that the inventory reader accepts that identity.
HTTP 503 leaves scheduler state unknown; it does not establish an empty or failed
cluster. Arbitrary upstream error bodies and collector output are not printed.

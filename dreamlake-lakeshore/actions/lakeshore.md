# Connect Lakeshore and verify its scope

Read the `setup` action of `dreamlake-cli`, then identify the requested layer before giving commands.
A Host and a worker are not mutually exclusive machine types: the same Host can
support development, terminals and one or more queue-consuming worker processes.
[Function runs](function-runs.md) go only to
[compute nodes](#compute-nodes-machines-that-run-functions).

## Inspect queues and capacity before changing anything

1. Check `dl queues list --help`. If the prefix is optional and the user wants
   an overview, omit it. On older versions, enumerate `dl lakeshore list` and
   query each connection separately. Keep the namespace and connection with
   every result, including empty groups and any failures. Do not change the
   user's saved compute target to inspect another connection.
2. For a specific run, use the explicit connection and read the queue, worker
   and job views from the [queue guide](../reference/cli-queues.md). With MCP,
   use the read-only `lakeshore_list` if available. In automation pass explicit
   IDs and JSON output. Never feed an interactive picker from a script.
   For "my jobs", verify the server confirms personal scope. If it cannot,
   report that gap. Never infer ownership from hostnames or substitute a team
   listing. Use the [team view](../reference/cli-queues.md) only for an explicit
   team request and check installed help first.
3. Check worker freshness, compute eligibility and free CPU, RAM, disk and
   GPUs for that queue. Separate membership counts from runnable capacity.
   Give a timestamp and the requested job shape when estimating concurrency.
4. List provider declarations separately. Only associate a provider with a
   queue when the live settings or operator confirm it. A missing result or
   permission error is no reason to create, reassign or remove a worker.

## Fabric: Add Host for machine identity, connectivity and management

For Add Host, SSH, browser terminals or remote commands, follow
[host enrollment](hosts.md) and its [reference](../reference/cli-host-enrollment.md).
No queue creation, queue mount, or worker consumer is a prerequisite.
The current implementation requires an authorized execution connection owned by
the same DreamLake namespace as the host name prefix. An org connection owned by
`acme` does not enroll `alice/...` hosts; those need an `alice`-owned execution
connection. A cross-namespace ID can return `lakeshore_not_found` even when
visible. Preserve the intended host ownership; do not rename it to bypass this.

Never supply a queue-mount ID to `hosts enroll --lakeshore-id`: even an online
mount returns HTTP 409 `queue_mount_execution_unsupported`. This is a queue-mount
limitation, not evidence that Add Host is globally unavailable. Verify host
online, terminal/SSH and remote-command readiness separately; do not claim a
particular user's successful enrollment without live readback.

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


SSH, remote commands and Session terminals have a separate authorization check.
On control-plane versions supporting scoped SSH delegation, an administrator
must grant the execution connection's namespace token access to the exact enrolled
worker using `POST /v1/namespaces/:ns/workers/:workerId/ssh-grants` with
`{"token_id":"<connection-token-id>"}`. `canEnrollHosts` alone does not grant SSH.
The connection can then request a short-lived, identity-bound SSH delegation;
revoking its token or worker grant invalidates derived sessions. Do not share the
admin credential or grant unrelated workers as a workaround. Verify a real SSH
command after deployment; online status or a terminal target listing is insufficient.
A stale/offline daemon must reconnect before execution can be verified.

## Runtime: attach a worker process to a queue

Resolve the target queue, runtime and worker permissions. Inspect existing
workers before creating duplicates. Use the deployed Lakeshore worker tooling
to register/configure the daemon or worker process, associate it with the queue,
and start consumption. Check actual command help/API support instead of inventing
a `dl queues` registration or submission command. Host enrollment does
not perform these Runtime steps.

Verify worker association and readiness for the selected queue, run a small
[function](function-runs.md) on that queue, and inspect its result. For this, the
machine must be a [compute node](#compute-nodes-machines-that-run-functions).
Host online status and collection visibility alone do not prove worker readiness.

To dedicate a worker to one queue, create the queue, then
[pin the worker](../reference/cli-queues.md#pin-a-worker-to-dedicated-queues)
(CLI 0.94.0+) while its claims are disabled, read the pin back, and only then
enable claims. Undo in reverse: disable claims and confirm `claimJobs: false`
before clearing the pin. Changing a pin needs ownership of the worker's host.

## Compute nodes: machines that run functions

A connected Host gets no function runs until an owner switches it on as a compute node.
For every new machine this is off. A compute node also needs Docker, and a worker with
[function runs turned on](../reference/docs-lakeshore-hosts-enroll.md#turn-on-function-runs-in-the-worker)
in its configuration. All the steps for a new team, in order, are in
[Set up Lakeshore](../reference/docs-lakeshore-setup.md).

```bash
dl queues workers CONNECTION --namespace NAMESPACE
dl queues worker-compute CONNECTION WORKER_ID --namespace NAMESPACE
dl queues worker-compute CONNECTION WORKER_ID --enable --namespace NAMESPACE
```

The first command shows the worker IDs and the column `compute_node`. The second one shows
the setting and why a compute node gets no function runs now. Use `--enable` only if an
owner names this machine: other people's functions then run on it. After `--disable`, the
runs there go on and new ones need another compute node; if none is left, they are refused.
The website has the same switch on the worker's page at
`https://dreamlake.ai/NAMESPACE/topology`. If `dl` does not know the command, update it.

## Share a connection with another namespace

Everybody in the other namespace can then start function runs and open sandboxes on the user's
machines (CLI 0.211.0+). Do this only if the user is an owner and names both the connection
and the other namespace.

```bash
dl lakeshore share NAMESPACE/CONNECTION --with OTHER_NAMESPACE
dl lakeshore shares NAMESPACE/CONNECTION
dl lakeshore unshare NAMESPACE/CONNECTION --with OTHER_NAMESPACE
```

- Sharing is a decision of a person: the built-in agent cannot share or unshare, only list. It gives
  the owner the command to run.
- Without a terminal, `share` ends with an error and changes nothing. That is expected: the error
  says what a share means and whose namespace it is. Show the user that text. Add `--yes` only
  after the user agrees to it.
- `It is not known whether the change was made`: run `shares` before you try again.
- After `unshare`, runs that are already there go on. A program that is still running can cancel
  its own; otherwise an owner of the connection's namespace has to.
- The other side sees the connection with `dl lakeshore list --shared` and
  [chooses it](function-runs.md#choose-the-compute). It is never chosen by itself.

Who sees what, and which connections can be shared, is in
[Share a connection](https://docs.dreamlake.ai/lakeshore/connect-to-dreamlake#share-a-connection-with-another-namespace).
To let the members of the own organization start runs, see
[let members start runs](function-runs.md#let-members-start-runs).

## Queue mount: client access configuration

Use the [queue reference](../reference/cli-queues.md) to inspect resources. Reuse an
existing authorized connection. A personal Vault-backed `queues mount` is an
optional client registration for queue access; it registers neither a Host nor
a Runtime worker and does not submit jobs. Org queue mounts are currently
unsupported; an org Vault does not remove that restriction. Do not silently
create personal copies or escalate permissions when org ownership is requested.

When a personal mount is requested, supply explicit DreamLake owner and remote
Lakeshore namespaces and HTTPS origin, with a namespace access token through
hidden prompt or stdin. Never use the server admin token. Read back and run
`queues inspect`; report access, Host enrollment and Runtime execution separately.

## Shared connection maintenance

1. A connection label is not a remote namespace rename. Verify the deployed
   rename API and preserve the namespace ID, workloads and token bindings.
   Never delete/recreate to rename. Keep setup pending when the intended name
   is unavailable; do not treat local code as a completed production rename.
2. After an uncertain write, reread before retrying; reuse the existing access
   token receipt rather than minting duplicates. Do not echo credentials.

When improving onboarding documentation, fix the authoritative docs page first,
then this skill's action, and verify the installed copy. Keep private team configuration in its existing
revisioned Memo and preserve linked example directives. Record actual tested
versions, failures and remaining release dependencies. Source changes, publishing,
installed readback, connection readiness and execution readiness are distinct.

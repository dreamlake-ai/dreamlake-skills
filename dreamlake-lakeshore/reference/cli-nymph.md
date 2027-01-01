<!-- generated from https://cli.dreamlake.ai/nymph.md at 0.226.0 b15fc661; do not edit -->

# Nymph

Nymph connects a computer to Lakeshore and runs authorized work. New
enrollments start with Coding Agent history collection off. No local
conversation history, Session Sync installation or source grant is needed
to register a computer or run a job. Existing session collection settings
survive upgrades. See [migration](https://docs.dreamlake.ai/session-sync/migration)
before changing an older collector.

## Install and register

```bash file="terminal"
dl install --plugin nymph
dl login
dl nymph setup --name alice/computers/macbook --dry-run
dl nymph setup --name alice/computers/macbook --lakeshore-id CONNECTION_ID
```

Choose a name and connection you can manage. Without a name, setup uses
your personal namespace, `computers` and your hostname. Installation only
places the executable. Setup can offer to install it first. The separate
enrollment step creates a user service and a machine identity. Check the
[platforms](https://cli.dreamlake.ai/plugins) and [service requirements](cli-host-enrollment.md).
For an existing binary, verify `dl plugin info nymph` and `nymph --version`
before reusing it. Keep the original service, login and enrollment when
the node already works.

A new managed node has upload and command execution denied and web terminal
off. Grant only the access you intend. Review `--allow`, `--web-terminal`,
`--enable-linger`, `--migrate` and `--from-name` under
[managed setup](https://cli.dreamlake.ai/environments#optional-nymph-setup-after-login).
`dl nymph setup --migrate` converts an existing compute enrollment to a
managed local policy. For conversation collection use `dl ss migrate`.
Use [`dl hosts enroll`](cli-host-enrollment.md) for explicit target setup over
SSH, including existing remote installation options.

## Status and diagnostics

```bash cli-help="nymph status"
dl nymph
dl nymph list --json
dl nymph status --name alice/computers/macbook --json
dl nymph doctor
```

The default overview and `status` show the selected configuration, policy
and available runtime observations. `list` enumerates local records and
instances. `doctor` checks installation and configuration. A saved record
alone cannot prove that the runtime, gateway or job inventory is healthy.
Treat missing fields as unknown. With multiple nodes use the exact
`--name` on each command and compare the enrollment and machine IDs.

```bash cli-help="nymph logs"
dl nymph logs --tail 100
dl nymph logs --follow
```

Service logs show lifecycle events. On Nymph 0.1.108 the CLI reads the
user service manager's events. Keep logs private. Use `--tail` with a count
from 0 to 512 and stop following with Ctrl+C.

## Access and service lifecycle

```bash file="terminal"
dl nymph config
dl nymph config set --help
dl nymph access show
dl nymph access grant command-execution
dl nymph access revoke command-execution
```

Grant and revoke are separate decisions. Review the
[local access policy](https://cli.dreamlake.ai/environments#optional-nymph-setup-after-login)
and [compute permission boundaries](https://docs.dreamlake.ai/lakeshore/hosts/nymph-permissions).
After changing configuration or grants, apply them at the next safe restart.
Confirm the node is idle before stopping or restarting it.

```bash file="terminal"
dl nymph stop --name alice/computers/macbook
dl nymph start --name alice/computers/macbook
dl nymph restart --name alice/computers/macbook
dl nymph status --name alice/computers/macbook
```

## Jobs

```bash cli-help="nymph jobs"
dl nymph jobs list --json
dl nymph jobs show RUN_ID
dl nymph jobs logs RUN_ID --tail 50 --follow
```

With Nymph 0.1.108 these commands use the stored login for the node's
server and return authorized, tracked Run records matching the machine
and enrollment. Use the ID from the list. An empty recent list is
insufficient evidence that the entire machine is idle. Check the active
work in Lakeshore and the service manager too. Submit and manage cloud
work with `dl run` and `dl runs`.

## Unregister or uninstall

`dl nymph unregister --name NAMESPACE/GROUP/HOST` requests permanent
revocation of that enrollment and disables its local service. Check the
exact identity, stop active jobs and resolve dependent grants or legacy
collectors first. Approval is required. Only pass `--yes` after confirming
permanent revocation. Retained files and historical resources remain.
If remote revocation is pending, resolve the reported problem and repeat
for that exact enrollment.

Removing a managed executable with `dl plugin uninstall nymph` requires a
stopped node. It does not unregister the machine. Keep a working binary
for any service you plan to restart.

# Machine identities and provisioning

Use the installed CLI help and [service accounts reference](../reference/cli-service-accounts.md)
with the [providers reference](../reference/cli-providers.md). Authenticate and select
the intended environment using the `setup` action of `dreamlake-cli` before managing resources.
These APIs require a compatible server; an older CLI or server is not evidence
that a capability has shipped.

Before any workload or machine launch, verify the explicitly user-configured
launch server and its appropriate IAM role. Do not use or broaden control-plane
or service IAM, substitute ambient service credentials or an operator Vault IAM
user, or execute provider launches directly from the hosted backend. If the
server route is missing or unverified, stop new launch/provisioning actions and
report the gap. Preserve existing resources and unrelated service operation;
read-only inspection may continue. Current command/schema support and a direct
backend smoke do not prove this architecture is implemented. See the
[required launch boundary](../reference/cli-providers.md#required-launch-boundary).
A function run is an exception; its exact limits are in this skill's `SKILL.md`.

With CLI 0.71.0 and the matching backend, enroll the server, read the provider's
current revision, then use `providers launch-server` with its exact enrollment,
expected role ARN, region and stable request ID. Follow the
[binding procedure](../reference/cli-providers.md#bind-a-launch-server); registration
alone does not prove execution readiness. A pending or uncertain cloud write
must be inspected through its durable operation receipt before another action.

After preparing a launch server, stop it from claiming shared jobs (CLI 0.92.0):
run `dl queues worker-claims <prefix> <worker-id> --disable --json` and
confirm the output has `"claimJobs": false`. Then check that `dl queues
workers <prefix> --json` shows a fresh `lastSeenAt`, and that a harmless
management call such as `providers instances list <provider>` still succeeds.
For what the switch covers, see [stop a worker from claiming jobs](../reference/cli-queues.md#stop-a-worker-from-claiming-jobs).

For permission failures, use the [repair reference](../reference/cli-providers.md#fix-permission-limitations).
Record the actual role, denied action, region and request ID, then update the
dedicated role's Terraform policy with an identity authorized to administer it.
IAM policies can change after creation. Distinguish IAM from Kubernetes RBAC,
network access and explicit denies; never switch to service credentials.

A `dl providers` declaration never contains credentials. Providers of the separate
`lakeshore` client are different: each needs a complete login of its own, or it is refused
with 400. EC2 needs both keys, GCE the key file of a service account, and Kube a kubeconfig
with a token or a client certificate. See the
[providers page](https://docs.dreamlake.ai/lakeshore/providers).

Every member may launch, but only through their own launch server or their own Slurm
login. When the provider's launch server belongs to somebody else, say so; do not
change its binding to get past it. Whoever started a machine, Pod or job can end it,
and so can an owner. For `403 access_rule`, use the `access-rules` action of
`dreamlake-cli`.

The next steps on accounts are for a namespace owner. A member does not need them: with
`--host-name`, the launch makes the account of the new machine itself.

Create one namespace-owned service account for each Nymph daemon. Give it only
explicit project or host grants needed by its workload; the namespace owner
manages access. A service account is not a human login and does not inherit the
owner's access. Retrying account creation with identical name and description
recovers the same account; revoked names cannot be reused.

For automatic EC2 setup, pass `--host-name` to
`providers instances launch`, with `--count 1` and an explicit request ID. The
matching server creates a dedicated account, installs Nymph and the pinned CLI,
and delivers an instance-bound capability through KMS at runtime. Verify the
protected-delivery prerequisites before a billed launch; never put credentials
in user data. Use `--service-account` to select an unused account prepared with grants. Never copy human
login tokens or cloud credentials to a worker for this flow. Cloud launch is
billed and must be within the user's requested scope. Do not create extra hosts
as an implicit retry. Inspect a lost launch by its request ID before retrying
identical input.

Select workload software explicitly in the existing launch layers with
`agentSetup`: pinned `nodeVersion`, optional `codexVersion`/`claudeVersion`, and
opt-in `startCodexDaemon`. See the providers reference for the supported schema.
Omission installs no Node or harness and starts no agent daemon. Keep hardware,
software and startup choices in the user's project/preset; never invent cloud
values or inject vendor credentials. Preflight first and verify the matching
backend supports the field. Existing machines/retry receipts preserve their
original setup; changed choices require a new request ID. Readiness verifies
selected harnesses/skills plus signed machine access, independently of vendor
inference authentication.

For an existing enrolled host, create its dedicated account and use
`service-accounts bind --enrollment` to associate it without restarting Nymph.
Both identities must be in the same namespace; existing different bindings cannot
be replaced.

Use `dl machine self` and a granted `machine host` or `machine project`
read on the provisioned host. Human login uses separate Unix credentials and
`--identity user`; it must not replace background machine credentials.

For current-computer registration, use `dl hosts enroll --local --name
<namespace/group/host>`. Enrollment prints readable text by default; add `--json`
when a program needs the structured result, including pending and error receipts.
`--quiet` suppresses progress, not the final result. Text-output behavior requires
CLI 0.52.1; consult the host enrollment reference for local
Linux/macOS prerequisites. Keep the request ID for identical-input retries and
never treat a pending receipt as online.

Whether web terminal is enabled on host enrollment and on enrolled provider
launches, and since which CLI, is in [web terminal](../reference/cli-host-enrollment.md#web-terminal)
and [after an enrolled launch](../reference/cli-providers.md#web-terminal-after-an-enrolled-launch). The selected option enables Nymph SSH for that Unix user; the gateway discovers
the exact signed enrollment and authorizes bounded sessions through the owner account. Use `--no-web-terminal` to opt out;
never grant unrelated or previously enrolled workers as a side effect. This
requires the owner-scoped discovery/delegation API, a compatible control plane, Nymph 0.1.11+
and system OpenSSH. Report terminal readiness separately. A pending terminal
setup retains the launch receipt; retry the same request ID without creating
another instance. No personal login or SSH credentials go onto the host.

Ripple metrics at enrollment. Use the automatic path only when the installed
`dl hosts enroll --help` lists both `--ripple` and `--no-ripple`; CLI 0.142.0
and earlier do not, and an updated docs page or merged change does not prove
the installed CLI has them. Behaviour, receipt statuses and server
requirements are in the [enrollment reference](../reference/cli-host-enrollment.md#enrollment).
When the flags are present:

- A new local, SSH or web-generated enrollment installs Ripple after the core
  enrollment is online, signed with the enrollment's own identity, as the
  enrolled user. Do not ask the operator for a token, copy one in, use sudo or
  hand-edit receiver configuration. Pass `--no-ripple` only when the user opts
  out; the web Enroll dialog adds it when metrics are turned off.
- An existing enrollment is left as it is, including any Ripple already
  monitoring it. Pass `--ripple` on a rerun of its same enrollment command only
  when the user asks to add Ripple there and none reports it yet; never
  re-enroll, rename or change the request to turn it on.
- Report the `Ripple metrics:` line (`ripple` in JSON) separately from the core
  result, as printed. `pending` means the binding is set but the collector's
  supervisor is not running yet; `awaiting_data` means the collector is
  installed but the server has yet to confirm a fresh sample. Report either
  with the receipt's `action`, never as failed, and do not re-enroll. Only
  `ready` shows that DreamLake received a fresh Ripple sample. For `failed` (for example `server_unsupported` when the
  deployed server does not accept the binding), keep the host enrolled and the
  request ID, follow `action`, and retry only with the receipt's same command.
  Never claim metrics for `failed`, `skipped`, `disabled` or `not_requested`.
- Without the flags (older CLI), enrollment sets up no Ripple and the receipt
  has no Ripple line. If the user wants host metrics anyway, use the manual
  operator-issued binding in the `service` action of `dreamlake-ripple`;
  otherwise update to a CLI whose `dl hosts enroll --help` lists the flags.
- `dl hosts metrics` shows the enrollment's default Resources source. For a
  host with an explicit legacy Metrics Source, that default can still show
  Nymph history; only the origin-qualified server read used by the enrollment
  receipt verifies actual Ripple. Never infer Ripple from generic readings, and
  leave the old Source in place ([hosts](hosts.md)).

Check `hosts status` and the intended workload separately: launched, enrolled,
online, and workload-ready are distinct states. Never index terminal or workload
output automatically. Account revocation does not stop or terminate an instance;
if revocation delivery is pending, report it and retry rather than claim success.

This guide does not add SDK support, native filesystem capabilities, or an
arbitrary secret-export command. Use the corresponding task guides for uploads,
Memos, artifacts and workflows; their authorization and revision rules remain
unchanged.

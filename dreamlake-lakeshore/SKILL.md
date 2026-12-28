---
name: dreamlake-lakeshore
description: Run a Python function, or commands in a sandbox, on a remote GPU with data from DreamLake, tokens or other secrets from its Vault, a container image of your choice or system packages, and operate DreamLake compute through the CLI — connect Lakeshore (Add Host, Runtime workers, queue mounts), share a compute connection with another namespace, enroll and inspect hosts and terminal sessions, read Slurm and externally launched jobs, provision machines through a user-configured launch server, discover and collaborate on Infrastructure Stacks (manual or automated Terraform setup), connect AWS, run GitHub Actions CI/CD jobs on DreamLake machines. Use for "run this on a GPU" and any host, machine, queue, Stack, AWS-connection or CI/CD runner task. Not for uploads, Memos, artifacts, scenes or datasets.
---

# DreamLake Lakeshore and compute

Running Python on DreamLake compute, and the compute itself: connecting machines,
inspecting them, provisioning more, and the infrastructure and cloud connections behind it. CLI install, login and environment are the `setup` action of `dreamlake-cli` (installed with this skill); read it first.

## Launch-server requirement (safety rule, read before any launch)

Before any workload or machine launch, verify the explicitly user-configured
launch server and its appropriate IAM role. Never use or broaden control-plane
or service IAM, substitute ambient service credentials or an operator Vault IAM
user, or execute provider launches directly from the hosted backend. If that
route is missing or unverified, stop new launch and provisioning actions and
report the gap; read-only inspection may continue. The full rule is in [machines](actions/machines.md).
**Exception:** a [function run](actions/function-runs.md) (`@dls.udf` with `.remote()`, `.submit()` or `.map()`) or a [sandbox](actions/sandboxes.md) goes to
a worker on a machine that is already enrolled. It starts no machine and provisions nothing, so this rule does not apply.
Nothing changes for enrolling or starting machines. Do not rely on an elastic queue: it cannot run functions on machines that it starts, and starts none on the DreamLake service today.

Every member may add hosts, launch machines, and change and run CI/CD: do not send them to an owner first. On `403 access_rule`, use the `access-rules` action of `dreamlake-cli`.

## Actions

| Request | Action |
| --- | --- |
| Run a Python function or script on a remote GPU with DreamLake data; replace `dl launch` or `runner=` | [function runs](actions/function-runs.md) |
| Run commands one after the other in a remote container that stays open (`dls.Sandbox`), or in several that talk to each other (`dls.SandboxGroup`) | [sandboxes](actions/sandboxes.md) |
| Give a function or a sandbox a token or a password from the Vault (`RunConfig(secrets=…)`) | [secrets](actions/secrets.md) |
| Run a function or a sandbox in a container image, public or private, for a system package, a database or another PyTorch (`RunConfig(image=…, image_secret=…)`) | [own images](actions/own-images.md) |
| Install a system package with `apt-get` in a function or a sandbox, or run a program there that needs root (`RunConfig(root=True)`) | [root](actions/root.md) |
| Connect Lakeshore: Add Host, Runtime workers, queue mounts, connection upkeep; share a compute connection with another namespace | [lakeshore](actions/lakeshore.md) |
| Reopen a saved browser Thread or save the current panels | [threads](actions/threads.md) |
| Hosts, IP addresses, system inventory, enrollments, Nymph upgrades, metrics, SSH/exec, power, catalog visibility, agent terminal sessions | [hosts](actions/hosts.md) |
| Create a named tmux session, reopen an exact session reference, or author a tmux action directive | [tmux](actions/tmux.md) |
| SSH usage/limits, Nymph capacity configuration and command permission boundaries | [SSH capacity and permissions](actions/ssh-capacity.md) |
| Share, list or revoke a teammate's or a team's connection access to one host enrollment (Unix account) | [host access](actions/host-access.md) |
| Move a personally owned host between namespaces, keeping it private (CLI or documented SDK fallback) | [move a host](actions/host-move.md) |
| Transfer a Computer to a different account and verify new session discovery | [transfer an enrolled Computer](actions/host-transfer.md) |
| Read Slurm scheduler jobs; register and report externally launched work | [jobs](actions/jobs.md) |
| CI/CD: log in to DreamLake from GitHub Actions without a stored key (trusted repository); run GitHub Actions jobs on DreamLake GPU or own runner pools, inspect runs and their evidence, administer DreamLake GPU | [cicd](actions/cicd.md) |
| Machine identities, service accounts, launch-server binding, provisioning and EC2 launches | [machines](actions/machines.md) |
| Infrastructure Stacks: discover and collaborate (manual and automated Terraform setup), register an empty backend, Kubernetes capacity | [infrastructure](actions/infrastructure.md) |
| Rename or relocate an existing Infrastructure registration (CLI, Python SDK or agent tools) | [move an Infrastructure registration](actions/infrastructure-move.md) |
| "Connect AWS to DreamLake" with the curated starter | [connect-aws](actions/connect-aws.md) |

Each action is one task. Flag detail is in `reference/` or `dl <command> --help`.

## Boundaries

- Uploads, Sources, Vault, Project moves, ownership transfer and session links
  are actions of `dreamlake-cli`; this skill names them and does not repeat them.
- Running a registered UDF on a host is the `registered-udf` action of `dreamlake-cli`; workflows are `dreamlake-workflows`.
- Infrastructure Stacks move with a whole Project through the `projects`
  action of `dreamlake-cli`; `infra move` / `infra transfer` here cover a
  single Stack.
- Ripple set up by `dl hosts enroll` (`--ripple` / `--no-ripple`) is the
  `machines` action here. Installing, running or removing the collector by
  hand, including the operator-token binding, is `dreamlake-ripple`; reading
  the readings back is `hosts metrics` here.

## Conventions

- Check the installed `dl --version` and `--help` against each action's
  version floor. A merged change, updated docs or an installed skill does not
  prove the executable or the server supports a command.
- Host IDs, enrollment IDs, cloud instance IDs and Nymph supervisor IDs are
  different identifiers; keep request IDs and revisions for retries, and never
  mint a new request ID to get past a conflict.
- An online enrollment, a saved session descriptor or a fresh tracking report
  is not proof that a process is running; preserve unknown as unknown.

## Canonical source

Product facts live on the documentation sites, not in this skill: cli.dreamlake.ai (commands, starting at
[Lakeshore](reference/cli-lakeshore.md)) and docs.dreamlake.ai (product). Every page is fetchable as Markdown at
`<page-url>.md`, and each site's full corpus at `<site>/llms-full.txt`.
`reference/` holds the pages listed in `skill.json` `docs[]`, fetched by CI as `reference/<site>-<slug>.md`; do not edit them.

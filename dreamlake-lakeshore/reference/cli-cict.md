<!-- generated from https://cli.dreamlake.ai/cict.md at 0.202.10 1936b3d4; do not edit -->

# CI/CT with GitHub Actions

`dl cict` manages CI/CT channel A: GitHub Actions jobs that ask for a
DreamLake label (`runs-on: dreamlake-<pool>`) run on DreamLake machines
through single-use runners, and their declared evidence is written to a
Source. How the flow works, the workflow contract and the evidence files are
described in the product guide,
[CI/CT with GitHub Actions](https://docs.dreamlake.ai/lakeshore/cict).

These commands need a server with the GitHub runner integration enabled;
otherwise every command returns HTTP 404 `github_runners_disabled`. The same
operations are available in TypeScript as `dl.cict(namespace)` and in Python
as `client.cict`.

## Where a namespace stands

```bash cli-help="cict status"
dl cict status my-team
dl cict status my-team --json
```

`status` lists every setup step (GitHub, DreamLake GPU, and the six steps for
your own Slurm cluster), marks which are done and prints the next one with the
page, command and API call that does it. Once ready it prints the `runs-on`
line to use. It is the starting point for an agent setting up CI/CT: repeat it
and do the next step. Only installing the GitHub App needs a person in a
browser; enrolling a login node needs SSH, and binding its service account
needs a namespace owner. TypeScript: `dl.cict(ns).onboarding()`.

## Connect GitHub

```bash cli-help="cict github"
dl cict github connect my-team
dl cict github installations my-team
```

```bash cli-help="cict github connect"
dl cict github connect my-team
```

`connect` prints a GitHub App install link. Open it within 15 minutes in a
browser signed in to DreamLake as the same user, install the App on an
organization or account and select repositories. GitHub returns to the
DreamLake setup page, which binds the installation to the namespace after
checking that your GitHub user can access it. Starting the binding requires
the namespace's execution-admin permission.

```bash cli-help="cict github installations"
dl cict github installations my-team --json
```

An installation is bound to one namespace. Uninstalling or suspending the App
on GitHub deletes or suspends the binding.

## Runner pools

A pool maps `runs-on` labels to a Slurm provider and, optionally, to a Source
for evidence. Jobs whose labels match no pool are recorded as `unmatched` and
get no runner.

```bash cli-help="cict pools"
dl cict pools create my-team --name bos14-gpu \
  --provider 0123456789abcdef01234567 \
  --evidence-source 1123456789abcdef01234567
dl cict pools list my-team
dl cict pools delete my-team/2123456789abcdef01234567
```

```bash cli-help="cict pools create"
dl cict pools create my-team --name bos14-gpu \
  --provider 0123456789abcdef01234567 \
  --evidence-source 1123456789abcdef01234567 --evidence-prefix ci \
  --env DREAMLAKE_ROBOT_ASSETS_CACHE=/work/assets
```

- `--name` is lowercase letters, digits and hyphens. Without `--label`, the
  pool serves the single label `dreamlake-<name>`. Each `--label` must be
  `dreamlake` or start with `dreamlake-`; `self-hosted`, `linux` and `x64`
  are implicit. When several pools match a job, the most specific wins.
- `--provider` is a Slurm provider in the namespace on which you have your own
  association. Runners start as you (the pool creator) until service-account
  grants replace this.
- `--evidence-source` receives each run's evidence under
  `<prefix or ci>/<owner>/<repo>/<YYYY-MM-DD>/<HHMMSS>_<job>_<sha7>_<jobId>`.
- `--env NAME=value` adds a machine fact every job sees, such as a cache path
  on the cluster. Values are visible to anything running on the pool; never
  pass secrets. Names starting with `DREAMLAKE_GITHUB`, `DREAMLAKE_RUN`,
  `DREAMLAKE_RESULTS`, `DREAMLAKE_METRICS`, `DREAMLAKE_JOB`,
  `DREAMLAKE_CACHE`, `GITHUB_`, `RUNNER_` or `SLURM_` are refused. At most 32.

```bash cli-help="cict pools list"
dl cict pools list my-team --json
```

```bash cli-help="cict pools delete"
dl cict pools delete my-team/2123456789abcdef01234567
```

Deleting is refused with `runner_pool_busy` while the pool still serves
running jobs or collects their evidence; delete it after they finish.

```bash cli-help="cict pools update"
dl cict pools update my-team/2123456789abcdef01234567 --provider 0123456789abcdef01234567
dl cict pools update my-team/2123456789abcdef01234567 --no-evidence --clear-env
```

`update` changes a pool for the next job; running jobs keep the provider,
evidence location and environment they started with. `--env` replaces every
variable. The name cannot change.

```bash cli-help="cict pools targets"
dl cict pools targets my-team
```

`targets` lists the namespace's Slurm providers and whether a pool can start
runners on each: `usable`, or the reason it cannot (`no_association`: no host
is bound to it; `no_launch_layer`: no GPU, memory and time settings;
`legacy_provider`).

## Runs

A run is one GitHub Actions job that asked for a DreamLake label, joined with
the runner that served it. Its ID is `<installationId>-<jobId>`.

```bash cli-help="cict runs"
dl cict runs list my-team --limit 20
dl cict runs show my-team/91234567-48812345678 --file metrics.json
```

To [link an evaluation in Chat or a Memo](https://cli.dreamlake.ai/notes/rich-content#task-agent-benchmark-and-evaluation-references),
copy the full `id` from the JSON result. It pairs the GitHub installation ID
with a job ID. A workflow run number alone cannot identify the job.

```bash cli-help="cict runs list"
dl cict runs list my-team --limit 20 --json
```

Each line shows the run ID, status or conclusion, repository, job, commit,
routing (pool name, `unmatched`, `unbound` or `rejected:<reason>`) and the
evidence state (`pending`, `written`, `failed` or `none`). CI/CT does not
compare runs or read a result format: a job's own steps decide whether it
passes.

```bash cli-help="cict runs show"
dl cict runs show my-team/91234567-48812345678
dl cict runs show my-team/91234567-48812345678 --file metrics.json --json
```

`show` adds the GitHub job link, the runner and its Slurm job, a runner error
code when start failed, and the evidence location. `--file <path>` also reads
one JSON file the run declared as evidence, relative to its evidence folder;
it is `null` when the run did not write it or evidence is not written yet.
`dl cict runs compare` was removed with baseline comparisons.

## Run a workflow from DreamLake

```bash cli-help="cict dispatch"
dl cict dispatch my-team --repo acme/sim --workflow cict.yml
dl cict dispatch my-team --repo acme/sim --workflow cict.yml --ref isaac-sim --input sim_seconds=120
```

`dispatch` runs a repository's workflow without a push or pull request: it is
GitHub's `workflow_dispatch`, sent through the namespace's GitHub App
installation, so the workflow must declare `workflow_dispatch:` and every
`--input` you pass (GitHub refuses others and the reason is printed). Without
`--ref` it runs the repository's default branch; `--installation` picks the
GitHub account when several are connected. Its DreamLake jobs run, queue and
are billed like any other, and `dl cict runs show` names you in `by`. GitHub
shows the run as started by the DreamLake App. Needs `lakeshore:use`; only
private repositories, at most 10 runs a minute per namespace. When GitHub's
answer is lost the run may have started: check the repository's Actions page.
`dispatch` exits 1 when GitHub did not start the run and 2 when the outcome is
not known yet; it then prints the command to ask again with `--request-id`,
which returns the recorded answer and never starts the run twice.

```bash cli-help="cict dispatches"
dl cict dispatches my-team --limit 10
```

`dispatches` lists the workflows run from DreamLake, newest first, with
whether each started (`dispatched`, `failed` with the reason, or `unknown`).

## DreamLake GPU

DreamLake GPU runs jobs on machines DreamLake provides, chosen by `runs-on`
label; no pool is needed. The DreamLake team enables it for a namespace.

```bash cli-help="cict platform"
dl cict platform show my-team
dl cict platform start my-team
dl cict usage my-team
```

```bash cli-help="cict platform show"
dl cict platform show my-team --json
```

`show` prints the machine catalog with each machine type's price per GPU-hour,
whether the namespace may use it (not enabled, enabled but not started, in
use, or paused), its concurrency limit, running and queued jobs, where results
go and this month's GPU time. With prepaid billing on it adds what this month
was charged; otherwise what the GPU time is worth (not charged).

`dl cict runs show` adds a `cost` line for a DreamLake GPU job: the credit it
holds while it runs (its time limit at its price), then what it was charged
(the GPU time Slurm measured, at least 60 seconds on every GPU), or why it
was not charged. Its `GPU time` line shows the time billed next to the time
used when the minimum raised it. Billing runs on
sandboxes for now: no real money moves.

```bash cli-help="cict platform start"
dl cict platform start my-team
dl cict platform start my-team --source 1123456789abcdef01234567
```

`start` creates the `cict-evidence` Source for results, or uses `--source`,
and records you as the person who authorizes those writes. Creating a Source
needs the namespace admin role.

```bash cli-help="cict platform source"
dl cict platform source my-team --source 1123456789abcdef01234567
```

```bash cli-help="cict usage"
dl cict usage my-team
dl cict usage my-team --month 2026-10 --json
dl cict usage my-team --jobs --sender octocat --limit 20
```

`usage` reports a month of DreamLake GPU time, from each job's start to its
end, by the GitHub user who triggered each job and by repository and
workflow. GPU time is billed per second with a minimum of 60 seconds on every
GPU for each job: where that minimum makes the billed time more than the time
used, both are shown, as in `10 GPU s (billed 60 GPU s)`; `--json` has
`gpuSeconds` (used) and `billedGpuSeconds` (billed). `--jobs` lists the jobs newest first instead; `--sender LOGIN`
keeps one person's and `--limit` caps how many (1–500). The month line and
each job show what was charged (or `charge pending` until Slurm reports), or
what the GPU time is worth when DreamLake GPU is not billed.

### Administer DreamLake GPU

These commands are for admins of the platform namespace.

```bash cli-help="cict platform admin"
dl cict platform admin list
dl cict platform admin allow robotics-lab --limit 2
dl cict platform admin pause robotics-lab
```

```bash cli-help="cict platform admin list"
dl cict platform admin list --json
```

```bash cli-help="cict platform admin allow"
dl cict platform admin allow robotics-lab --limit 2
```

`allow` lets a namespace use DreamLake GPU, or resumes a paused one. A
namespace whose admin already started keeps its results Source.

```bash cli-help="cict platform admin pause"
dl cict platform admin pause robotics-lab
```

```bash cli-help="cict platform admin limit"
dl cict platform admin limit robotics-lab 4
```

```bash cli-help="cict platform admin providers"
dl cict platform admin providers
```

`providers` lists the Slurm providers in the platform namespace and what one
job gets on each, read from its launch layer. A provider without a bound host,
a launch layer or a GPU in it cannot back a machine type.

```bash cli-help="cict platform admin machine"
dl cict platform admin machine gpu-rtx5090 --label blacksmith-4vcpu-gpu-rtx5090-ubuntu-2404 \
  --provider 0123456789abcdef01234567 --limit 6 --enable \
  --env DREAMLAKE_ROBOT_ASSETS_CACHE=/work/shared/robot-assets
dl cict platform admin machine gpu-rtx5090 --disable
dl cict platform admin machine gpu-rtx5090 --price 240
```

`machine` creates or changes a machine type. A machine type is what one job
gets, not one machine: jobs land on any free node of the provider's partition.
The GPUs, CPUs, memory and time limit come from the provider's launch layer,
so they always match what Slurm allocates; `--limit` caps jobs at once across
all namespaces. Runners start with the provider's association. `--price`
sets the price in credits per GPU-hour (one credit is $0.005, so `240` is
$1.20); `--price 0` makes it free and `--price none` clears it. A job keeps the price it started at, so a
change applies to later jobs only. A machine type without a price cannot run
jobs while billing is on.

## Troubleshooting

| Symptom | Meaning |
| --- | --- |
| routing `unbound` | The repository's App installation is not bound to a namespace; run `dl cict github connect`. |
| routing `unmatched` | No pool or DreamLake GPU label covers every label in `runs-on`; check `dl cict pools list` and `dl cict platform show`. |
| `queued #N` | A DreamLake GPU job waiting for a slot in the namespace or on the machine type. |
| `held: insufficient_credit` | The namespace's credit cannot cover what the job holds while it runs; add credit in Settings → Billing and it starts within a minute. |
| `held: billing_budget_exceeded` | The namespace's spending limit is reached (a new account's limit is zero); a namespace owner raises it in Settings → Billing. |
| `held: billing_setup_required` | The namespace has no billing account yet; a namespace owner sets it up in Settings → Billing. |
| `held: machine_unpriced` | The machine type has no price; a platform admin sets one with `--price`. |
| `held: evidence_authorizer_invalid` | The person who authorized result writes can no longer write; run `dl cict platform source`. |
| routing `refused:platform_not_activated` | DreamLake GPU is enabled but not started; run `dl cict platform start`. |
| routing `refused:platform_not_allowed` | DreamLake GPU is not enabled for the namespace. |
| routing `rejected:public_repository` | Public repositories are refused unless the server allows them. |
| runner `failed` with `target_not_supported` | The pool targets a host; only Slurm pools start runners today. |
| evidence `failed` | The run declared no readable `results.json`, or a declared path was invalid. See the product guide. |

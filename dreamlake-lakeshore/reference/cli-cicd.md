<!-- generated from https://cli.dreamlake.ai/cicd.md at 0.214.0 9571cd71; do not edit -->

# CI/CD with GitHub Actions

`dl cicd` manages CI/CD channel A: GitHub Actions jobs that ask for a
DreamLake label (`runs-on: dreamlake-<pool>`) run on DreamLake machines
through single-use runners, and their declared evidence is written to a
Source. How the flow works, the workflow contract and the evidence files are
described in the product guide,
[CI/CD with GitHub Actions](https://docs.dreamlake.ai/lakeshore/cicd).

These commands need a server with the GitHub runner integration enabled;
otherwise every command returns HTTP 404 `github_runners_disabled`. The same
operations are available in TypeScript as `dl.cicd(namespace)` and in Python
as `client.cicd`.

## Where a namespace stands

```bash cli-help="cicd status"
dl cicd status my-team
dl cicd status my-team --json
```

`status` lists every setup step (GitHub, DreamLake GPU, and the six steps for
your own Slurm cluster), marks which are done and prints the next one with the
page, command and API call that does it. Once ready it prints the `runs-on`
line to use. It is the starting point for an agent setting up CI/CD: repeat it
and do the next step. Only installing the GitHub App needs a person in a
browser; enrolling a login node needs SSH, and binding its service account
needs a namespace owner. TypeScript: `dl.cicd(ns).onboarding()`.

## Connect GitHub

```bash cli-help="cicd github"
dl cicd github connect my-team
dl cicd github installations my-team
dl cicd github trust my-team --repo acme/sim --bundle my-team/kitchen --dash my-team/eval
```

```bash cli-help="cicd github connect"
dl cicd github connect my-team
```

`connect` prints a GitHub App install link. Open it within 15 minutes in a
browser signed in to DreamLake as the same user, install the App on an
organization or account and select repositories. GitHub returns to the
DreamLake setup page, which binds the installation to the namespace after
checking that your GitHub user can access it. Every member of the namespace
may connect it, unless an [access rule](https://cli.dreamlake.ai/organizations#access-rules) says otherwise.

```bash cli-help="cicd github installations"
dl cicd github installations my-team --json
```

An installation is bound to one namespace. Uninstalling or suspending the App
on GitHub deletes or suspends the binding.

## Trusted repositories

**CLI and TypeScript 0.213.0+, with a matching server.** Workflows of a trusted
repository sign in without a stored key. GitHub vouches for the job, and DreamLake
gives it a token that works for a short time and only for what you chose. This works
on every runner, not only on DreamLake machines.

```bash cli-help="cicd github trust"
dl cicd github trust my-team --repo acme/sim --bundle my-team/kitchen --dash my-team/eval
dl cicd github trust my-team --repo acme/sim --branch main --workflow evaluate.yml \
  --dash my-team/eval --max-minutes 120
```

- `--bundle`, `--dash` and `--dash-read` say what the jobs may use, as for
  [API tokens](https://cli.dreamlake.ai/auth#api-tokens). At least one is required, and full access is not possible.
- `--branch` defaults to the repository's default branch, `--workflow` to every workflow.
- `--max-minutes` is how long a job's token works: 5 to 360, default 60.

The jobs act as you, so they lose access when you do. Adding a trust needs your own
login, not an API token; every member may. A private repository must be
visible to a GitHub App installation of the namespace; otherwise the answer is
`repository_not_visible`.

In the workflow, allow the job to ask GitHub for its identity, and sign in:

```yaml
permissions:
  id-token: write
  contents: read
jobs:
  evaluate:
    runs-on: ubuntu-latest
    steps:
      - run: npm install -g @dreamlake/dreamlake-cli
      - run: dl login --github my-team
      - run: dl bundle pull my-team/kitchen
```

`dl login --github` hides the token in the log and sets `DREAMLAKE_API_KEY` for the
later steps, so `dl` and the Python SDK are signed in there. It saves no login file.
With `--env` or `--url` it also sets `DREAMLAKE_REMOTE`.

When the job may write to exactly one Dash project, the login also sets
`DREAMLAKE_DASH=<namespace/project>`, which `vuer-lab evaluate` uses when you give no
`--dash`. A `DREAMLAKE_DASH` that the job already has is kept. With several projects
nothing is set, and the login prints the names to choose from.

Runs started by `push`,
`workflow_dispatch` or `schedule` on a trusted branch can sign in; pull requests cannot.

```bash cli-help="cicd github trusts"
dl cicd github trusts my-team
dl cicd github trusts my-team --json
```

```bash cli-help="cicd github untrust"
dl cicd github untrust my-team/2123456789abcdef01234567
```

`untrust` also revokes the tokens that the repository's jobs received. TypeScript:
`dl.cicd(ns).trusts.create`, `list` and `remove`.

## Runner pools

A pool maps `runs-on` labels to a Slurm provider and, optionally, to a Source
for evidence. Jobs whose labels match no pool are recorded as `unmatched` and
get no runner.

```bash cli-help="cicd pools"
dl cicd pools create my-team --name bos14-gpu \
  --provider 0123456789abcdef01234567 \
  --evidence-source 1123456789abcdef01234567
dl cicd pools list my-team
dl cicd pools delete my-team/2123456789abcdef01234567
```

```bash cli-help="cicd pools create"
dl cicd pools create my-team --name bos14-gpu \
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

```bash cli-help="cicd pools list"
dl cicd pools list my-team --json
```

```bash cli-help="cicd pools delete"
dl cicd pools delete my-team/2123456789abcdef01234567
```

Deleting is refused with `runner_pool_busy` while the pool still serves
running jobs or collects their evidence; delete it after they finish.

```bash cli-help="cicd pools update"
dl cicd pools update my-team/2123456789abcdef01234567 --provider 0123456789abcdef01234567
dl cicd pools update my-team/2123456789abcdef01234567 --no-evidence --clear-env
```

`update` changes a pool for the next job; running jobs keep the provider,
evidence location and environment they started with. `--env` replaces every
variable. The name cannot change.

```bash cli-help="cicd pools targets"
dl cicd pools targets my-team
```

`targets` lists the namespace's Slurm providers and whether a pool can start
runners on each: `usable`, or the reason it cannot (`no_association`: no host
is bound to it; `no_launch_layer`: no GPU, memory and time settings;
`legacy_provider`).

## Runs

A run is one GitHub Actions job that asked for a DreamLake label, joined with
the runner that served it. Its ID is `<installationId>-<jobId>`.

```bash cli-help="cicd runs"
dl cicd runs list my-team --limit 20
dl cicd runs show my-team/91234567-48812345678 --file metrics.json
```

To [link an evaluation in Chat or a Memo](https://cli.dreamlake.ai/notes/rich-content#task-agent-benchmark-and-evaluation-references),
copy the full `id` from the JSON result. It pairs the GitHub installation ID
with a job ID. A workflow run number alone cannot identify the job.

```bash cli-help="cicd runs list"
dl cicd runs list my-team --limit 20 --json
```

Each line shows the run ID, status or conclusion, repository, job, commit,
routing (pool name, `unmatched`, `unbound` or `rejected:<reason>`) and the
evidence state (`pending`, `written`, `failed` or `none`). CI/CD does not
compare runs or read a result format: a job's own steps decide whether it
passes.

```bash cli-help="cicd runs show"
dl cicd runs show my-team/91234567-48812345678
dl cicd runs show my-team/91234567-48812345678 --file metrics.json --json
```

`show` adds the GitHub job link, the runner and its Slurm job, a runner error
code when start failed, and the evidence location. `--file <path>` also reads
one JSON file the run declared as evidence, relative to its evidence folder;
it is `null` when the run did not write it or evidence is not written yet.
`dl cicd runs compare` was removed with baseline comparisons.

## Run a workflow from DreamLake

```bash cli-help="cicd dispatch"
dl cicd dispatch my-team --repo acme/sim --workflow cicd.yml
dl cicd dispatch my-team --repo acme/sim --workflow cicd.yml --ref isaac-sim --input sim_seconds=120
```

`dispatch` runs a repository's workflow without a push or pull request: it is
GitHub's `workflow_dispatch`, sent through the namespace's GitHub App
installation, so the workflow must declare `workflow_dispatch:` and every
`--input` you pass (GitHub refuses others and the reason is printed). Without
`--ref` it runs the repository's default branch; `--installation` picks the
GitHub account when several are connected. Its DreamLake jobs run, queue and
are billed like any other, and `dl cicd runs show` names you in `by`. GitHub
shows the run as started by the DreamLake App. Every member may; only
private repositories, at most 10 runs a minute per namespace. When GitHub's
answer is lost the run may have started: check the repository's Actions page.
`dispatch` exits 1 when GitHub did not start the run and 2 when the outcome is
not known yet; it then prints the command to ask again with `--request-id`,
which returns the recorded answer and never starts the run twice.

```bash cli-help="cicd dispatches"
dl cicd dispatches my-team --limit 10
```

`dispatches` lists the workflows run from DreamLake, newest first, with
whether each started (`dispatched`, `failed` with the reason, or `unknown`).

## DreamLake GPU

DreamLake GPU runs jobs on machines DreamLake provides, chosen by `runs-on`
label; no pool is needed. The DreamLake team enables it for a namespace.

```bash cli-help="cicd platform"
dl cicd platform show my-team
dl cicd platform start my-team
dl cicd usage my-team
```

```bash cli-help="cicd platform show"
dl cicd platform show my-team --json
```

`show` prints the machine catalog with each machine type's price per GPU-hour,
whether the namespace may use it (not enabled, enabled but not started, in
use, or paused), its concurrency limit, running and queued jobs, where results
go and this month's GPU time. With prepaid billing on it adds what this month
was charged; otherwise what the GPU time is worth (not charged).

`dl cicd runs show` adds a `cost` line for a DreamLake GPU job: the credit it
holds while it runs (its time limit at its price), then what it was charged
(the GPU time Slurm measured, at least 60 seconds on every GPU), or why it
was not charged. Its `GPU time` line shows the time billed next to the time
used when the minimum raised it. Billing runs on
sandboxes for now: no real money moves.

```bash cli-help="cicd platform start"
dl cicd platform start my-team
dl cicd platform start my-team --source 1123456789abcdef01234567
```

`start` creates the `cicd-evidence` Source for results, or uses `--source`,
and records you as the person who authorizes those writes. Creating a Source
needs a namespace owner; with `--source`, any member who can write that Source may.

```bash cli-help="cicd platform source"
dl cicd platform source my-team --source 1123456789abcdef01234567
```

```bash cli-help="cicd usage"
dl cicd usage my-team
dl cicd usage my-team --month 2026-10 --json
dl cicd usage my-team --jobs --sender octocat --limit 20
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

```bash cli-help="cicd platform admin"
dl cicd platform admin list
dl cicd platform admin allow robotics-lab --limit 2
dl cicd platform admin pause robotics-lab
```

```bash cli-help="cicd platform admin list"
dl cicd platform admin list --json
```

```bash cli-help="cicd platform admin allow"
dl cicd platform admin allow robotics-lab --limit 2
```

`allow` lets a namespace use DreamLake GPU, or resumes a paused one. A
namespace whose admin already started keeps its results Source.

```bash cli-help="cicd platform admin pause"
dl cicd platform admin pause robotics-lab
```

```bash cli-help="cicd platform admin limit"
dl cicd platform admin limit robotics-lab 4
```

```bash cli-help="cicd platform admin providers"
dl cicd platform admin providers
```

`providers` lists the Slurm providers in the platform namespace and what one
job gets on each, read from its launch layer. A provider without a bound host,
a launch layer or a GPU in it cannot back a machine type.

```bash cli-help="cicd platform admin machine"
dl cicd platform admin machine gpu-rtx5090 --label dreamlake-gpu-rtx5090 \
  --provider 0123456789abcdef01234567 --limit 6 --enable \
  --env DREAMLAKE_ROBOT_ASSETS_CACHE=/work/shared/robot-assets
dl cicd platform admin machine gpu-rtx5090 --disable
dl cicd platform admin machine gpu-rtx5090 --price 240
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
| `dl login --github` says the job is not trusted | The repository, branch, workflow file or event does not match; compare the printed values with `dl cicd github trusts`. |
| routing `unbound` | The repository's App installation is not bound to a namespace; run `dl cicd github connect`. |
| routing `unmatched` | No pool or DreamLake GPU label covers every label in `runs-on`; check `dl cicd pools list` and `dl cicd platform show`. |
| `queued #N` | A DreamLake GPU job waiting for a slot in the namespace or on the machine type. |
| `held: insufficient_credit` | The namespace's credit cannot cover what the job holds while it runs; add credit in Settings → Billing and it starts within a minute. |
| `held: billing_budget_exceeded` | The namespace's spending limit is reached (a new account's limit is zero); a namespace owner raises it in Settings → Billing. |
| `held: billing_setup_required` | The namespace has no billing account yet; a namespace owner sets it up in Settings → Billing. |
| `held: machine_unpriced` | The machine type has no price; a platform admin sets one with `--price`. |
| `held: evidence_authorizer_invalid` | The person who authorized result writes can no longer write; run `dl cicd platform source`. |
| routing `refused:platform_not_activated` | DreamLake GPU is enabled but not started; run `dl cicd platform start`. |
| routing `refused:platform_not_allowed` | DreamLake GPU is not enabled for the namespace. |
| routing `rejected:public_repository` | Public repositories are refused unless the server allows them. |
| runner `failed` with `target_not_supported` | The pool targets a host; only Slurm pools start runners today. |
| evidence `failed` | The run declared no readable `results.json`, or a declared path was invalid. See the product guide. |

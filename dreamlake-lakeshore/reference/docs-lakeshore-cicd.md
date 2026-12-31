<!-- generated from https://docs.dreamlake.ai/lakeshore/cicd.md at 0.1.455 b69f71c7d; do not edit -->

# Evaluations with GitHub Actions

Continuous testing for robotics usually needs GPUs, simulator assets and
minutes of compute per change. DreamLake lets a GitHub Actions job run on your
DreamLake machines by changing one line of the workflow:

```yaml
runs-on: dreamlake-gpu-rtx5090   # a DreamLake GPU, or your own pool's label
```

The job can run on either of two kinds of machines:

- **DreamLake GPU**: machines DreamLake provides. Pick one by its label from
  the machine catalog; there is nothing to register or configure.
- **Your own machines**: a runner pool on a Slurm cluster your namespace
  registered, labelled `dreamlake-<pool>`.

GitHub keeps orchestrating the workflow: checkout, steps, logs, the pass/fail
check on the pull request. DreamLake decides which machine takes the job,
starts a single-use runner there, and keeps the evidence
(results, replays, metrics) to a Source, where the Evaluations page and the Source
viewers show it.

This is the GitHub Actions adapter for Evaluations. To start a suite when a
container image is pushed to GHCR, Google Artifact Registry or Amazon ECR, see
[Run a suite when an image is pushed](https://docs.dreamlake.ai/lakeshore/cicd/registry-triggers).
This adapter reads workflow YAML from GitHub. DreamLake also has a separate
[native workflow model](https://docs.dreamlake.ai/workflows); a unified Evaluations view across providers
is planned. GitHub Actions is one supported workflow format, not the definition
of every DreamLake workflow.

## How a job runs

1. A pull request triggers a workflow job with a DreamLake label. GitHub queues
   it and sends a `workflow_job` webhook to DreamLake through the DreamLake
   GitHub App.
2. DreamLake verifies the webhook, finds the namespace the App installation is
   bound to, and picks the namespace's **runner pool** whose labels cover the
   job's `runs-on`, or else the **DreamLake GPU** machine type it names. The
   job is recorded as an evaluation run. A DreamLake GPU job waits in DreamLake's
   queue until the namespace and the machine type have a free slot.
3. DreamLake asks GitHub for a just-in-time runner configuration, valid for one
   job, and submits a Slurm allocation through the pool's provider. The
   allocation runs a small bootstrap: it downloads the pinned GitHub Actions
   runner once into the pool cache (checksum-verified), unpacks it into
   node-local scratch and starts it with that configuration.
4. The runner takes the job and runs the workflow steps on the GPU node. It
   exits after this one job and its scratch directory is removed.
5. When GitHub reports the job completed, DreamLake reads the run's evidence
   manifest, which the machine wrote if the job did not. It copies each file in
   it from the cluster straight into the pool's evidence Source. Files never pass through the DreamLake server.

Nothing is installed or kept running on the cluster for GitHub, and no GitHub
or DreamLake credential is stored in the repository. When a job must also read a
bundle or write to Dash, [trust its repository](#trust-a-github-repository).

## Set up (once)

Any member of the namespace can do this, unless an owner limited it with an
[access rule](https://docs.dreamlake.ai/workspaces/access-rules). Only GitHub asks for more: to connect it,
your GitHub user must be an admin of every repository you select. DreamLake records
who made each change. Removing a pool, a connection or a trust deletes no stored
result, and you can add it again.

**1. Connect GitHub.** In the Evaluations page, open **Setup** and choose
**Connect GitHub** (or run the command below). Open the install link, install the App on your
organization or account and select the repositories that may use DreamLake
machines. Open the link in a browser signed in to DreamLake as the same user,
within 15 minutes. GitHub returns to the DreamLake setup page, which binds the
installation to the namespace.

```bash
dl cicd github connect my-team
dl cicd github installations my-team      # after the browser step
```

Any GitHub organization or personal account can install the App. An
installation is bound to one namespace.

**2. Choose machines.** Use DreamLake GPU, your own machines, or both.

*DreamLake GPU.* The DreamLake team enables it for a namespace. Setup then
shows it as ready: choose **Start using**. That picks or creates the
`cicd-evidence` Source, where runs save their results, and records you as the
person who authorizes those writes. Each run writes with that person's edit right
on the Source: if they leave the namespace or lose it, jobs wait in the queue
and Setup says so until another member chooses **Re-authorize**.
Then add credit: DreamLake GPU is paid from the namespace's prepaid credit.
A namespace owner opens **Settings → Usage & billing → plan & billing**, sets up billing (one click)
and buys a credit pack ($10, $50 or $100); waiting jobs start automatically
once the purchase is credited.
Billing currently runs on Stripe and Metronome sandboxes: pay with a Stripe
test card such as `4242 4242 4242 4242`, and no real money moves. Without
credit, DreamLake GPU jobs wait in the queue and say why. After that, copy a
label from the machine catalog in Setup. See [DreamLake GPU](#dreamlake-gpu)
for limits, prices and how jobs are charged.

*Your own machines.* Only Slurm clusters are supported. The cluster needs a
login node that can run `sbatch`, a directory shared between it and the compute
nodes, `uv` and Python on the compute nodes, and outbound internet from them
(the runner talks to GitHub). Setup → **Your own machines** lists six steps and
shows which are done:

1. **Enroll the login node** (Compute → **Enroll a Host**): run the shown
   command from a terminal that can SSH to it. Jobs run as the Unix user you
   enroll, with that user's files, quota and priority.
2. **Bind a service account** (the host in Compute → **Service account → Bind
   service account**): the machine's own DreamLake identity. Without it jobs
   run but cannot save evidence; revoking it stops that machine's writes. A
   namespace owner does this.
3. **Register a [Slurm provider](https://docs.dreamlake.ai/lakeshore/providers/slurm)** (Providers →
   **Register**): the cluster name and the partitions jobs may use.
4. **Associate the login node** (the provider → **Hosts → Associate an
   enrolled host**): which enrolled Unix account submits, the partition, the
   shared directory as seen by the login node and by compute nodes, and uv and
   Python on compute nodes.
5. **Set the launch layer** (the provider → **Configuration → Set launch
   layer**): what each job asks for, such as
   `{"partition": "gpu", "gres": "gpu:1", "cpusPerTask": 8, "memGiB": 32, "time": "02:00:00"}`.
   **Check** validates it without launching anything.
6. **Create a runner pool** (Setup → **New pool**) or with the CLI. The pool
   name becomes the default label `dreamlake-<name>`. Setup only offers
   providers that can start runners and Sources you can edit, and warns when
   the provider's machine cannot save evidence.

Another spec on the same cluster (more time, another GPU type) is steps 3–6
again with a different launch layer; another cluster is all six.

```bash
dl cicd pools create my-team --name my-gpu \
  --provider <slurm-provider-id> \
  --evidence-source <source-id> \
  --env DREAMLAKE_ROBOT_ASSETS_CACHE=/work/shared/assets
```

`--env` adds machine facts every job on the pool sees, such as where a
read-only dataset cache lives on this cluster. Values are visible to anything
running on the pool; never use them for secrets.

A pool can be edited in Setup: its provider, evidence Source and folder, and
environment. Edits apply to the next job; running jobs keep what they started
with. A pool still serving running jobs, or still collecting their evidence,
cannot be deleted until they finish.

The same steps are available in [Python](https://py.dreamlake.ai/cicd)
(`client.cicd`) and TypeScript (`dl.cicd(namespace)` from
`@dreamlake/dreamlake-cli/api`). See the [CLI reference](https://cli.dreamlake.ai/cicd)
for every flag.

## DreamLake GPU

Each machine type is what **one job** gets, not one machine: jobs land on any
free node of the cluster partition behind it.

Machine labels, limits and prices are deployment configuration. The table below
describes the documented profiles; use Setup’s currently offered catalog for
your namespace before choosing a label. A listed profile does not establish
that it is enabled for your namespace.

| Label | Per job: GPU | CPU | Memory | Time limit | Price |
| --- | --- | --- | --- | --- | --- |
| `dreamlake-gpu-rtx5090` | 1 × RTX 5090 | 8 | 32 GB | 2 h | $2.75 / GPU-hour |
| `dreamlake-gpu-rtx5090-8h` | 1 × RTX 5090 | 8 | 32 GB | 8 h | $2.75 / GPU-hour |
| `dreamlake-gpu-rtxpro6000` | 1 × RTX PRO 6000 | 8 | 32 GB | 2 h | $3.50 / GPU-hour |

The older names, such as `blacksmith-4vcpu-gpu-rtx5090-ubuntu-2404`, still work.

- **Concurrency.** Each namespace runs a limited number of DreamLake GPU jobs
  at once (2 by default), and each machine type has a limit across all
  namespaces. Further jobs wait in DreamLake's queue, oldest first. GitHub
  shows them as queued; the run page shows their place in line.
- **Results.** Evidence goes to your namespace's Source (`cicd-evidence` unless
  you choose another in Setup), under the same folder layout as pools.
- **Cache.** `DREAMLAKE_CACHE_DIR` (kept on the cluster) and
  `DREAMLAKE_NODE_CACHE_DIR` (kept on the node's own disk) are separate for
  each namespace, so no other namespace's jobs reuse or clear yours. Jobs run
  under one cluster account, so this is a separation by path, not a
  permission boundary: keep secrets out of caches. A node cache that no job is
  using may be removed when the node runs short of disk.
- **Usage.** Setup shows a month's GPU time and what it was charged: by the
  GitHub user who triggered each job, by repository and workflow, and job by
  job with a link to each run. `dl cicd usage` prints the same;
  **Settings → Usage & billing → Compute** lists every job.
- **How GPU time is measured.** From the moment Slurm gives the job its node
  until it lets go, times the job's GPUs. Waiting in DreamLake's queue or in
  Slurm's queue is not counted. Right after a job ends its time is an estimate
  from GitHub's job times; within a few minutes Slurm's accounting replaces it.
  A job the infrastructure failed (Slurm `NODE_FAIL` or `BOOT_FAIL`) is not
  priced.
- **60-second minimum.** GPU time is billed per second, with a minimum of 60
  seconds on every GPU for each job (one job is one continuous allocation): a
  10-second job on one GPU is billed 60 GPU-seconds, on four GPUs 240. Usage
  and the run page show both the GPU time a job used (`gpuSeconds`) and the
  GPU time it is billed for (`billedGpuSeconds`); `credits` are for the
  billed time. A job that is not charged at all (listed below) gets no
  minimum.
- **Prices.** Each machine type has a price per GPU-hour, in credits (one
  credit = $0.005; the catalog shows dollars). A job keeps the price it ran
  at, so a later price change does not change past jobs. A machine type
  priced at 0 is free.
- **Paying for a job.** Every DreamLake GPU job is paid from the namespace's
  prepaid credit (Settings → Usage & billing → plan & billing). Before Slurm is asked for a node, the
  most the job can cost — its machine type's time limit, on every GPU it
  holds, at its price — is held from the credit (for example $5.50 for a
  2-hour RTX 5090 job). When the job ends, the GPU time Slurm measured is
  charged, with the 60-second minimum (capped at the time limit, which is
  never held at less than a minute; GitHub's job times if Slurm never
  reports) and the rest is returned. Not charged: a job that never got a node,
  a job cancelled before its runner picked it up (even if Slurm had already
  given the runner a node), and a job the infrastructure failed.
- **Without credit.** A job the namespace cannot pay for — no billing account,
  or remaining credit that is not enough to start it (less than the job
  holds) — waits in DreamLake's queue without taking a GPU. Jobs already
  running are not affected. Its GitHub check and its run page say why, and it
  starts automatically once a purchase is credited. GitHub cancels a job that
  has waited 24 hours for a runner ([GitHub Actions limits](https://docs.github.com/en/actions/reference/limits),
  self-hosted job queue time); re-run it after that. Credit is the
  namespace's balance in Metronome, less what running jobs hold.
- **Allowance.** A namespace can have a usage allowance: an amount of credit
  for a term (for example $2,000, which is 400,000 credits, for two months),
  granted as credit. Only customer-initiated DreamLake GPU usage counts
  against it; jobs tagged `initiator: fortyfive` are paid from FortyFive's
  own credit (see [usage tags](#usage-tags-task-activity-initiator)). From 80%
  used, Settings → Usage & billing → plan & billing and the Evaluations pages show a notice. When the
  remaining credit is not enough to start the next job, new jobs wait — this
  can happen before 100%, because a job holds its time limit at its price —
  and they start automatically once a namespace owner buys credits. Every
  member sees the percentage used, the state and the term; only a namespace
  owner sees the amounts and can buy credits.
- **Sandbox.** Billing runs against Stripe and Metronome sandboxes: credit is
  bought with Stripe test cards and no real money moves.
- **Availability.** DreamLake GPU is enabled per namespace by the DreamLake
  team. Until runners are isolated per job (every namespace's jobs currently
  run under one service identity on a shared cluster), it stays an allowlist of
  trusted namespaces, whatever credit a namespace has. A paused namespace
  starts no new jobs; running ones finish.

### Usage tags: task, activity, initiator

Every DreamLake GPU job is tagged with what it was for, so usage can be
reported and counted against an allowance by task and activity. The tags are
fixed when the job is first considered for a GPU, before any credit is held,
and never change afterwards. The run page and `GET …/cicd/usage` show them as
`usageTags`; jobs from before tagging show `null`.

| Tag | Values | Default when the workflow does not say |
| --- | --- | --- |
| `task` | a slug such as `towel-feeding` | the namespace's default for the repository (and workflow), else the job's name without its matrix suffix (`train (1, a)` → `train`), else `other` |
| `activity` | `data-generation`, `training`, `evaluation`, `calibration`, `development`, `validation`, `other` | the same way, else `other` |
| `initiator` | `customer`, `fortyfive` | `fortyfive` when a FortyFive staff member started the job, otherwise `customer` |

`origin` says for each tag whether it was `declared` or a `default`, and for
the task also `auto` when it came from the job's name (jobs started before
this was added keep `other`). Only the GPU job has an initiator: what a job
stores or downloads, and its model calls, are always the namespace's own
usage.

**Defaults** are set by any member, per namespace, per repository, or per
repository and workflow (the workflow's name as GitHub shows it, or its file
name). For each tag the most specific default that sets it wins:

```bash
# A whole repository is towel feeding; its Train workflow is training.
curl -X PUT "$DL/namespaces/acme-robotics/cicd/usage-tags/rules" -H "authorization: Bearer $TOKEN" \
  -H 'content-type: application/json' -d '{"repository":"acme/towel-sim","task":"towel-feeding"}'
curl -X PUT "$DL/namespaces/acme-robotics/cicd/usage-tags/rules" -H "authorization: Bearer $TOKEN" \
  -H 'content-type: application/json' -d '{"repository":"acme/towel-sim","workflow":"Train","activity":"training"}'
curl "$DL/namespaces/acme-robotics/cicd/usage-tags" -H "authorization: Bearer $TOKEN"
```

**Declaring** in the workflow overrides the defaults. Set any of
`DREAMLAKE_TASK`, `DREAMLAKE_ACTIVITY` and `DREAMLAKE_INITIATOR` in the
workflow's `env:` or a job's `env:` (the job's wins). `runs-on` is unchanged.
DreamLake reads the workflow file at the job's commit, which needs the App's
Contents: read permission.

```yaml
env:
  DREAMLAKE_TASK: towel-feeding
  DREAMLAKE_ACTIVITY: data-generation
jobs:
  generate:
    runs-on: dreamlake-gpu-rtx5090
```

A value is literal text or `${{ inputs.<name> }}` (also with `|| 'fallback'`).
Inputs are known when the workflow was run from DreamLake (Run workflow or
`dl cicd dispatch`); for push and pull request events the fallback applies.

**Run as.** In **Run workflow**, a FortyFive staff member running in another
namespace chooses **Run as**: *FortyFive* (the default; paid by FortyFive) or
the namespace (charged to its credit). The choice overrides
`DREAMLAKE_INITIATOR`. Push and pull request runs and `dl cicd dispatch` have
no such choice (`dl cicd dispatch` has no Run as flag; the API's `runAs` field
on `POST …/cicd/dispatches` is the same choice) and use
`DREAMLAKE_INITIATOR: customer` instead, for example from an input:

```yaml
on:
  workflow_dispatch:
    inputs:
      initiator: { type: choice, options: [fortyfive, customer], default: fortyfive }
env:
  DREAMLAKE_INITIATOR: ${{ inputs.initiator }}
```

`fortyfive` is accepted only on a job FortyFive started, so a customer
workflow cannot move its own usage off the allowance.

**Who pays.** A job tagged `initiator: fortyfive` is paid from FortyFive's
credit (the staff namespace), not the namespace it runs in, so it never
counts against that namespace's allowance and still starts when its credit
is used up. Every other job, including untagged ones, is paid by its own
namespace. The payer is fixed when the job is admitted and never changes.
**FortyFive staff running a job for a customer choose Run as the namespace**
in Run workflow, or declare `DREAMLAKE_INITIATOR: customer` for push, pull
request and `dl cicd dispatch` runs: without either, a job a staff member
started defaults to `fortyfive` and is not charged to the customer. A value that is not
valid never fails the job: the default applies and the run records why
(`usageTagNotes`).

**Who started a job.** The GitHub user who triggered it, when the staff
namespace's owners linked that login to a staff member (`PUT
…/cicd/usage-tags/github-users/:login` in the staff namespace); otherwise the
DreamLake user who ran it with Run workflow; otherwise nobody known, and the
job's namespace decides.

## Check where a namespace stands

`dl cicd status` (or `GET /namespaces/:ns/cicd/onboarding`) reports every
step above, whether it is done, and the next one with the page, CLI command
and API call that does it. It is the same for people and agents: an agent can
take a namespace from nothing to running jobs by repeating it and doing
`next`. On DreamLake GPU the last step is **Set up billing and add credit**,
with the credit available. Only these need a person: installing the GitHub App
(in a browser), enabling DreamLake GPU (the DreamLake team), setting up billing
and buying credit (a namespace owner), enrolling a login node (a terminal
with SSH to it; an agent with such a shell can run the command) and binding
its service account (a namespace owner; DreamLake's built-in agent cannot).
`alsoNeeded` lists person-only steps that can happen alongside `next`.
`route` is the path being followed (DreamLake GPU once it is enabled or
nothing else has started, otherwise your own machines); `readyVia` says which
one is ready.

```bash
dl cicd status my-team          # ready / next step
dl cicd status my-team --json   # every step, with ui, cli and api hints
```

## Write the workflow (developers)

An evaluation needs no step to save its results. The DreamLake machine finds them
by itself.

First, [trust the repository](#trust-a-github-repository) for the bundle and one
Dash project. Then save this as `.github/workflows/evaluate.yml`:

```yaml
name: evaluate
on: workflow_dispatch
permissions:
  contents: read
  id-token: write # for dl login --github
jobs:
  evaluate:
    runs-on: dreamlake-gpu-rtx5090 # or a pool's label
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: 22
      - name: Install
        run: |
          uv venv --python 3.12 "$RUNNER_TEMP/python"
          uv pip install --python "$RUNNER_TEMP/python" mujoco 'vuer-lab[eval,dash]'
          npm install --prefix "$RUNNER_TEMP/dl" @dreamlake/dreamlake-cli
          echo "$RUNNER_TEMP/python/bin" >> "$GITHUB_PATH"
          echo "$RUNNER_TEMP/dl/node_modules/.bin" >> "$GITHUB_PATH"
      - run: dl login --github my-team
      - run: dl bundle pull my-team/robot-tasks -o tasks
      - run: vuer-lab --bundle tasks --task cube-lift evaluate policy.py
```

What happens without any option:

- **Dash, during the run.** When the job may write to exactly one Dash project,
  `dl login --github` names it in `DREAMLAKE_DASH`. `vuer-lab evaluate` then writes
  each start there as its own run. With several projects, choose one with `--dash`.
- **Evaluations, at the end.** `vuer-lab evaluate` writes its results to
  `outputs/<task>`. After the job, the machine keeps that folder in the evidence
  Source.
- **Links.** Each start in Evaluations opens its Dash run. Each Dash run stores the
  address of the DreamLake run, and the repository, commit and GitHub run.

The machine looks in the job's checkout folder for every folder with a `cicd.json`
report, which `vuer-lab` and `dreamlake-eval` write, and keeps the whole folder. It
ignores reports that are in git, and symbolic links. It leaves out files over the
[limits](#declare-evidence) and file names with spaces or other special characters.
It does this only when the job itself declared nothing. For any other result, such as
a JUnit file, see [Declare evidence](#declare-evidence).

**Other examples.** [dreamlake-ai/cict-template](https://github.com/dreamlake-ai/cict-template)
has a GPU check (PyTorch), a MuJoCo control task with a rendered video, and headless
Isaac Sim. For a new project choose **Use this template** on GitHub and create the
repository **private**. Its README covers headless rendering, large installs and
system libraries on these machines.

The job's exit code decides the GitHub check. A suite usually exits `0` when
every check passed, `1` when a check failed and `2` when it could not run, and
writes its results in every case.

### Environment on the runner

| Variable | Meaning |
| --- | --- |
| `DREAMLAKE_RUN_DIR` | Absolute directory for this run's evidence. It outlives the runner. |
| `DREAMLAKE_RESULTS_PATH` | `$DREAMLAKE_RUN_DIR/results.json`, the evidence manifest. |
| `DREAMLAKE_METRICS_PATH` | `$DREAMLAKE_RUN_DIR/metrics.json`, optional headline metrics. |
| `DREAMLAKE_CACHE_DIR` | Persistent cache on the cluster, kept between runs (per namespace on DreamLake GPU). |
| `DREAMLAKE_NODE_CACHE_DIR` | Cache on the node's own disk, kept between runs on that node, per namespace: large installs and models. Removed when the node runs short of disk and no job is using it. |
| `DREAMLAKE_RUN_URL` | This run's page in DreamLake, for links in the step summary. It opens the run of the job the runner took. |
| `DREAMLAKE_DASH` | The Dash project for evaluations. `dl login --github` sets it when the job may write to exactly one. |
| Pool `env` | Whatever the pool sets, such as asset cache paths. |

Set by default, unless the pool or your workflow sets them first:

| Variable | Default |
| --- | --- |
| `UV_CACHE_DIR`, `UV_PYTHON_INSTALL_DIR`, `PIP_CACHE_DIR` | under `DREAMLAKE_CACHE_DIR` |
| `HF_HOME`, `TORCH_HOME` | under `DREAMLAKE_NODE_CACHE_DIR` |
| `MUJOCO_GL`, `PYOPENGL_PLATFORM` | `egl`: nodes have no display |
| `PATH` | includes `uv` (a checksum-verified release) |

So `uv`, `pip`, Hugging Face and PyTorch downloads are paid once and reused
by later runs without any setup in the workflow.

### Run the job in a container image

Name an image with GitHub's own `container:` syntax. The machine starts it with the
GPU and runs every step in it:

```yaml
jobs:
  evaluate:
    runs-on: dreamlake-my-gpu # your machine's label
    permissions:
      contents: read
      packages: read # for a private image on ghcr.io
    container: ghcr.io/my-org/robot-sim:1.4
    steps:
      - uses: actions/checkout@v4
      - run: python evaluate.py
```

An image on ghcr.io is read with the job's own GitHub token. For another private
registry, set `container.credentials` from repository secrets. Your checkout, the
caches, `DREAMLAKE_RUN_DIR` and the variables above work as they do without a
container, and results are found the same way.

A machine without usable Docker runs the image with Apptainer, which must be installed
on its nodes. Then these limits apply:

- **No root.** Steps run as the machine's user, so `apt-get install` fails. Put
  packages in the image. `pip install` and `npm install` work.
- **What the image must have.** A shell (`sh`), `git` for a full checkout, and
  `libegl1` for headless rendering. The `uv` that DreamLake adds to `PATH` is not in
  the container.
- **The first use on a node is slow.** The image is downloaded and converted: about
  half a minute for `python:3.12`, about three minutes for a 4 GB PyTorch image. Later
  jobs on that node start it in seconds.
- **Images kept.** Up to 100 GB in the node cache, the least recently used removed
  first. DreamLake GPU has one node cache for each namespace; pools that run as the same
  cluster account share one.
- **Free disk.** Older images also go when less than 40 GB would stay free on the node.
  An image that a running job uses stays. A job is refused only when less than 10 GB
  would stay free while its image is prepared, which takes about four times the download
  size. If images of several jobs do not fit together, the later job waits.
- **Access is checked for every job**, also when the image is already on the node, so
  the registry must be reachable.
- **Not available:** `services:`, `container.ports`, `uses: docker://…`, actions built
  from a Dockerfile, and `container.options` other than `--gpus`, `--shm-size` and
  `--ipc`. A port that a step opens is reachable on the machine without `ports`.
- **`container.volumes`** may name only the job's own folders: its checkout, run folder
  and caches. A pool's owner allows more in the pool's `env`, as
  `DREAMLAKE_CONTAINER_MOUNTS: /data:/models`.
- **Not a security boundary.** A container does not protect the machine or other jobs
  from the code in it. Use images you trust.

A pool's `env` can also change two of these numbers: `DREAMLAKE_IMAGE_CACHE_GB` (100) and
`DREAMLAKE_NODE_CACHE_MIN_FREE_GB` (40).

## Declare evidence

A program that writes no `cicd.json` report must say which files to keep.
Copy them to `$DREAMLAKE_RUN_DIR`. Then write the list of files, as the last thing,
to `$DREAMLAKE_RESULTS_PATH`:

```yaml
- name: Keep outputs/
  if: always()
  run: |
    cp -r outputs/. "$DREAMLAKE_RUN_DIR"
    cd "$DREAMLAKE_RUN_DIR"
    python3 -c 'import json, os, pathlib
    files = [str(p) for p in pathlib.Path(".").rglob("*") if p.is_file()]
    open(os.environ["DREAMLAKE_RESULTS_PATH"], "w").write(json.dumps(files))'
```

Only the files in this list are kept, and the machine then does not look for others.
The list looks like this:

```json
[".dreamrc", "metrics.json", "render.png", "replays/walk_01/episode.json", "replays/walk_01/frames.parquet"]
```

- `results.json` is a JSON array of paths relative to `$DREAMLAKE_RUN_DIR`.
  No absolute paths, `..` segments or empty segments; dotfiles such as
  `.dreamrc` are allowed. At most 1024 files, each at most 2 GiB.
- `metrics.json` (optional) is an array of points,
  `[{"step": 0, "values": {"pass_rate": 1.0}}]`: at most 128 points of at most
  16 finite numbers each.
- Any other file is yours: logs your job writes, renders, checkpoints, a
  suite result in whatever format you use. The run page lists them and opens
  each one beside the run.
- `.dreamrc` makes the run folder open as a visualization in the Source viewer,
  for example a MuJoCo replay with a timeline and line charts. A `.dreamrc`
  in a run sub-folder applies to that folder.

Each run's files land at
`<prefix or ci>/<owner>/<repo>/<YYYY-MM-DD>/<HHMMSS>_<job>_<sha7>_<jobId>/`
in the evidence Source, so people browsing the Source find runs by repository
and date. The folder is named after the job that ran. Jobs with the same
`runs-on` label, such as a matrix or jobs of two commits, can each run on the
runner DreamLake started for another of them; the folder, `DREAMLAKE_RUN_URL`
and the job's `DreamLake CI/CD` check still follow the job, and the check names
the runner that ran it. If a job ends on another job's runner before its own
runner has started (it waited for a GPU slot or to retry its start), that
runner still starts when a job with the same repository and labels is left
without one, usually the job whose runner was taken, so no job stays queued;
otherwise it does not start.

## See results

Evaluations shows every job the same way, whatever it runs: how it ended, how long
it took, where it ran, what it cost on DreamLake GPU and the files it kept.
Your job's own steps decide pass or fail.

- **GitHub:** a `DreamLake CI/CD` check on the commit. A DreamLake GPU job
  that has to wait shows it at once as queued, with why (`Waiting on
  DreamLake: remaining credit is not enough to start the next job`, waiting
  for a GPU slot, …) and what lets it
  start. The check moves to in progress when the runner starts and completes
  with how the job ended (`Passed on DreamLake · 4m`), where it ran, where its
  evidence is and, on DreamLake GPU, what it cost (rewritten with the final
  charge once Slurm has reported). Its Details link opens the run in
  DreamLake. The job log and step summary are there too; `DREAMLAKE_RUN_URL`
  holds the run's DreamLake link for the summary.
- **Evaluations page** (`/<namespace>/evaluation`): workflow runs grouped from tracked
  DreamLake jobs. Open a run to see the exact GitHub attempt's job checklist,
  including hosted and skipped jobs. Select a job to unfold its steps and GitHub
  log beside the checklist; DreamLake jobs also show runner details, cost and
  evidence. These are job/step outcomes, not individual test-case results.
- **Workflow definition:** the Workflow view groups the read-only YAML with a
  structured view of job dependencies, runner labels, matrix configuration and
  steps. The source is fetched from the run's immutable head commit, never the
  current branch tip. Missing files or Contents permission are shown explicitly;
  a failed YAML read does not hide the job checklist. Expressions are displayed,
  not evaluated. **Setup** connects GitHub and manages runner pools.
- **Run page, GitHub side:** the job's steps with the one that failed, and
  the end of its GitHub log (read from GitHub when you open it, never stored
  by DreamLake; GitHub masks secrets in it), so a failure can be read without
  leaving DreamLake. **Cancel** stops the run's whole GitHub workflow run
  (GitHub cancels every job in it, including jobs waiting in DreamLake's
  queue); any member can use it.
- **Source:** the run folder, with replays and charts from its `.dreamrc`.
- **CLI and SDKs:** `dl cicd runs list my-team` and
  `dl cicd runs show my-team/<run-id>`.

## Run a workflow from DreamLake

**Run workflow** on the Evaluations page starts a repository's workflow without a
push or a pull request: pick the repository, the workflow file and the branch,
optionally add inputs, and confirm. It is GitHub's own `workflow_dispatch`,
sent through your bound App installation, so the workflow must declare
`workflow_dispatch:` (and every input you send). Its DreamLake jobs then run,
queue and are billed like any other. Before you confirm, the dialog lists the
workflow's jobs and the DreamLake GPU machine each runs on, with the most each
job holds from the credit while it runs; when `runs-on` comes from an input
(`runs-on: ${{ inputs.machine }}`), it follows the machine chosen in the form.

- Any member of the namespace can do this. They can run any branch of any repository
  the installation reaches, with that repository's secrets, so select repositories
  in the App with that in mind.
- GitHub shows the run as started by the DreamLake App; the Evaluations page shows
  who asked for it in DreamLake.
- A FortyFive staff member in another namespace also chooses **Run as**:
  *FortyFive* (default, paid by FortyFive) or the namespace (charged to its
  credit); see [usage tags](#usage-tags-task-activity-initiator).
- The form shows the inputs the workflow declares under
  `workflow_dispatch.inputs` in the chosen branch's file, with their
  descriptions, defaults and choices, and says when that version of the
  workflow cannot be run by hand. Reading the file needs the App's
  **Contents: read** permission; an installation that has not granted it gets
  free-form `name = value` inputs instead (GitHub refuses names the workflow
  does not declare, and the page shows why). Inputs are sent as text. Never use
  `${{ inputs.… }}` inside `run:`; pass inputs through `env:` and quote them.
- Only private repositories can run DreamLake jobs (unless the server allows
  public ones). At most 10 runs a minute per namespace.
- When GitHub's answer is lost, the run is marked *outcome unknown*: check the
  repository's Actions page before running it again.
- Branches are listed when the App has Contents: read; otherwise type the
  branch name. A GitHub owner grants a new App permission on the
  installation's settings page (GitHub asks them to review it).

CLI: `dl cicd dispatch my-team --repo acme/sim --workflow cicd.yml --ref main
--input sim_seconds=120`. It has no Run as flag: to charge a staff-started run to
the namespace, the workflow declares `DREAMLAKE_INITIATOR: customer`.

## Trust a GitHub repository

A trusted repository can use DreamLake from GitHub Actions without a stored key.
GitHub proves which repository and branch a job runs from. DreamLake checks that
proof and gives the job a token that works for a short time. The job can run on
any runner, not only on DreamLake machines.

Any member of the namespace can do this with their own login. The trust acts as that
person and never gets more than their rights. An API token cannot create a trust.

**1. Trust the repository, once.** Say what its jobs may use:

```bash
dl cicd github trust my-team --repo my-org/robot-evals \
  --branch main --workflow evaluate.yml \
  --bundle my-team/pick-and-place --dash my-team/evals
```

| Option | Meaning |
| --- | --- |
| `--branch` | The exact name of a branch that may log in; patterns do not work. The default is the repository's default branch. |
| `--workflow` | The file name of a workflow that may log in: the one GitHub starts, not a reusable one it calls. Without it, every workflow on those branches can. |
| `--bundle` | A bundle the job may read, with the bundles it needs |
| `--dash`, `--dash-read` | A Dash project the job may read and write, or only read |
| `--max-minutes` | How long the job's token works: 5 to 360 minutes, 60 by default. Make it longer than the job. |

All options except `--max-minutes` can be repeated. A trust always
has [limited access](https://docs.dreamlake.ai/api-tokens#limited-or-full-access); full access is refused.

**2. Log in inside the job.** The job needs `id-token: write`. This is a complete
workflow for a GitHub-hosted runner. On a DreamLake machine, use the
[shorter one](#write-the-workflow-developers).

```yaml
name: Evaluate
on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  id-token: write # lets the job ask GitHub for its proof

jobs:
  evaluate:
    runs-on: ubuntu-latest
    timeout-minutes: 45
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      - name: Install
        run: |
          curl -fsSL https://dl.dreamlake.ai/install.sh | bash
          echo "$HOME/.local/bin" >> "$GITHUB_PATH"
          pip install 'vuer-lab[eval,dash]'
      - name: Log in to DreamLake
        run: dl login --github my-team
      - name: Get the task
        run: dl bundle pull my-team/pick-and-place -o task
      - name: Evaluate the policy
        run: >
          vuer-lab --bundle task --task pick-and-place
          evaluate policy.py --episodes 20 --out runs/1
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: evaluation
          path: runs/1
```

`dl login --github` hides the token in the log and sets `DREAMLAKE_API_KEY`, and
`DREAMLAKE_DASH` for a single Dash project, for the later steps of the same job. `dl` and Python then work without more setup. It
writes no login file. Each job must log in for itself.

**3. List or remove trusts.** Removing one also revokes the tokens it gave out:

```bash
dl cicd github trusts my-team
dl cicd github untrust my-team/<trust-id>
```

| SDK | Calls |
| --- | --- |
| TypeScript | `dl.cicd('my-team').trusts.create`, `.list` and `.remove` |
| Python | `client.cicd.trusts('my-team').create('my-org/robot-evals', dash=['my-team/evals'])`, `.list()` and `.remove(trust_id)` |

What DreamLake accepts:

- **Events:** `push`, `workflow_dispatch` and `schedule`, on a trusted branch. Tags
  are refused. `pull_request`, `pull_request_target`, `workflow_run` and
  `issue_comment` are refused too, because they can run or be started by code from
  people you do not trust. Run checks that need no DreamLake login on pull requests.
- **Identity:** the repository's and owner's permanent GitHub IDs. If a repository
  is deleted and another takes its name, the new one is not trusted.
- **Rights:** the job acts as the person who created the trust, only for the listed
  resources, and never beyond that person's current rights. If they lose access, so
  do the jobs.

Anyone who can push to a trusted branch can use what the trust allows. Protect the
branch.

| What you see | What to do |
| --- | --- |
| `dl login --github` says that `id-token: write` is missing | Add it under `permissions`. When you list permissions, also keep `contents: read` for the checkout. |
| The namespace does not trust this job (`401 github_not_trusted`) | The message shows the job's repository, branch, event and workflow. Compare them with `dl cicd github trusts`. DreamLake does not say which one differs. |
| `403 token_scope` | The trust does not list this bundle or project. Remove the trust and create it again with the right list. |
| Later steps stop with `401` | The token ended. Create the trust with a larger `--max-minutes`. |
| `409 repository_not_visible` when you create the trust | DreamLake cannot see the private repository. [Connect GitHub](#set-up-once) and select it. |

## Report metrics

Two ways are supported by design:

1. **Write files, DreamLake copies them**: an evaluation report is found by itself.
   [Declare](#declare-evidence) `metrics.json` and any other files. The job needs
   no DreamLake login for this.
2. **Log to Dash while the job runs**: [trust the repository](#trust-a-github-repository)
   for the Dash project and log in with `dl login --github`. Charts then update
   during the run.

## Limits and safety

- Only private repositories are routed unless the server explicitly allows
  public ones. A pull request's code runs on your machines, so route only
  repositories whose contributors you trust.
- Runners currently run as the provider association's Unix user, the same user
  as the cluster's Nymph daemon, so repository code can read that machine
  identity. Use pools only for trusted repositories until runners are isolated.
- Slurm allocations for a pool run with its creator's identity, until
  service-account grants replace this.
- DreamLake GPU runs every namespace's jobs on a shared cluster under one
  service identity. Until runners are isolated per job, it is enabled only for
  trusted namespaces.
- Only Slurm pools and DreamLake GPU start runners. Runner nodes are x86_64 Linux.

## Troubleshooting

| What you see | What it means |
| --- | --- |
| The job waits in GitHub for a runner | Check the run's routing with `dl cicd runs list`. |
| `403 installation_not_managed` when you connect GitHub | Your GitHub user is not an admin of every selected repository. Ask an owner of the GitHub organization to connect it, or select fewer repositories. |
| `403 access_rule` | An [access rule](https://docs.dreamlake.ai/workspaces/access-rules) of the organization does not let you change or run CI/CD here. The message says which team may. |
| `409 repository_not_visible` | Access rules name repositories here, and DreamLake cannot see this one. Check the name, or add the repository to the DreamLake GitHub App. |
| Routing `unbound` | The App installation is not bound to a namespace. Run `dl cicd github connect`. |
| Routing `unmatched` | No pool or DreamLake GPU label covers every `runs-on` label. Check the machine catalog and `dl cicd pools list`. |
| Waiting for a GPU | The namespace or the machine type is at its limit; the job starts when a slot frees. |
| Waiting for re-authorization | The person who authorized result writes can no longer edit the Source. A member who can edit it chooses **Re-authorize** in Setup (or runs `dl cicd platform source`); waiting jobs then start. |
| Waiting: remaining credit is not enough to start the next job | The remaining credit cannot cover what the job holds while it runs (its time limit at its price); this can happen before the allowance shows 100%. A namespace owner buys credits in Settings → Usage & billing → plan & billing; waiting jobs start automatically once the purchase is credited. After 24 hours of waiting GitHub cancels the job; re-run it. |
| Waiting: FortyFive credit | A FortyFive-initiated job is paid by FortyFive, whose credit cannot cover it right now. FortyFive adds credit; nothing is needed from the namespace. |
| Waiting: a namespace budget is used up | The job would go over a budget in Settings → Usage & billing → plan & billing → Budgets. A namespace owner raises it; the job then starts. |
| Waiting: billing not set up | The namespace has no billing account. A namespace owner sets it up and buys credit in Settings → Usage & billing → plan & billing. |
| Waiting: billing unavailable | DreamLake could not reach Metronome to check the credit; the job starts once it can. |
| Waiting: machine type has no price | The DreamLake team has not priced that machine type yet. |
| Not started: DreamLake GPU not enabled | Ask the DreamLake team to enable it for the namespace. |
| Not started: DreamLake GPU not set up | Open Setup and choose **Start using**. |
| Not started: DreamLake GPU paused | New jobs are paused for the namespace; contact the DreamLake team. |
| Routing `rejected` | A public repository or an inactive installation. |
| Waiting: the runner did not start; retrying | Starting the runner failed on something that passes (the cluster connection, GitHub, a busy provider), so DreamLake tries again on its own: up to six attempts over about 40 minutes. `dl cicd runs show` gives the runner `waiting` with the error code; the check says when the next attempt is. |
| Runner `failed` | The runner could not be started: refused at once (access or setup), or after six failed attempts. The DreamLake check fails with the error code, and `dl cicd runs show` gives it too. GitHub keeps the job queued, so cancel the workflow run and re-run its failed jobs. |
| `Executing the custom container implementation failed. Please contact your self hosted runner administrator.` | GitHub adds this line to every failed step in a [container](#run-the-job-in-a-container-image), also when only your command failed. The reason is in the lines above it. |
| `… does not exist, or this job may not pull it` | The image name is wrong, or the job has no access. On ghcr.io give the job `permissions: packages: read` and give the repository access to the package; elsewhere set `container.credentials`. |
| No evidence | The job wrote no `cicd.json` report in its checkout folder, and [declared no files](#declare-evidence). |
| Evidence `failed` | The manifest was missing, unreadable or listed an invalid path. |
| Evidence `pending` for long | The runner may still be flushing files, or the cluster connection blipped. DreamLake persists up to five attempts and resumes interrupted evidence collection after a server restart. |

## API

Where the table says member, an [access rule](https://docs.dreamlake.ai/workspaces/access-rules) for
`cicd.change` or `cicd.run` can limit it. The machines of CI/CD do not need `machines.launch`.

| Method | Path | Permission |
| --- | --- | --- |
| POST | `/namespaces/:ns/github/installations/start` | member |
| GET | `/namespaces/:ns/github/installations` | read |
| GET / POST | `/namespaces/:ns/github/runner-pools` | read / member |
| PATCH / DELETE | `/namespaces/:ns/github/runner-pools/:poolId` | member (DELETE answers `409 runner_pool_busy` while jobs still need it) |
| GET | `/namespaces/:ns/github/runner-targets` | read: Slurm providers and whether a pool can start runners on each |
| GET / POST | `/namespaces/:ns/cicd/github/trusts` | your own login: read, to list trusted repositories; member, to trust one (`repository`, `branches`, `workflows`, `access`, `maxMinutes`) |
| DELETE | `/namespaces/:ns/cicd/github/trusts/:trustId` | your own login, member: remove a trust and revoke its tokens |
| POST | `/auth/github-actions` | a GitHub Actions identity token for the audience `dreamlake:<namespace>`, as the bearer, and the body `{namespace}`. Returns `{token, expiresAt, record}`. `dl login --github` calls it. |
| GET | `/namespaces/:ns/cicd/onboarding` | read: every setup step, done or not, and the next one with UI, CLI and API hints |
| GET | `/namespaces/:ns/cicd/platform` | read: DreamLake GPU catalog, access, occupancy, month GPU time |
| POST | `/namespaces/:ns/cicd/platform/activate` | member: start using DreamLake GPU |
| PATCH | `/namespaces/:ns/cicd/platform` | member: change the evidence Source, or re-authorize with the same one (the caller becomes the authorizer) |
| GET | `/namespaces/:ns/cicd/usage?month=YYYY-MM&sender=&limit=` | read: totals, by repository and workflow, by the GitHub user who triggered each job, and the jobs (newest first); each with `gpuSeconds` (used), `billedGpuSeconds` (with the 60-second minimum) and `credits` (for the billed time, not charged), and per job `source` (`github` estimate or `slurm`) |
| GET | `/namespaces/:ns/billing/allowance` | read: the usage allowance — `state` (`ok`, `warning` from 80%, `exhausted` when the remaining credit cannot start the next job, `ended`), `usedPercent`, term, `threshold80At`, `waitingForCredit`; `amounts` (dollars and credits) only for a namespace owner. May write the 80% threshold record (once per allowance) if it is missing, so do not cache it as a pure read |
| GET | `/namespaces/:ns/cicd/usage-tags` | read: usage tag defaults (and, in the staff namespace, linked GitHub logins) |
| PUT / DELETE | `/namespaces/:ns/cicd/usage-tags/rules` | member: set (`repository`, `workflow`, `task`, `activity`) or remove (`?repository=&workflow=`) a default |
| PUT / DELETE | `/namespaces/:ns/cicd/usage-tags/github-users/:login` | owner of the staff namespace: link a GitHub login to a staff member (`userId` or `email`), or remove the link |
| GET | `/namespaces/:ns/github/jobs?limit=` | read |
| GET | `/namespaces/:ns/cicd/runs?limit=` | read |
| GET | `/namespaces/:ns/cicd/runs/:run` | read |
| GET | `/namespaces/:ns/cicd/runs/:run/log?lines=` | read: the job's GitHub steps (`failedStep`) and the last lines of its GitHub log (1–1000, default 300), read from GitHub on demand; `available: false` until the job finishes |
| GET | `/namespaces/:ns/cicd/runs/:run/workflow` | read: exact run attempt, GitHub jobs and steps including hosted/skipped jobs, and YAML/structured definition at the run commit; `totalJobs`/`truncated` expose the 1,000-job retrieval bound; source is read on demand and not stored |
| GET | `/namespaces/:ns/cicd/runs/:run/jobs/:jobId/log` | read: bounded GitHub log for a job whose membership in this exact namespace-authorized workflow attempt is verified; unavailable jobs return 404 |
| POST | `/namespaces/:ns/cicd/runs/:run/cancel` | member: cancel the run's GitHub workflow run (every job in it); `already: true` when it had finished |
| GET | `/namespaces/:ns/cicd/runs/:run/comparison` | removed: always `410 comparison_removed` |
| GET | `/namespaces/:ns/cicd/runners/:runner/page` | public (`DREAMLAKE_RUN_URL`): redirects to the run of the job the runner took, or to the namespace's Evaluations page |
| GET | `/namespaces/:ns/cicd/dispatch/repositories?installationId=` | `lakeshore:read`: repositories the installation reaches, for Run workflow. `id` is GitHub's number for the repository, which access rules use |
| GET | `/namespaces/:ns/cicd/dispatch/workflows?installationId=&repository=` | `lakeshore:read`: the repository's active workflow files |
| GET | `/namespaces/:ns/cicd/dispatch/branches?installationId=&repository=` | `lakeshore:read`: branches, default first (`null` when the App may not list them) |
| GET | `/namespaces/:ns/cicd/dispatch/inputs?installationId=&repository=&workflow=&ref=` | `lakeshore:read`: whether the workflow at that ref can be run by hand and its declared inputs; `inputs: null` with a `reason` when the file cannot be read (`contents_permission_required`, `workflow_not_found`, `workflow_unreadable`); `jobs` gives each job's `runs-on` label sets (a literal matrix expands; `null` when an expression decides; `input`/`fallback` when a workflow_dispatch input decides, with its options as the sets) |
| POST | `/namespaces/:ns/cicd/dispatches` | member: run a workflow (`installationId`, `repository`, `workflow`, `ref`, `inputs`, `requestId`, and for staff outside the staff namespace `runAs`: `fortyfive` or `customer`); a retry with the same `requestId` returns the first answer |
| GET | `/namespaces/:ns/cicd/dispatches?limit=` | `lakeshore:read`: workflows run from DreamLake and what came of each |
| GET / POST | `/namespaces/:ns/github/registry-triggers` | `lakeshore:read` / member: registry push triggers |
| DELETE | `/namespaces/:ns/github/registry-triggers/:triggerId` | member |
| GET | `/namespaces/:ns/github/registry-evaluations?limit=` | `lakeshore:read`: registry-triggered runs; the ECR secret and reconcile routes are in [Run a suite when an image is pushed](https://docs.dreamlake.ai/lakeshore/cicd/registry-triggers#api) |

The built-in agent can call most of these through its resource API tools. Creating or
deleting a pool is a control operation. Completing a GitHub binding is not
available to the agent: it needs the user's browser on GitHub, so the agent
hands the user the install link.

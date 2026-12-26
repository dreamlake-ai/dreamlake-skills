# CI/CD with GitHub Actions

Let a repository's GitHub Actions jobs run on DreamLake machines, then read
what each run did. Authenticate and select the intended environment first (the
`setup` action of `dreamlake-cli`). How the flow works, the workflow and
evidence contract and every limit are in the
[product guide](../reference/docs-lakeshore-cicd.md); commands and flags are in
the [CLI reference](../reference/cli-cicd.md). These commands need CLI
0.213.0 or later; check `dl cicd --help`
before using them. A `github_runners_disabled`
answer means the server has the integration off: stop and report that; there
is no other route.

## Set up end to end (start here)

`dl cicd status NS --json` reports every setup step (GitHub, DreamLake GPU,
and the six own-machine steps), whether each is `done`, and `next`: the first
open step with `how.cli`, `how.api`, `how.ui` and, when a person must act,
`how.human`. To set a namespace up, repeat:

1. Run `dl cicd status NS --json`. If `ready` is true, hand the developer the
   `workflow` line and stop: it names every usable `runs-on` label (ask which
   fits the job, or match the spec in `platform show`) and how to
   [keep the results](#keep-the-results). The job's own steps decide whether it
   passes. `route` is the path being followed
   (DreamLake GPU once enabled or when nothing else has started); `readyVia`
   says which one is ready.
2. Do `next`: run its `how.cli` after filling every `<placeholder>` from the
   user or from earlier output. When `how.human` is set, do the part you can
   (for GitHub, create the install link: `github connect` is a write, it
   starts a 15-minute binding) and give the user exactly what they must do;
   then wait for them and run status again. Tell the user about every
   `alsoNeeded` step at the same time: those are person-only steps (such as
   asking the DreamLake team for DreamLake GPU) that can happen in parallel.
3. Run status again and confirm the step is now `done` before moving on. If it
   is not, read its `detail`; do not repeat the same command in a loop.

What only a person can do: install the GitHub App in a browser; ask the
DreamLake team to enable DreamLake GPU; enroll a cluster login node (needs an
SSH-capable terminal; you may run it if you have one and the user agrees);
bind the machine's service account (a namespace owner; a CLI session signed in
as that owner can run the two commands after they confirm, DreamLake's
built-in agent cannot). Everything else has a command. Confirm before any step that grants access or spends shared GPUs.

There are two kinds of machines. Ask which the user wants if it is not clear:
**DreamLake GPU** (machines DreamLake provides, chosen by label, nothing to
register) or **their own machines** (a runner pool on a Slurm cluster their
namespace registered).

## Connect GitHub

Any member of the namespace can do this and the steps below. If the answer is
`403 access_rule` or `409 repository_not_visible`, use the `access-rules` action of
`dreamlake-cli`. On GitHub, the user must
be an admin of every repository they select (`403 installation_not_managed` if not).

1. `dl cicd github installations NS`. If the repository's organization or
   account is not bound, run `dl cicd github connect NS` and give the user the
   printed link. The user opens it in their own browser, signed in to
   DreamLake as the same user, within 15 minutes, installs the App and selects
   the repository. You cannot complete this step for them. Re-run
   `installations` to confirm the binding.
2. An installation belongs to one namespace. If the user wants a GitHub
   account that is already bound elsewhere, say so; do not suggest
   uninstalling it without their explicit decision.

## Use DreamLake GPU

1. `dl cicd platform show NS`.
   - *Not offered on this server* (`available: false`): DreamLake GPU is off
     for the whole server, not just this namespace. Report it; nothing the
     user runs changes that.
   - *Not enabled*: tell the user the DreamLake team enables it per namespace;
     there is nothing to run.
   - *Enabled, not started*: `dl cicd platform start NS` (or `--source ID` for
     an existing Source). It makes the
     caller the person who authorizes evidence writes; confirm that with the
     user first.
   - *Paused*: report it; new jobs will not start.
2. Give the developer a label from the catalog in `show` (for example
   `runs-on: dreamlake-gpu-rtx5090`) and point them to
   [Write the workflow](../reference/docs-lakeshore-cicd.md#write-the-workflow-developers)
   and [Declare evidence](../reference/docs-lakeshore-cicd.md#declare-evidence).
3. `dl cicd usage NS` reports the month's GPU time by who triggered each job
   and by workflow; `--jobs [--sender LOGIN]` lists the jobs. Tag GPU jobs with
   `DREAMLAKE_TASK`. Whole-namespace usage and cost (tokens, storage,
   transfer) is on `https://dreamlake.ai/<ns>/settings/billing`, not in the CLI.
4. If `platform show` says the authorizer can no longer write, jobs wait in
   the queue. A member who can edit the Source re-authorizes with `dl cicd platform source NS
   --source <current Source>`; say who can do it rather than retrying.

## Use their own machines

Only Slurm clusters are supported. The six steps, in order (`dl cicd status`
shows which are done): enroll the login node (`hosts` action), bind its
service account (`dl service-accounts create` and `bind`, a namespace owner),
register a Slurm provider, associate the login node with it, set its launch
layer (all three in the `machines` action, which has the `provider.json`,
`association.json` and layer formats), create a runner pool (below). The
launch layer can be set at registration (`providers register --launch
layer.json`); later changes take `--revision` from `dl providers show
NS/ID --json`. A pool also needs an evidence Source the user can edit: pick or
create it first (the `sources` action of `dreamlake-cli`).
Check the cluster's real nodes (`sinfo -o '%P %G %c %m'` on the login node)
before writing a launch layer: ask only for resources one node has.

1. `dl cicd pools targets NS` lists the Slurm providers and whether a pool can
   start runners on each. If none is usable, the reason says what is missing
   (no bound host, no launch layer); that is the provider setup in the
   `machines` action, not something to work around here. `evidenceReady:
   false` means the host has no service account, so runs could not save
   evidence: bind one first.
2. Pick or create the evidence Source (the `sources` action of
   `dreamlake-cli`) and keep its ID.
3. `dl cicd pools list NS`. Reuse a pool whose label fits; otherwise create one
   with `dl cicd pools create NS --name ... --provider ... --evidence-source ...`.
   Put only machine facts in `--env` (cache or asset paths); never secrets.
4. To change a pool, use `dl cicd pools update NS/POOL_ID`; tell the user it
   applies to the next job. Deleting (`dl cicd pools delete NS/POOL_ID`) stops
   new runners for its labels: confirm first. `runner_pool_busy` means jobs
   still need it; wait for them, do not retry in a loop.
5. Hand the developer `runs-on: <pool label>` and the same two guide sections.

## Keep the results

An evaluation on a DreamLake machine needs no step for this, and no `--out` or
`--dash`:

```yaml
- run: dl login --github NS
- run: dl bundle pull NS/BUNDLE -o tasks
- run: vuer-lab --bundle tasks --task TASK evaluate policy.py
```

- Each start is written to Dash while the job runs, if the trust lists exactly one
  Dash project to write to. With several, add `--dash NS/PROJECT`.
- After the job, the machine keeps every folder with a `cicd.json` report. Evaluations and Dash link each start to each other.
- Any other program, such as pytest with a JUnit file, must list its files itself, in `$DREAMLAKE_RESULTS_PATH`. Follow
  [Declare evidence](../reference/docs-lakeshore-cicd.md#declare-evidence). The
  machine then keeps only that list, so do not add one to an evaluation.

## Log in from GitHub Actions

Use this when a job must read a bundle or write to Dash, on any runner. The
repository stores no key. Prefer it to an API token. The facts and a complete
workflow file are in
[Trust a GitHub repository](../reference/docs-lakeshore-cicd.md#trust-a-github-repository).

1. Check `dl cicd github trust --help`. If it is missing, upgrade `dl`.
2. Agree with the user on the repository, the branch, the workflow file, and the
   bundles and Dash projects. A trust gives access: wait for a yes. Anyone who can
   push to that branch gets what you list, so list only what the job needs.
3. Create it, with the user's own login:

   ```bash
   dl cicd github trust NS --repo OWNER/REPO --branch main --workflow evaluate.yml \
     --bundle NS/BUNDLE --dash NS/PROJECT
   ```

4. In the workflow, set `permissions: {contents: read, id-token: write}`, install
   `dl`, and add the step `dl login --github NS` before the steps that use
   DreamLake. Later steps of the same job are then logged in.
5. Push to the trusted branch and read the job. Never add a step that prints
   `DREAMLAKE_API_KEY` or the environment. When the login works, delete an old
   `DREAMLAKE_API_KEY` secret only if the user agrees.

`dl cicd github trusts NS` lists trusts. `dl cicd github untrust NS/TRUST_ID` removes
one and stops its tokens. When `dl login --github` says that the job is not trusted, compare the repository, branch,
workflow file and event with the trust. Pull requests are always refused: do not
suggest `pull_request_target` or a stored key to get past that. If the job needs
full access, a trust cannot give it; use the `api-tokens` action of `dreamlake-cli`.

## Check a run

1. `dl cicd runs list NS --limit 20` and find the run by repository, job and
   commit. The text output has no branch; use `--json` and its `headBranch`
   field to find a pull request's runs.
2. `dl cicd runs show NS/RUN_ID` for routing, runner, Slurm job, evidence
   state, who triggered it, GPU time and cost; add `--file <path>` (relative to
   the evidence folder, such as `metrics.json`) to print one JSON evidence
   file. To see whether a change regressed, read the job's own verdict
   (its GitHub check) and compare its evidence files yourself; there is no
   `runs compare`.
3. Explain the state with the guide's
   [Troubleshooting](../reference/docs-lakeshore-cicd.md#troubleshooting)
   table. `queued #N` is a DreamLake GPU job waiting for a slot, not a fault.
   `refused:<reason>` (shown as `not started: <reason>` in `runs show`) is
   DreamLake GPU access (not enabled, not started, paused).
   `rejected:<reason>` is a public repository or an inactive installation. `unbound` and `unmatched` are setup problems. A red GitHub check
   with evidence `written` is a test result, not an infrastructure failure.

## Administer DreamLake GPU

Only for admins of the platform namespace, and only when the user asks.
`dl cicd platform admin list [--month YYYY-MM]` shows namespaces, machine
types and the platform total. `providers` lists the platform's Slurm
providers and what one job gets on each. `allow NS [--limit N]`, `pause NS`,
`limit NS N` and `machine ID --label ... --provider ... --limit N --enable`
change them; a machine type's spec comes from the provider's launch layer. Each changes who can run on shared GPUs: confirm the exact change with
the user before running it.

## Exceptions

- Public repositories are refused unless the server allows them. Do not
  suggest making a repository public, or a workaround, to get a runner.
- Runners share the cluster's machine identity. Before creating a pool or
  enabling a namespace, tell the user to route only repositories whose
  contributors they trust.
- Python (`client.cicd`) and TypeScript (`dl.cicd(namespace)`) expose the same
  operations; follow the product guide's links for their signatures.
- Running a suite without GitHub, from DreamLake itself, is not available yet;
  say so instead of improvising a queue submission.

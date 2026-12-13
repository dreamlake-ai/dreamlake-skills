<!-- generated from https://docs.dreamlake.ai/harbor.md at 0.1.310 577ad9408; do not edit -->

# Harbor

Harbor runs a released test against an evaluation target and records the result. A benchmark release fixes the tests, data dependencies and scoring protocol. Open Harbor under your namespace at `/<namespace>/harbor`. [Open the fortyfive Harbor workspace](https://dreamlake.ai/fortyfive/harbor).

## Run your first evaluation

1. Open **Benchmarks**, choose a release and expand **Release pins** to inspect its snapshot and entry hash. **Runnable tests** opens the underlying test.
2. Select **Run evaluation**. Pick a compatible target and an authorized worker. A release shows this action when an enabled worker advertises that protocol. The form shows its pinned test and supported sample count.
3. Select **Submit evaluation** once. Bookmark the run URL. Reopening it shows the same run, its job ID and current status. If delivery was unconfirmed and the run offers **Retry submission**, use that action to recover the original request.
4. After completion, open **Open evaluation result** for the original Source archive. Open **Evaluation runs** on the benchmark release to find the run again.

The fortyfive workspace has three verified launch protocols. Each accepts one sample with the released configuration.

| Benchmark | Target | What one run measures |
| --- | --- | --- |
| Offline ledger accuracy | Oracle or no-op baseline | Runs one deterministic ledger trial and displays its reward. Submit each target once, then use **Compare results** on a completed run to compare equal benchmark and test hashes and sample counts. |
| Ledger reads across fresh and continued sessions | Published batch-reader agent | Runs two distinct turns in the same session. Inspect the verdict and wall time for each turn. The result uses `conditioned` for the continued turn. Both must pass for a score of 1. |
| SuperMimic BONES16 native tracking | Fixed update-100 robot policy and checkpoint | Evaluates 16 training motions. Read the mean and frame-weighted normalized returns and failed-motion count. The Source archive includes per-motion metrics. |

The verified examples include a [baseline comparison](https://dreamlake.ai/fortyfive/harbor/runs?run=f4c041e5-1f2e-82fc-a03c-5f5850cefce1), a [two-turn agent run](https://dreamlake.ai/fortyfive/harbor/runs?run=97afbd82-816c-832b-84d5-562f4c75b728) and a [policy run](https://dreamlake.ai/fortyfive/harbor/runs?run=cfc4893e-451f-812b-a059-e60ed788e1dc). Run URLs require the submitting account. A missing numeric reward appears as **Unavailable**. A verified zero is displayed as **0**.

## Publish a test and benchmark

Start from a released test, such as the [DreamLake Cookbook baselines](https://dreamlake.ai/fortyfive/bundles/harbor-cookbook-baselines/v/1/entries/cookbook-baselines). A test packages its instructions, data references, runner and verifier. A benchmark records the selected test releases, conditions and scoring rule. The DreamLake ledger example includes a `benchmark.json` protocol, a `dreamlake.lock` with the resolved test snapshot and content hashes, and native Bundle dependencies.

Publish the test first. Resolve the test tag to its numbered entry, record its root and effective hashes, and pin it in the benchmark. Preview and publish each Bundle from an account with write access to its namespace. Set the variables below to your local Bundle directory, namespace and next unused release tag.

```sh
dl bundle push "$BUNDLE_DIR" --namespace "$NAMESPACE" --no-previews --dry-run
dl bundle push "$BUNDLE_DIR" --namespace "$NAMESPACE" --no-previews --release "$RELEASE_TAG"
dl bundle releases "$NAMESPACE/$BUNDLE" --json
```

Open the tagged entry and inspect its resolved snapshot and entry hash. Keep the acknowledged release receipt outside the Bundle payload. A change to test inputs, verifier, dependencies or benchmark protocol gets a new release. The test and benchmark have independent versions. See [how to package a released test](https://docs.dreamlake.ai/bundles/learning-tasks). Contributors with access to the examples repository can also read the [benchmark protocol and verification commands](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/a6c8e2e30b9244ed565a1ff2bf58dad715769014/harbor/benchmarks).

## Find targets and results

**Agents & Models** lists published and draft named agents, mutable serving-model routes, versioned model checkpoints and robot policies. Use the type filter or search by name or revision. Checkpoint bytes and the published participant definition each have their own SHA-256. A robot policy can reference a pinned runner.

Expand **Evaluation runs** on a pinned participant to see runs associated with that exact target revision. A BONES16 replay is also linked from the checkpoint it used. A serving alias can change over time. Use the recorded immutable target revision for reproducible comparisons. Oracle and no-op are benchmark baselines.

**Runs** lists the signed-in caller's requests within the namespace. Historical Source results linked from the registries have their own access grants. A namespace member may be able to browse a release while lacking permission to open another user's run or its archived result. Publishing requires Bundle write access. Launching additionally requires an enabled worker enrollment owned by the caller. The [evaluation API reference](docs-api-evaluation-trials.md) covers worker enablement, reading a run by ID, exact-version filters and pagination.

## Reproduce the Cookbook baselines

The [public upstream Cookbook](https://github.com/harbor-framework/harbor-cookbook/tree/2700bb28301ca93b191899c88d1cd10384024a81/harbor_cookbook/recipes) provides a greeting task and an email deduplication task with two rewards. The [DreamLake benchmark release](https://dreamlake.ai/fortyfive/bundles/harbor-cookbook-baselines/v/1/entries/cookbook-baselines) fixes those recipes at upstream commit `2700bb2`. Run the released tasks on a Docker host with Harbor 0.28.0, the DreamLake CLI signed in, and `uv` available. The original verifiers need outbound package access.

```sh
dl bundle pull fortyfive/harbor-cookbook-examples@1 -o cookbook
cd cookbook
for target in oracle nop; do
  harbor run -p harbor_cookbook/recipes/simple-task -a "$target" \
    --jobs-dir ./jobs --job-name "simple-task-$target"
  harbor run -p harbor_cookbook/recipes/multi-reward \
    -c harbor_cookbook/recipes/multi-reward/config.yaml -a "$target" \
    --jobs-dir ./jobs --job-name "multi-reward-$target"
done
```

Inspect the native job and trial receipts alongside the verifier output. The [archived comparison](https://dreamlake.ai/fortyfive/sources/harbor-cookbook-evaluations?file=runs%2Fv1%2F2700bb28301c%2Fcomparison.json) links each job to its digest-verified results.

## CLI, agent skill and MCP

- [Harbor CLI reference](https://cli.dreamlake.ai/harbor/) — inspect the supported commands with `dl harbor --help`. Use `dl harbor jobs` for upstream Harbor jobs and `dl harbor runs` for namespace web-run profiles, submissions and results.
- [Harbor agent skill](https://github.com/dreamlake-ai/dreamlake-skills/tree/main/dreamlake-harbor) — use the evaluation instructions with a DreamLake-enabled agent.
- [Connect an MCP client](docs-mcp.md) — configure the hosted endpoint at `https://mcp.dreamlake.ai/mcp` using your account's OAuth or bearer-token setup. Discover the tools in your client and use the same namespace grants and enabled workers as in the web app.

For an agent using MCP, discover a release with `harbor_benchmarks_list` and `harbor_benchmark_resolve`. Read compatible workers and targets with `harbor_run_capabilities`. Confirm the release, target, worker and sample count before calling `harbor_run_submit`. Use `harbor_run_get` or `harbor_runs_list` to read the result. `harbor_run_retry` recovers the original intent after an unconfirmed submission. An authorized publisher can tag an existing Bundle snapshot through `harbor_release_publish`. To compare archived trial measurements, query the authorized evaluation Source using `evaluation_trials_query` with the compare view. In the built-in DreamLake agent, the corresponding tool names have a `dreamlake_` prefix.

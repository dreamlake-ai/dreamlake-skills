<!-- generated from https://docs.dreamlake.ai/harbor.md at 0.1.422 969639ed4; do not edit -->

# Harbor

Harbor runs a released test against an evaluation target and records the result. A benchmark release fixes the tests, data dependencies and scoring protocol. Open Harbor under your namespace at `/<namespace>/harbor`. [Open the fortyfive Harbor workspace](https://dreamlake.ai/fortyfive/harbor).

The catalog lists released benchmarks by namespace and entry name. Select a row to see its tasks, versions, configuration and results. The sidebar lets you copy the download command, an available launch command and the full content hash.

[Get started with a public benchmark](https://docs.dreamlake.ai/harbor/getting-started) · [Benchmark schema and YAML example](https://docs.dreamlake.ai/harbor/benchmark-schema) · [All DreamLake CLI commands](https://cli.dreamlake.ai/benchmarks/commands/)

**Compatibility.** With Harbor 0.30.0, all 153 command help pages and five version, discovery and invalid-argument checks produced identical terminal output and exit status through the DreamLake wrapper and the upstream binary. The earlier Harbor 0.28.0 check covered 128 help pages. Native Harbor runs upstream task directories and job configs. DreamLake also catalogs released tasks in Bundles, resolves dependencies to content hashes, admits namespace runs on authorized workers and archives results. These are DreamLake extensions. The enrolled-worker API supports the protocols it advertises. A release in the catalog does not establish that every upstream agent, sandbox or hosted API operation is available through that worker. [Command-by-command verification](https://docs.dreamlake.ai/harbor/cli-compatibility-0.30.0.json) · [Scored Docker runs](https://docs.dreamlake.ai/harbor/verified-docker-runs-0.30.0.json)

## Share a release or trial

In Chat or a Memo, select `:benchmark` to link the published release and
`:eval` to link a recorded trial. Use the [same resource address](https://docs.dreamlake.ai/memos/linked-items#chat-and-memo-references)
in either place. Readers need access to each record. Opening a link starts no job.

## Run your first evaluation

Open a release and select **Run evaluation** to create a job.

1. In **Tasks**, confirm the benchmark release. Its pinned tasks, fixtures and scoring rules come from the published definition.
2. In **Agents**, select an evaluation target. You can explore any visible pairing. Harbor identifies missing adapters or workers before submission.
3. In **Secrets**, inspect the credential sources used by the protocol. Credentials stay with the authorized runtime.
4. In **Job settings**, choose an available worker and sample count within that profile’s limits.
5. In **Advanced options**, inspect the execution protocol, metric and fixed settings. A sample can include multiple turns or motions according to the release.
6. In **Review**, check the target, worker, execution bindings and release hashes. **Show me** returns to a step that needs attention. Select **Submit job** to create the run and open its status. Bookmark that URL to return to the receipt and archived result.

**Save as config** downloads the current selections as JSON. **Load config** restores them and checks them against your current access and worker availability. You can save a partial configuration. Only submitting the reviewed job starts execution.

The following protocols each accept one sample with their released configuration.

| Benchmark | Target | What one run measures |
| --- | --- | --- |
| Offline ledger accuracy | Oracle or no-op baseline | Runs one deterministic ledger trial and displays its reward. Submit each target once, then use **Compare results** on a completed run to compare equal benchmark and test hashes and sample counts. |
| Ledger reads across fresh and continued sessions | Published batch-reader agent | Runs two distinct turns in the same session. Inspect the verdict and wall time for each turn. The result uses `conditioned` for the continued turn. Both must pass for a score of 1. |
| Memo read | Published named-agent definition at a supported revision | Performs a fresh read against the released task. The selected definition revision is recorded with the run. |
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

Open the tagged entry and inspect its resolved snapshot and entry hash. Keep the acknowledged release receipt outside the Bundle payload. A change to test inputs, verifier, dependencies or benchmark protocol gets a new release. The test and benchmark have independent versions. See [how to package a released test](#read-a-released-task-through-the-harbor-package-api). Contributors with access to the examples repository can also read the [benchmark protocol and verification commands](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/a6c8e2e30b9244ed565a1ff2bf58dad715769014/harbor/benchmarks).

## Read a released task through the Harbor package API

A namespace can distribute a single-step task by publishing a semantic release of a bundle named `harbor-registry-<task-name>`. The bundle carries `harbor/manifest.json`, the deterministic native Harbor task archive at `harbor/task.tar.gz`, and a numbered dependency on the source task. The manifest contains the task configuration, instructions, Harbor package content hash and per-file SHA-256 hashes. The bundle continues to use BLAKE3 for its own dependency closure.

Point Harbor SDK 0.10.0 at `https://api.dreamlake.ai/harbor`. The following read uses the signed-in DreamLake CLI profile with permission to access the example. The SDK sends its pinned API-version header.

```python
import subprocess
from harbor_client import HarborAPIClient

token = subprocess.check_output(["dl", "auth", "token"], text=True).strip()
with HarborAPIClient(token=token, base_url="https://api.dreamlake.ai/harbor") as api:
    release = api.packages.get_version("fortyfive", "harbor-offline-ledger", "1.0.0")
    manifest = api.packages.get_version_manifest("fortyfive", "harbor-offline-ledger", release.version)
    download = api.packages.download_archive(release.id)
    print(release.content_hash, len(manifest.files), download.size_bytes)
```

The three read operations resolve an exact semantic release, read its manifest and issue a five-minute GET grant. Access to the distribution bundle is checked again for each grant. Registry resolution uses the version of the compatibility bundle carrying the task. Use the native bundle release command to publish a new distribution. [Runnable offline ledger](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/main/harbor/upstream)

The package SDK can also page through registered versions and task files. Each page returns a forward and backward cursor. Use an exact release for stable replay. The `latest` reference selects the highest stable release, and `sha256:<digest>` resolves its native task content hash. To preserve older digest lookups when publishing a newer distribution, include the previous release tag as UTF-8 text at `harbor/digests/<64-character-hex-digest>`. The server verifies the digest against the selected release before returning it.

## Find targets and results

**Agents & Models** lists published and draft named agents, mutable serving-model routes, versioned model checkpoints and robot policies. Use the type filter or search by name or revision. Checkpoint bytes and the published participant definition each have their own SHA-256. A robot policy can reference a pinned runner. Browse participants even when you have no enabled worker or no launch profile accepts that target. Open the published revision to inspect the exact definition.

Expand **Evaluation runs** on a pinned participant to see runs associated with that exact target revision. A BONES16 replay is also linked from the checkpoint it used. A serving alias can change over time. Use the recorded immutable target revision for reproducible comparisons. Oracle and no-op are benchmark baselines.

**Runs** lists the signed-in caller's requests within the namespace. Historical Source results linked from the registries have their own access grants. A namespace member may be able to browse a release while lacking permission to open another user's run or its archived result. Publishing requires Bundle write access. Launching additionally requires an enabled worker enrollment owned by the caller. The [evaluation API reference](docs-api-evaluation-trials.md) covers worker enablement, reading a run by ID, exact-version filters and pagination.

## Reproduce the Cookbook baselines

The [public upstream Cookbook](https://github.com/harbor-framework/harbor-cookbook/tree/2700bb28301ca93b191899c88d1cd10384024a81/harbor_cookbook/recipes) provides a greeting task and an email deduplication task with two rewards. The [DreamLake benchmark release](https://dreamlake.ai/fortyfive/bundles/harbor-cookbook-baselines/v/1/entries/cookbook-baselines) fixes those recipes at upstream commit `2700bb2`. Run the released tasks on a Docker host with Harbor 0.30.0, the DreamLake CLI signed in, and `uv` available. The original verifiers need outbound package access.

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

- [Benchmarks CLI reference](https://cli.dreamlake.ai/benchmarks/) — run `dl benchmarks --help` with DreamLake CLI 0.183.0 or later. Use `dl benchmarks jobs` for upstream Harbor jobs and `dl benchmarks runs` for namespace web-run profiles, submissions and results.
- [Harbor agent skill](https://github.com/dreamlake-ai/dreamlake-skills/tree/main/dreamlake-harbor) — install it for Claude Code and Codex with `dl skill install dreamlake-harbor --global --agent all`. It covers the publish, run, compare and tools procedures.
- [Connect an MCP client](docs-mcp.md) — configure the hosted endpoint at `https://mcp.dreamlake.ai/mcp` using your account's OAuth or bearer-token setup. Discover the tools in your client and use the same namespace grants and enabled workers as in the web app.

To browse participants, use `dl benchmarks participants list --help` and `dl benchmarks participants resolve --help` for the supported arguments. In an MCP client that lists the participant tools, use `harbor_participants_list` to browse the catalog and `harbor_participant_resolve` to inspect an entry. Both use the caller’s namespace and Source permissions. Published agents, checkpoints and policies can have fixed revisions. Serving aliases and draft agents are mutable.

For an agent using MCP, discover a release with `harbor_benchmarks_list` and `harbor_benchmark_resolve`. Read compatible workers and targets with `harbor_run_capabilities`. Confirm the release, target, worker and sample count before calling `harbor_run_submit`. Use `harbor_run_get` or `harbor_runs_list` to read the result. `harbor_run_retry` recovers the original intent after an unconfirmed submission. An authorized publisher can tag an existing Bundle snapshot through `harbor_release_publish`. To compare archived trial measurements, query the authorized evaluation Source using `evaluation_trials_query` with the compare view. In the built-in DreamLake agent, the corresponding tool names have a `dreamlake_` prefix.

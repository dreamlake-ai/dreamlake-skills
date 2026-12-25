<!-- generated from https://cli.dreamlake.ai/benchmarks.md at 0.202.10 1936b3d4; do not edit -->

# Benchmarks

[Setup and examples for all 22 DreamLake commands](https://cli.dreamlake.ai/benchmarks/commands) · [Run an upstream benchmark](https://docs.dreamlake.ai/harbor/getting-started/) · [Benchmark format](https://docs.dreamlake.ai/harbor/benchmark-schema/)

## Run evaluations on DreamLake

The namespace commands below (CLI 0.183.0+) use the same signed-in profile, authorization and run records as the [Harbor web application](https://dreamlake.ai/fortyfive/harbor). Start at the command menu or open the [Harbor product guide](https://docs.dreamlake.ai/harbor/).

```bash cli-help="benchmarks"
dl benchmarks list --help
dl benchmarks participants --help
dl benchmarks runs --help
dl benchmarks jobs --help
dl benchmarks trials --help
```

To [link a release or trial in Chat or a Memo](https://cli.dreamlake.ai/notes/rich-content#task-agent-benchmark-and-evaluation-references),
copy the benchmark’s full `ref` or the recorded run’s `id`. Keep the release tag and entry together.

### Find a released benchmark or test

List the benchmark releases you can read, then resolve one reference to its exact snapshot and hashes. Each listed row carries `ref` and `title`. Pass `--query` to filter and the returned `nextCursor` to `--cursor` for the next page.

```bash cli-help="benchmarks list"
dl benchmarks list --namespace fortyfive --json
```

```bash cli-help="benchmarks resolve"
dl benchmarks resolve 'fortyfive/harbor-cookbook-baselines@v1.0.0#cookbook-baselines' --json
```

`dl benchmarks benchmarks list` and `dl benchmarks benchmarks resolve` remain as aliases with the same options and output.

```bash cli-help="benchmarks benchmarks list"
dl benchmarks benchmarks list --namespace fortyfive --json
```

```bash cli-help="benchmarks benchmarks resolve"
dl benchmarks benchmarks resolve 'fortyfive/harbor-cookbook-baselines@v1.0.0#cookbook-baselines' --json
```

Resolve a numbered snapshot before tagging an uploaded test or benchmark. Supply the exact returned root and entry hashes to publish. Use `dl bundle push` to upload new local content. A release tag makes the fixed snapshot discoverable to readers with existing bundle access.

```bash cli-help="benchmarks releases publish"
dl benchmarks releases publish 'NAMESPACE/BUNDLE@1#ENTRY' --tag v1.0.0 --root-hash "$ROOT_HASH" --entry-hash "$ENTRY_HASH"
```

### Find an agent, serving model, checkpoint or robot policy

The Agents & Models registry includes participants without an enabled execution profile. Copy the participant ID from a listing. For a published definition, pass its exact revision to inspect the version used in a run. A serving route is mutable.

```bash cli-help="benchmarks participants list"
dl benchmarks participants list --namespace fortyfive --kind robot-policy --json
```

```bash cli-help="benchmarks participants resolve"
dl benchmarks participants resolve "$PARTICIPANT_ID" --namespace fortyfive --revision "$REVISION" --json
```

### Run and recover an evaluation

```bash cli-help="benchmarks runs"
dl benchmarks runs profiles --namespace fortyfive
dl benchmarks runs list --namespace fortyfive
```

```bash cli-help="benchmarks runs profiles"
dl benchmarks runs profiles --namespace fortyfive --json
```

Choose the profile ID, exact benchmark reference and target ID from **the same profile**. For a profile with `requiresTargetRevision: true`, pass `--target-revision` with the exact revision listed for the selected target. Use a fresh UUID per intended run. If the connection drops before confirmation, repeat the same request with the same UUID. When omitted, the CLI prints a UUID to standard error before sending the request.

```bash cli-help="benchmarks runs submit"
dl benchmarks runs submit --namespace fortyfive --profile "$PROFILE_ID" --benchmark "$BENCHMARK_REF" --target "$TARGET_ID" --request-id "$REQUEST_UUID" --json
```

```bash cli-help="benchmarks runs show"
dl benchmarks runs show "$RUN_ID" --namespace fortyfive --json
```

```bash cli-help="benchmarks runs list"
dl benchmarks runs list --namespace fortyfive --participant "$PARTICIPANT_ID" --revision "$REVISION" --json
```

```bash cli-help="benchmarks runs retry"
dl benchmarks runs retry "$RUN_ID" --namespace fortyfive --json
```

Use `runs retry` to recover the original run ID after an unconfirmed submission. For larger histories, pass the returned `nextCursor` to `runs list --cursor` with the same filters. A missing score is null and an observed zero is retained. The TypeScript SDK exposes these operations as `client.harborRegistry(namespace)` and `client.harborRuns(namespace)`.

## Operate a configured worker

Use a signed-in DreamLake profile to read the official task release and its content hashes. Registry distributions are private or public according to their underlying bundle. The list accepts a namespace, cursor and page limit.

```bash cli-help="benchmarks show"
dl benchmarks show fortyfive/harbor-offline-ledger@v1.0.0#accepted-units --json
```

```bash cli-help="benchmarks distributions list"
dl benchmarks distributions list --namespace fortyfive --limit 20 --json
```

The released CPU worker accepts one local Docker trial at a time. The worker owns its service address, private token and durable job state. Start it from the published [worker guide](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/main/harbor/worker). Use `HARBOR_API_KEY` for that worker and `--worker` or `DREAMLAKE_HARBOR_WORKER` to select its address. The default is `http://127.0.0.1:8390`. Remote workers require HTTPS. Registry and Source requests use the signed-in DreamLake profile.

```bash cli-help="benchmarks run"
dl benchmarks run fortyfive/harbor-offline-ledger@v1.0.0#accepted-units -a oracle -n 1 --dry-run
dl benchmarks run fortyfive/harbor-offline-ledger@v1.0.0#accepted-units -a oracle -n 1 --request-id ledger-example-001
```

A dry run resolves the trial count. A submitted job returns its UUID and request ID. Retry an unchanged request using the same ID to receive the previous job receipt. The worker's `nop` agent completes without writing an answer and receives a valid zero reward.

```bash cli-help="benchmarks jobs list"
dl benchmarks jobs list --status finished --limit 20 --json
```

```bash cli-help="benchmarks jobs watch"
dl benchmarks jobs watch JOB_UUID --json
```

The `jobs` subcommands include `show`, `pause`, `resume`, `cancel` and `retry`. Retry selects a terminal rollout UUID and returns a distinct attempt. An archived job is read-only. Pass an explicit namespace, Source ID and SHA-256 with `--snapshot` to read it after its worker is offline.

```bash cli-help="benchmarks jobs artifacts"
dl benchmarks jobs artifacts JOB_UUID --output ./new-result-directory
```

The artifact command creates a new directory and writes the original job lock and rollout files. Completion state and individual rewards remain separate in the job and rollout models.

## Migrate from CLI 0.194.0 and earlier

From CLI 0.195.0, `dl benchmarks list` lists benchmark releases and `dl benchmarks resolve REF` resolves one. Through 0.194.0, `dl benchmarks list` listed registry distributions.

| Before | Now |
| --- | --- |
| `dl benchmarks benchmarks list` | `dl benchmarks list` (the old spelling still works) |
| `dl benchmarks benchmarks resolve REF` | `dl benchmarks resolve REF` (the old spelling still works) |
| `dl benchmarks list` (registry distributions) | `dl benchmarks distributions list` |

A script that read distributions from `dl benchmarks list` must switch to `dl benchmarks distributions list`. That command keeps the options, defaults, JSON fields (`items`, `bundles`, `nextCursor`, `viewerIsMember`), text output and exit status of the old command. The new `dl benchmarks list` returns `benchmarks` and `nextCursor` instead. Cursors from one command do not apply to the other, so restart pagination after switching.

## TypeScript client

Pass the worker URL and its own token explicitly to the SDK. The same client can read a central job snapshot when constructed with its HTTPS Source URL and a DreamLake bearer.

```ts
import { createHarborClient } from "@dreamlake/dreamlake-cli/api";

const worker = createHarborClient({url: "http://127.0.0.1:8390", token: process.env.HARBOR_API_KEY});
const result = await worker.submit({
  job_name: "offline-ledger",
  datasets: [{name: "fortyfive/harbor-offline-ledger", version: "1.0.0"}],
  agents: [{name: "oracle"}],
  n_samples: 1,
}, {dryRun: true});
console.log(result.n_trials);
```

## Query a released trial snapshot

Create a JSON request with the snapshot path component, SHA-256 and selected view. The available views are `trials`, `runs`, `metrics`, `stats`, `compare`, `trends` and `series`. The server verifies each digest under the signed-in account's Source permissions. A `series` request also pins the job's measurement journal using `evaluationId`, `condition` and `journalSha256`.

The TypeScript SDK in 0.178.0 exports `HarborTrialQuery`, `HarborTrialResult` and the typed `queryHarborTrials` method. For example:

```ts
import {createTransport, queryHarborTrials} from "@dreamlake/dreamlake-cli/api";

const transport = createTransport({remote: "https://api.dreamlake.ai", token});
const comparison = await queryHarborTrials(transport, namespace, sourceId, {
  snapshot, sha256, view: "compare", metric: "wall_seconds", left: "fresh", right: "conditioned"
});
console.log(comparison.unit, comparison.coverage, comparison.items.map(pair => pair.rightMinusLeft));
```

```bash cli-help="benchmarks trials query"
dl benchmarks trials query --namespace fortyfive --source SOURCE_ID --file query.json
```

[Trial request fields](https://docs.dreamlake.ai/api/evaluation-trials) · [Python query and evidence guide](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/main/harbor/data)

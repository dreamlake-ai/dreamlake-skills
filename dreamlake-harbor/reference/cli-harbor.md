<!-- generated from https://cli.dreamlake.ai/harbor.md at 0.178.0 a1571678; do not edit -->

# Run released Harbor tasks

Use a signed-in DreamLake profile to read the official task release and its content hashes. Registry distributions are private or public according to their underlying bundle. The list accepts a namespace, cursor and page limit.

```bash cli-help="harbor show"
dl harbor show fortyfive/harbor-offline-ledger@v1.0.0#accepted-units --json
```

```bash cli-help="harbor list"
dl harbor list --namespace fortyfive --limit 20 --json
```

The released CPU worker accepts one local Docker trial at a time. The worker owns its service address, private token and durable job state. Start it from the published [worker guide](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/main/harbor/worker). Use `HARBOR_API_KEY` for that worker and `--worker` or `DREAMLAKE_HARBOR_WORKER` to select its address. The default is `http://127.0.0.1:8390`. Remote workers require HTTPS. Registry and Source requests use the signed-in DreamLake profile.

```bash cli-help="harbor run"
dl harbor run fortyfive/harbor-offline-ledger@v1.0.0#accepted-units -a oracle -n 1 --dry-run
dl harbor run fortyfive/harbor-offline-ledger@v1.0.0#accepted-units -a oracle -n 1 --request-id ledger-example-001
```

A dry run resolves the trial count. A submitted job returns its UUID and request ID. Retry an unchanged request using the same ID to receive the previous job receipt. The worker's `nop` agent completes without writing an answer and receives a valid zero reward.

```bash cli-help="harbor jobs list"
dl harbor jobs list --status finished --limit 20 --json
```

```bash cli-help="harbor jobs watch"
dl harbor jobs watch JOB_UUID --json
```

The `jobs` subcommands include `show`, `pause`, `resume`, `cancel` and `retry`. Retry selects a terminal rollout UUID and returns a distinct attempt. An archived job is read-only. Pass an explicit namespace, Source ID and SHA-256 with `--snapshot` to read it after its worker is offline.

```bash cli-help="harbor jobs artifacts"
dl harbor jobs artifacts JOB_UUID --output ./new-result-directory
```

The artifact command creates a new directory and writes the original job lock and rollout files. Completion state and individual rewards remain separate in the job and rollout models.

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

```bash cli-help="harbor trials query"
dl harbor trials query --namespace fortyfive --source SOURCE_ID --file query.json
```

[Trial request fields](https://docs.dreamlake.ai/api/evaluation-trials) · [Python query and evidence guide](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/main/harbor/data)

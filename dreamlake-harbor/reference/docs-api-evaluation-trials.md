<!-- generated from https://docs.dreamlake.ai/api/evaluation-trials.md at 0.1.310 577ad9408; do not edit -->

# Query evaluation trials

Send an authenticated POST to `/namespaces/{namespace}/sources/{sourceId}/evaluation-trials/query`. Use the same API base and credentials as a managed Source read. The caller needs read access to the selected Source. The request identifies a released snapshot and the SHA-256 of its complete `trials.json` file.

```json
{
  "snapshot": "be9b0de2cd3d299bd81094426a4d90d1eca474e87a3cd51568bd365f352c7dc1",
  "sha256": "2c62b0efcb829d10d86d31235331ddb2986573a042ae482d71b6ed2483662c13",
  "view": "stats",
  "evaluationId": "a015a85e-78eb-4663-85fc-50e75b391882",
  "metric": "wall_seconds"
}
```

This example uses Source ID `6b1b64866da32ba37209354d` in namespace `fortyfive`. Its two completed trials took 3.892 and 4.044 seconds. The expected median is 3.968 seconds.

Use the same request from a terminal with `dl harbor trials query --namespace fortyfive --source 6b1b64866da32ba37209354d --file query.json` (CLI 0.177.0 or newer). Keep the two snapshot pins from the example above when changing views. Responses identify the exact query, input hashes and source evaluation IDs. Each list supports `limit` (1–200) and returns `total`, `nextOffset` and a `nextCursor` bound to the selection. Pass the returned cursor or a numeric offset on a later page. Changing the selected metric, filter or snapshot invalidates the cursor.

| View | Result |
| --- | --- |
| `trials` | Selected trial rows with their evidence links, attempts and stored metrics. |
| `runs` | One row per evaluation with the selected, measured and missing counts for the metric and a breakdown by execution and verdict. |
| `metrics` | Per-attempt terminal value, unit, checkpoints, artifacts and report provenance. Missing measurements are null. |
| `stats` | Counts, outcome breakdown, min, max, median and linearly interpolated p95 for one compatible protocol/test/benchmark. |
| `compare` | One result per matched case and seed, with the two attempt IDs, values, signed delta, exclusions and coverage. Default `groupBy` is `condition` and the cohorts are `fresh` and `conditioned`. |
| `trends` | Ordered run observations grouped by protocol, test, benchmark, condition, environment and provider. Each group includes target releases, trial IDs, actual timestamps, missing outcomes and coverage. Pagination counts groups. |
| `series` | Actual `metric.sample` records from a second digest-pinned dreamlake.eval/v1 journal, with sequence, recorded time and optional step. Pagination counts samples. |

Exact filters include `evaluationId`, `caseId`, `seed`, `agent`, `test`, `benchmark`, `environment`, `provider`, `condition`, `execution`, `verdict` and `protocolSha256`. The half-open interval `after` (inclusive) to `before` (exclusive) filters report start times and requires timezone-qualified timestamps. An undated report has no match in a date interval. The optional `metric` defaults to `wall_seconds`. Standard ledger measurements have fixed units. A snapshot can supply additional units in a top-level `metricUnits` mapping. Unknown units are null.

### Compare and trend

Set `view` to `compare`, `left` to `fresh`, and `right` to `conditioned` to compare two conditions within each evaluation and target release. For the example's official ledger evaluation the observed times were 3.892 s and 4.044 s. The right-minus-left delta was approximately +0.152 s. The earlier pre-benchmark evaluation remains a separate pair. To compare target releases across evaluations, select `groupBy: "agent"` and specify the two release IDs in `left` and `right`. This matches the remaining condition within each compatible case, seed, environment, provider and scoring release.

Results keep missing sides, missing metrics and ineligible outcomes visible. Each side must have a completed passing attempt with a measured value before a delta is computed. An ambiguous case/seed with multiple attempts on one side returns an error. Coverage counts included and excluded pairs before pagination. The reducer is per matched case and seed and confidence is reported as `none`. An unreported token count remains null. For a trend over time use `view: "trends"` with a benchmark or test filter. Each observations list contains the values actually reported by runs in that release group.

### Read recorded metric samples

For `view: "series"` supply the evaluation and job condition plus the SHA-256 of the original `events.jsonl` from its published manifest. The Source independently authorizes both reads and verifies both byte digests. This request reads the fresh job in the official ledger evaluation:

```json
{
  "snapshot": "be9b0de2cd3d299bd81094426a4d90d1eca474e87a3cd51568bd365f352c7dc1",
  "sha256": "2c62b0efcb829d10d86d31235331ddb2986573a042ae482d71b6ed2483662c13",
  "evaluationId": "a015a85e-78eb-4663-85fc-50e75b391882",
  "condition": "fresh",
  "view": "series",
  "metric": "wall_seconds",
  "journalSha256": "f604484cc5c13cd08169821608eff45fdc39699d279f6659688b668937b76c2e"
}
```

The time axis is the journal timestamp, which describes when the recorder emitted the sample. Its workload step can be null. The API filters samples to the exact trial/attempt identities in the snapshot. A metric with no recorded samples returns an empty series and the number of trials without samples. Terminal measurements and checkpoints remain available in the metrics view. A mismatched digest returns 409. This analysis route accepts complete snapshots and journals up to 1 MiB each. For larger artifacts use an authorized [Source file download](https://docs.dreamlake.ai/sources) and its recorded digest.

## Read a completed Harbor job and its artifacts

A worker can publish a completed native Harbor job, its rollout details and permitted artifact bytes as a single content-addressed managed Source object. The snapshot at `harbor/jobs/<sha256>.json` belongs to the Source. Each API call checks the caller's current Source read access and verifies the object digest.

Use `https://api.dreamlake.ai/namespaces/{namespace}/sources/{sourceId}/harbor/{sha256}` as the base URL for the Harbor 0.28.0 job client. It supports `GET /jobs`, `GET /jobs/{id}`, `GET /rollouts`, `GET /rollouts/{id}` and `GET` or `HEAD /download?uri=...`. The download URI is a key in the verified snapshot. The server returns its recorded bytes. List calls support pagination, basic identity, state and name filters and sorting by the job or rollout timestamps, ID, name and state. Unavailable filters return an error.

Submit and control active jobs through the configured worker. Use this Source API to read a finished result after that worker has shut down. The response model preserves each rollout's reward, including a valid zero, separately from its completion state. [Worker and replay guide](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/main/harbor/worker)

## Launch an owner-bound Harbor run

Follow the [Harbor user guide](docs-harbor.md) for the browser workflow, test publication, supported targets and example results.

The namespace Harbor launcher admits an immutable benchmark, test and selected baseline to an explicitly enabled enrollment owned by the caller. The offline-ledger release supports one oracle or no-op trial. Each worker installs the fixed Harbor helper under its enrolled OS account and retains its own loopback service credentials. Activate a configured helper with an authenticated, empty `PUT /namespaces/{slug}/harbor/workers/{enrollmentId}`. An empty `DELETE` disables new admissions. Discovery probes the helper over the authenticated enrollment.

| Operation | API |
| --- | --- |
| Read available benchmark/worker pairs and supported targets | GET `/namespaces/{slug}/harbor/run-capabilities` |
| Submit a run | POST `/namespaces/{slug}/harbor/runs` with a UUID `Idempotency-Key` header and JSON fields `profileId`, `benchmarkRef`, `targetId`, `samples` copied from the capability |
| Refresh a run | GET `/namespaces/{slug}/harbor/runs/{id}` |
| Recover a submitted intent after a disconnect | Empty POST `/namespaces/{slug}/harbor/runs/{id}/retry` |
| List a page of the caller's receipts | GET `/namespaces/{slug}/harbor/runs` |

Admission persists the release hashes before dispatch. Reusing a key with different options returns 409. A disconnect may leave the durable receipt queued with an unconfirmed job. Retrying that receipt uses the same worker idempotency key. Refresh retrieves the original job and, when complete, verifies its archived job ID, task source, baseline and single trial before recording the score. A missing reward is null. Zero is a measured reward. The result link opens the digest-addressed managed Source object under its own read grant.

### Native benchmark replays

An enrolled worker's owner enables each native benchmark separately by sending
`PUT /namespaces/{namespace}/harbor/workers/{enrollmentId}` with its exact
`benchmarkRef`. Discovery probes the installed runner and advertises the
released session-comparison agent and BONES16 policy only where enabled.
Submit one protocol execution with the returned profile, target, benchmark
and a UUID idempotency key. The ledger protocol performs both turns of the
same pinned agent in one session. Its reward is one if both turns pass.
The BONES16 protocol evaluates the update-100 checkpoint across 16 training
motions and reports mean normalized return. Both use the caller's own
authorized worker. Removing the worker registration disables all profiles.

Completed native replays link a digest-verified Source report containing
the per-turn ledger observations or the original BONES16 metrics and score.
The run records the participant revisions, benchmark and test hashes at
admission. Query the signed-in caller's history with `GET /namespaces/{namespace}/harbor/runs`.
Filter using `benchmarkRef`, `benchmarkHash`, `participantId` or
`participantId` plus `participantRevision`. Follow `nextCursor` with
`cursor` for another page. Older offline baselines have no participant revision.

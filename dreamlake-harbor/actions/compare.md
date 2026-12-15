# Query and compare trials

```sh
dl benchmarks trials query --namespace "$NAMESPACE" --source "$SOURCE_ID" --file query.json
```

To reference existing work, first decide whether the reader needs the released
benchmark or one recorded trial. Verify the tag and entry for the release or
the exact run ID for the trial. Use the [Harbor guide](../reference/docs-harbor.md)
to copy the corresponding reference into Chat or a Memo. Check the reopened
destination against your record. A link request requires no new submission.

Read the released snapshot component and SHA-256 from the report manifest.
Put both in the request. Select the relevant protocol, evaluation and metric,
then read the trials and record actual run and attempt IDs with their provenance.
For an SDK-only task use the [typed query client](../reference/cli-benchmarks.md#query-a-released-trial-snapshot)
with the same authenticated Source and request.

For a paired comparison select the two conditions and their order explicitly.
For fresh on the left and conditioned on the right, verify the reported delta
by subtracting fresh from conditioned for each eligible matched pair. Report
the metric, unit, both values and sign alongside the protocol and seed.
Report included, missing and excluded pairs. Preserve unobserved measurements
as null. A measured zero is a separate outcome. Keep distinct scoring releases
and protocols separate. Limit conclusions to the observed pairs.

Continue through returned cursors when the task requires all observations.
For a time series pin the measurement journal as well as the snapshot. See
[pair selection and coverage](../reference/docs-api-evaluation-trials.md#compare-and-trend)
and [sample provenance](../reference/docs-api-evaluation-trials.md#read-recorded-metric-samples).

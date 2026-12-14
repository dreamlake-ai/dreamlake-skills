# Run a benchmark

```sh
dl benchmarks list --namespace "$NAMESPACE" --json
dl benchmarks show "$TEST_RELEASE" --json
dl benchmarks runs profiles --help
dl benchmarks runs submit --help
```

The show command above takes the individual test release. Use the suite ref for the submission.
See the [registry walkthrough](../reference/docs-harbor.md#run-your-first-evaluation).

For a registry run, list the caller's profiles, select the offered combination
of immutable benchmark, worker enrollment and target, then submit the approved
request. Give the request a fresh UUID and save it with the returned run ID.

```sh
dl benchmarks runs submit --namespace "$NAMESPACE" --profile "$ENROLLMENT" --benchmark "$BENCHMARK_RELEASE" --target "$TARGET" --request-id "$REQUEST_ID"
dl benchmarks runs show "$RUN_ID" --namespace "$NAMESPACE"
```

After a timeout, reuse the same UUID and payload to recover the submission.
When a known registry run reports unconfirmed delivery, use
`dl benchmarks runs retry "$RUN_ID" --namespace "$NAMESPACE"` to recover that same
run ID. A deliberately separate execution requires a new authorized submission
and a new UUID.
Read terminal status, individual rewards and the archive digest separately.
A zero reward is a recorded result.

If no profile offers the requested combination, report that concrete gap. For
an explicitly configured direct worker, use the [CLI worker guide](../reference/cli-benchmarks.md)
for its own dry run, job ID, status and artifact commands. Keep worker
credentials on their intended endpoint. Use dreamlake-cli if installed help
lacks the registry run commands.

# Run a benchmark

```sh
dl benchmarks benchmarks list --namespace "$NAMESPACE" --json
dl benchmarks benchmarks resolve "$BENCHMARK_RELEASE" --json
dl benchmarks runs profiles --namespace "$NAMESPACE" --json
dl benchmarks runs submit --help
```

Use the immutable suite ref for a registry submission. To inspect one native
task separately, use `dl benchmarks show "$TEST_RELEASE" --json`.
See the [registry walkthrough](../reference/docs-harbor.md#run-your-first-evaluation).

Select the benchmark, profile ID and target from the same authorized profile.
If the profile requires a target revision, set `TARGET_REVISION` to the exact
revision it offers. Otherwise leave it unset. Save a fresh request UUID before
submitting and keep the returned run ID with it.

```bash
revision=()
if [[ -n "${TARGET_REVISION:-}" ]]; then
  revision=(--target-revision "$TARGET_REVISION")
fi
dl benchmarks runs submit --namespace "$NAMESPACE" --profile "$PROFILE_ID" \
  --benchmark "$BENCHMARK_RELEASE" --target "$TARGET" "${revision[@]}" \
  --request-id "$REQUEST_ID"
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

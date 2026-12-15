# Publish a release

```sh
dl bundle push ./benchmark --namespace "$NAMESPACE" --dry-run
dl bundle push ./benchmark --namespace "$NAMESPACE" --release "$TAG"
dl benchmarks list --namespace "$NAMESPACE" --json
dl benchmarks show "$TEST_RELEASE" --json
```

Start with the [Harbor benchmark Cookbook](https://github.com/dreamlake-ai/dreamlake-pipeline-examples/tree/a6c8e2e30b9244ed565a1ff2bf58dad715769014/harbor/benchmarks).
Choose a test or suite recipe and preserve its manifest, entry names and input
file layout. A suite should identify the exact test and scoring release it uses.
Review the dry run's paths and hashes before publishing to the intended namespace.
Record the immutable release and entry ref and verified content hashes. Resolve
the test separately from the suite. A mutable working directory is insufficient
evidence of what a run consumed.

If a release tag already exists, resolve it and check the content. Changed
content requires a new release. See [bundle publication](../reference/cli-bundles.md#check-and-publish).

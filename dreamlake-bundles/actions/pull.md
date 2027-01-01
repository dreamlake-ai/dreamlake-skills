# Download an entry or release

```bash
dl bundle pull 'example-lab/tabletop@v1.0.0#arm' -o ./inspection/arm
dl bundle pull 'example-lab/tabletop@v1.0.0' -o ./inspection/tabletop
```

For one group of a large bundle, find its name with `dl bundle info`, then use
`dl bundle pull <bundle> --collection <name>`.

Choose the first form for an entry and its declared files and dependencies.
Choose the second for the complete release. Read the destination and paths
reported by the command. A lazy pull leaves files to materialize on demand,
so use a normal full pull for an authoring checkout.

Use [add](use.md) to pin an entry in a consumer project. For workflows that
explicitly need a standalone `dreamlake.lock`, use `dl bundle lock` and read
back its resolved ref. For Python-only integrations, use the documented
bundle SDK for the installed version.

A missing file in an entry pull can indicate an incomplete declaration. Use
[check](check-and-deps.md) to identify it. For path, lazy pull and standalone
lock details, see the [CLI reference](../reference/cli-bundles-reference.md#pull).

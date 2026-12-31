# Review local history

```bash
dl plugin info ss --json
dl ss scan --help
```

1. Confirm this is the original machine and user. Resolve the requested
   provider and time range with [Scan locally](../reference/cli-session-sync.md#scan-locally).
   Keep the operation local. If the plugin is absent, explain the missing
   dependency. Install it only when authorized.
2. Run `dl ss scan --json` with the requested filters. For an existing
   authorized source and a proposed transfer, use the
   [sync preview](sync.md) instead. Skip login, setup and watcher changes
   for a scan.
3. Compare discovered, acknowledged, pending, skipped and failed counts.
   Report gaps separately. Never infer a successful cloud upload from a
   local count. Return only needed identifiers, never message text.

If a known directory is missing, check the effective provider home and
enabled sources. Do not register an additional directory to satisfy a scan.

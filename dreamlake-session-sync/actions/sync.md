# Preview or send approved changes

```bash
dl ss sources list --json
dl ss sync --help
```

1. Match enabled sources to the requested provider, destination, session
   and history. Use [Sync once](../reference/cli-session-sync.md#sync-once).
   If the filters would select an unintended directory, stop. Never
   broaden a grant to work around a refusal.
2. Preview with `dl ss sync --dry-run --json` and the exact filters. For
   a retry use `dl ss retry --dry-run --json`. A running watcher may be
   working independently. For a preview-only request stop here.
3. After authorization repeat the same selection without `--dry-run`.
   Check exit status and each source result. Compare new, changed,
   unchanged and failed counts. Follow [troubleshoot](troubleshoot.md)
   for a refusal or lost connection.
4. Verify the expected ID, namespace, visibility and existing links in
   Sessions. For approved full content verify readability without quoting
   it. Repeat the preview and explain any changes since the transfer.

Do not use remote metadata discovery, manual conversation export or
a replacement source to force progress.

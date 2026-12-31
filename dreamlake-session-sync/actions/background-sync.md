# Operate the watcher

```bash
dl ss status --json
dl ss sources list --json
dl ss logs --help
```

1. Confirm which sources would run. If the request is for one directory
   but other sources would be affected, agree on the scope before acting.
2. Use [Background sync](../reference/cli-session-sync.md#background-sync)
   for the requested operation. Start only with approved grants. Preserve
   an existing interval unless a change was requested. Leave node services
   and original provider files alone.
3. Read status again. For a start or restart check the last transfer,
   pending changes and errors. Summarize recent log events without copying
   raw logs. For a stop verify the watcher is inactive. Revoke a grant
   separately through [manage sources](manage-sources.md) only if requested.

If a writer already holds the lock, check what is running and let it finish.
Never delete a lock or launch a second writer as a workaround.

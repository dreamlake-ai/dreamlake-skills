# Move a collector safely

```bash
command -v dl
command -v dreamlake
```

1. Follow [installation inspection](../reference/docs-session-sync-migration.md#1-inspect-the-installation)
   before running a legacy updater. Verify the original computer, user,
   installation method, pins and service manager. Use the
   [decision table](../reference/docs-session-sync-migration.md#decide-what-needs-to-move).
   End with verification for a CLI-only or compute-only installation.
2. [Identify the collector](../reference/docs-session-sync-migration.md#2-identify-the-collector).
   Run `dl ss migrate --dry-run --json` when applicable. Match the exact
   enrollment, worker, configuration, directory, account and existing grant.
   Stop on a mismatch. Never guess a worker or replace a missing grant.
3. Follow the [handoff procedure](../reference/docs-session-sync-migration.md#3-review-access-and-schedule-the-handoff)
   for that release. Preserve the existing mode and history. Obtain approval
   for downtime or renewed body access. Verify idleness before any approved
   stop. Retain the private backup. Never create a second collector.
4. Execute the reviewed migration once. Restore the original node service
   state when safe. [Verify both services](../reference/docs-session-sync-migration.md#4-verify-both-services)
   against the original IDs, source scope, links and sync progress.
5. On failure follow [recovery and rollback](../reference/docs-session-sync-migration.md#recovery-and-rollback).
   Check the recorded phase before retrying. Report what is still running,
   unresolved authority, preserved data and the exact recovery route.

Do not use setup, re-enrollment, uninstall or configuration deletion as a
migration shortcut. Treat a change to full conversations as a separate grant.

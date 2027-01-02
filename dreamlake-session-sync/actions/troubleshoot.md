# Diagnose a sync failure

```bash
dl plugin doctor --json
dl ss status --json
dl ss doctor --json
```

1. For missing or damaged binaries check [plugin diagnostics](../reference/cli-plugins.md#troubleshooting).
   Preserve external installations and pins. Never bypass verification.
2. Separate local availability, authorization and transfer progress.
   Compare the exact source and history to [Session Sync diagnostics](../reference/cli-session-sync.md#troubleshooting).
   Use [scan](scan.md) if only a local check was requested.
3. For a denied or expired grant stop sending. Check the owner, server,
   destination and [revocation state](../reference/docs-session-sync.md#privacy-and-revocation).
   Seek separate approval before reauthorizing. A changed root needs a new
   review. For an interrupted migration follow [migrate](migrate.md).
4. For a temporary transfer failure restore connectivity and [preview a retry](sync.md).
   Keep the progress database. Verify the affected source and unrelated
   sources separately and report any unresolved errors.

Never request credential files, signed object URLs, transcripts or a dump of
the local database to diagnose a failure.

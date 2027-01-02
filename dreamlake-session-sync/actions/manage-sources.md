# Change one source

```bash
dl ss sources list --json
dl ss sources --help
```

1. Match the full ID, provider home, server and namespace. Resolve any
   ambiguity before a write. Read [Manage sources](../reference/cli-session-sync.md#manage-sources).
2. Choose one operation. For another directory use the [setup review](setup.md)
   before adding it. For enable, recheck the saved consent and whether a
   watcher would run immediately. For a temporary service pause use
   [background sync](background-sync.md).
3. For revocation use `dl ss sources disable SOURCE_ID`. Verify the local
   result and the [remote authorization](../reference/docs-session-sync.md#privacy-and-revocation).
   If offline, report remote revocation as unverified and follow up when
   connected. Never claim a local pause revoked access.
4. Remove a local source only when explicitly requested. Preserve backups,
   progress for other sources, original recordings and saved history.
   Read back the source list and check that unrelated grants are unchanged.

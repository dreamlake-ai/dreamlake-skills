# Import a library or a scene into a Bundle

```bash
dl bundle info <ns>/<bundle>
dl bundle import-library <ns>/<library> --map migration/map.yml --dry-run
dl bundle import-library <ns>/<library>
dl bundle import-scene <ns>/<scene> --to '<ns>/<bundle>#<entry>'
```

Choose the import that matches the source. Use a
[shadow import](../reference/docs-bundles-migration.md#shadow-import-then-cutover)
unless the user specifically asked to switch readers immediately.

## Verify the import

1. Match the source, target and existing import records. Reuse a matching
   import. If the name belongs to a different project, resolve that conflict
   before importing. For multiple items review the map and batch with
   `dl bundle import-library --help` or `dl bundle import-scene --help`.
2. For another server, use the configured
   [source profile](../reference/docs-bundles-migration.md#import-from-a-different-server).
   Keep credentials out of logs. Consider a
   [server-side import](../reference/docs-bundles-reference.md#server-side-import)
   for large collections.
3. Record the status of each source, new versions and excluded paths. Exclude
   files only as requested. If interrupted, resume the same import. Check the
   map and exclusions if the report lists unexpected omissions.
4. Compare `dl bundle versions <ns>/<bundle> --json` and
   `dl bundle entries <ns>/<bundle>` with the original assets and history.
   Check `importedFrom` on the new versions and reopen the original.
5. [Pull](pull.md) the full snapshot and [check individual entries](check-and-deps.md).
   Narrow broad file selections. Compare hidden files and previews with the
   source. Resolve missing files before you [publish](publish.md). Restore
   [pinned consumers](use.md) from a clean checkout.

## Switch readers

Review [access after cutover](../reference/docs-bundles-migration.md#access-after-the-cutover)
with the user. Identify affected links and test the new access as an intended
reader. Only change visibility or share links when authorized.

For an explicitly requested switch, show the selected sources and run
`dl bundle cutover <ns>/<bundle> --json`. Scope partial switches with
`--source`. Report switched sources, remaining shadow imports and aliases.
If a source is missing or claimed elsewhere, check the import record and name.
Leave unrelated Bundles and original data intact.

For a write rejected with `migrated_to_bundle`, use the named Bundle.
For a rollback, check subsequent releases and follow
[Undo](../reference/docs-bundles-migration.md#undo).

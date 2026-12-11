# Rename, move and reorder

Rename changes the title, keeping slug, path and ID. Move changes placement or
slug explicitly, keeping the ID, and atomically updates descendant paths.
`--if-match` supplies the current revision; read it again after each operation.

```bash
dl tasks rename vault/entries/write-recovery --title 'Recover interrupted writes' --if-match REV_BEFORE_RENAME
dl tasks move vault/entries/write-recovery vault/entries/recovery --if-match REV_BEFORE_MOVE
dl tasks reorder vault/entries --children 'TASK_ID_RECOVERY,TASK_ID_READ' --if-match PARENT_REVISION
```

Reorder supplies the full existing child-ID array in the desired order; it does
not add or remove membership. Moves reject cycles and collisions and are bounded
to 1,000 descendants; soft-deleted paths stay reserved for restoration. On
conflict read the current parent rather than overwriting concurrent edits.
Cross-references belong in Memos, not in structure. See
[rename, move and reorder](../reference/cli-tasks.md#rename-move-and-reorder).

`tasks move` changes placement within a Project. To change the owning namespace,
follow the `projects` action of `dreamlake-cli`. A successful streaming Project
transfer preserves Task identity, paths and event history. See
[the contract](../assets/tasks-contract.md#whole-project-transfer).

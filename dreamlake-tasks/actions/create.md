# Create folder-like tasks and subtasks

[Look for the same outcome](resume.md) before adding a task. Keep the check
that would establish success in the blurb or a linked Memo.

Parents must already exist; `add` does not create missing ancestors, so create
them first. These tasks need no Memo content.

```bash
dl tasks add vault --kind workstream --title 'Vault' --blurb 'Credential management'
dl tasks add vault/entries --kind stage --title 'Entries' --blurb 'Entry lifecycle'
dl tasks add vault/entries/write-recovery --title 'Write recovery' --blurb 'Safely retry writes' --to-json
dl tasks list vault --tree --to-json
```

The `--kind` default is in
[set scope once per session](../reference/cli-tasks.md#set-scope-once-per-session).
The create response returns stable IDs and
revisions: persist the IDs for API and evidence links, use readable paths only
for lookup, and use the returned current revision for edits. Paths are
project-unique and at most 32 levels deep; each task has one structural parent
and roots have none. See
[create tasks](../reference/cli-tasks.md#create-folder-like-tasks-and-subtasks).

---
name: dreamlake-runbooks
description: Find a written runbook in a repository, Project or Memo, follow it step by step and stop where a person is needed; write a new runbook or correct one after a run.
---

# DreamLake Runbooks

Use when the user names a procedure ("release this to the client", "follow the
deploy runbook") or asks to write one down. A runbook is a Markdown file or a
Memo with numbered steps. It needs no special type or schema.

| Request | Action |
| --- | --- |
| Do something that has a runbook | [Follow](actions/follow.md) |
| Write a runbook, or fix one after a run | [Write](actions/write.md) |

Use `dreamlake-memos` to read and edit Memos and `dreamlake-cli` for setup.
Terraform stacks link to their runbook with `dreamlake-lakeshore`.

## Canonical source

Commands: https://cli.dreamlake.ai. Memos: https://docs.dreamlake.ai/notes.
The runbook itself is the source for its procedure.

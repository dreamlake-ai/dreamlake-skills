# Pick up a task

```bash
dl tasks --help
dl tasks list --tree --json
dl tasks show "$TASK_ID" --id --json
dl tasks notes list "$TASK_ID" --id --json
dl tasks events list "$TASK_ID" --id --json
```

1. [Set scope](../reference/cli-tasks.md#set-scope-once-per-session). Use the first
   two commands to find the intended outcome. Set `TASK_ID` from the result.
   Confirm the parent and Project. If the request names a task, prefer its ID.
   On an access error, check scope and permissions before concluding it is
   absent. [Create](create.md) only for a distinct outcome. Skip tracking for
   a one-off question unless the user asks for a record.
2. [Read the task](status.md), [Memo links](note-links.md) and [events](events.md).
   Read just the linked section that defines success. Find the latest verified
   result and next step. If a similar title describes different work, use the
   outcome to choose. Ask when the choice would affect someone else's work.
3. For authorized changes, record a meaningful [milestone](lifecycle.md).
   Leave a short blocker and the next action while blocked. Link lasting
   evidence for a result. Use a [Memo link](note-links.md) for design or
   acceptance criteria. Never infer acceptance from a link or from a test.
4. Before closing, check the requested result where the user will see it.
   If the request includes shipping, verify the release. Record actual timing
   and status separately. Read back the same ID and report the outcome and
   evidence. If a write conflicts, reconcile the newer revision first. For
   uncertain delivery, check event history before retrying the exact event.


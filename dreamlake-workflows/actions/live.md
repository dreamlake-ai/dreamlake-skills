# Show work as it runs

Use the [streaming guide](https://docs.dreamlake.ai/workflows/stream).
For a spec to run later, use [design](design.md). For a past conversation,
use [recover](recover.md).

1. Identify the namespace and workflow. For a read, find the session and
   check its title and time. For a write, verify the target and the user's
   request. If they want code only, give them code and stop.
2. Choose the interface the user has. Check the installed version or offered
   tools first. If the feature is missing, report that limit.
   - **Python** or **TypeScript** — open the corresponding SDK example in
     the guide. Start a session in the program. Keep the work independent
     of network delivery. Finish the session even on error.
   - **CLI** — check `dl workflow live --help`. Use `list` and `show` to
     find a run, then `watch` to follow it. Use `start` for a new session
     and `append` for updates.
   - **MCP** — check the [tool schemas](https://docs.dreamlake.ai/mcp#live-workflows).
     Read with `list_live_workflows` and `get_live_workflow`. Use
     `start_live_workflow` and `append_live_workflow` for your own work.
     For a requested message, pause, resume or stop, use
     `control_live_workflow`. Follow the client's approval rules.
3. Title each node with the work it does, such as **Check image sizes**.
   Give the prompt two levels. Summarize the goal in one line. Put the
   constraints and success test in the detail. Omit private instructions,
   credentials and raw transcripts.
   One agent that takes several streams in turn, and needs what it learned
   before: one agent node per objective, the same `stageOf`. Calls that share
   nothing: separate agents, no `stageOf`.
   For a function, record each invocation separately. Finish the same
   node even if the call failed. Use a bundle method only when the caller
   knows the bundle, exact version and method. Otherwise record a bare
   function. Check a supplied pin against the [bundle release guide](https://docs.dreamlake.ai/bundles/publish).
   Preserve the exact release tag or snapshot number. If the pin is
   invalid, report the reason before recording. Never infer a function
   name from the entry or backend. Appending a UDF records a call.
   It cannot execute a method.
   With client and server support, attach one reviewed result picture
   from that workflow. Check pixels and caption for secrets first.
   Scrub TypeScript inputs yourself. If a picture upload fails, keep
   the call, omit the picture and report the warning.
4. Update one progress bar per node. Use a fraction for a known total or
   action text while the total is unknown. Connect a named output to its
   producer. Show the result, such as **3 small images**, with a table or
   a reviewed image. Link large results where readers have access.
5. After an uncertain append, retry the same batch with its original
   `ref`. Read back the session. Check the outputs and final state.
   Report the canvas link and any missing updates.
   If an older server explicitly rejected the entire batch for unknown
   UDF fields, omit the bundle details and picture and use a new batch ID.
   For controls, check the program's reply. If the request is still pending, say so.

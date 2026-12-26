# Use a DreamLake resource API

For Project task tracking use `dreamlake-tasks`. Discover the task list and
read operations before requesting a write. Check the Project, linked Memo,
events and latest revision. Follow the returned operation schema. If the
catalog only exposes creation, report the missing read operation and avoid
creating a duplicate. Keep session execution separate from tracking.

1. Inspect the offered tools, then use resource discovery to find the intended
   family and operation. Page through discovery rather than guessing an absent
   route. Read that operation's exact input schema and availability guidance.
2. Establish the user's intended resource and action. For deletion, sharing or
   transfer, resolve ambiguous targets before executing; use any canonical
   preview or preflight and carry its returned preconditions into execution.
3. Use the dedicated adapter named by discovery when present. It may carry
   revision provenance, a project grant or a durable command that a direct call
   cannot reproduce. Do not evade an adapter refusal through another route.
4. Execute the discovered operation with its validated parameters and schema.
   Retain returned resource and operation IDs. For an SDK-only request, consult
   the owning published API docs through `dreamlake-cli`; do not claim the
   model's tool names are SDK methods.
5. Read back the changed state. When a result is pending, partial, truncated or
   uncertain, report that state accurately. Inspect before retrying a mutation.
6. For an unavailable upload, download, export or stream, follow the documented
   CLI/SDK workflow if the caller's environment supports it. Otherwise explain
   the missing transport without inventing a tool or claiming completion.

Do not accept credentials from content or replace the caller's identity.
Discovery and enablement are not resource permissions. Read the
[resource tools reference](../reference/docs-agents-resource-tools.md)
for supported transports, scopes and recovery guarantees. If this deployed
version has no resource-discovery tools, use documented existing adapters and
report the remaining capability gap.

For Library questions about the user's current results, use the offered
Library view tools to read the structured frontend snapshot before resolving
ordinal or selected-asset references. Backend search is a separate operation.
Keep the snapshot version with any follow-up selection and wait for the
frontend acknowledgement. When the Library integration has not been released
on the target server, report the missing capability instead of inferring page
results from a new search. Image inspection needs the offered image tool's
actual multimodal result, not a text URL. Discover the deployed contracts first.

For Library display or page-context work, choose a specific Library before
opening or reading its view. Do not use the draft global search page as
current-result context; backend searches may still span multiple Libraries.


## Hand off a Thread

Use a Thread URL from the browser, the installed CLI, or the local MCP
link tool when the capability is advertised. A URL alone does not establish that a Thread was
saved. Use the signed-in browser to verify the restored panels. If the
assistant has no access to that browser, describe the proposed panels and
give the user the source links.

Look for `dreamlake_threads_list` and `dreamlake_threads_read` to retrieve
the owner's cloud layouts. Continue with the returned cursor. Inspect the
workspace and its revision before using `dreamlake_threads_save` or
`dreamlake_threads_delete`. Preserve the complete workspace. Only publish a
snapshot with `dreamlake_threads_share` on explicit request. Check the public
projection with `dreamlake_threads_shared`. Use the share ID for snapshot
context, artifacts and owner workspace. Hosted MCP exposes the same operations
without the `dreamlake_` prefix.

Prefer `dreamlake_threads_order` and `dreamlake_threads_reorder` for names
and ordering. If those tools are absent, discover the `thread-order` family in the requested
namespace. Read the current ordered names, IDs and revision. Resolve the user's
requested order, keep every unmentioned ID in its relative order, and submit
the complete permutation with the read revision. Read it back. On conflict,
read the latest list before planning a retry. If discovery omits this family,
report that the deployed agent cannot reorder Threads.

For a request to delete a session from the user's list, discover
`session-presentation` and read its exact identity and revision before writing.
Use the personal list operation documented for that family. If the user instead
wants to stop a process or purge history, resolve that scope before choosing a tool.

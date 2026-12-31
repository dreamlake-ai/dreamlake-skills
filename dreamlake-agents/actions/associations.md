# Organize sessions and agents

1. Read the offered association tool schemas. For a CLI or SDK request,
   use the session-links action of `dreamlake-cli` and the
   [agent commands guide](../reference/cli-agents.md).
2. Start with `dreamlake_associations_list` on the exact folder or Bindr
   to discover its linked sessions and agents. To find where a session
   or agent appears, list that item in its own namespace. Follow the
   returned cursor. Keep inaccessible results distinct from an empty list.
3. If the user requested a change, resolve both full IDs and namespaces.
   Check the selected project against the caller's grant. Respect the
   active namespace restriction, including on the target. Use the saved
   session or agent definition as the subject and the folder or Bindr as
   the target. Resolve ambiguous names before writing.
   Keep contributing session links separate from conversation access.
   Do not start local sync, import an export or change visibility to make a
   relationship appear.
4. Use the offered `dreamlake_associations_add` or
   `dreamlake_associations_remove` for that pair. Read both sides back.
   If the result is uncertain, inspect the links before retrying.

A request to organize work gives no authority to share a session, upload its
history, run an agent or attach a folder as instructions. On a denial, report
the missing access. When the tool is absent, check the
[resource tools guide](../reference/docs-agents-resource-tools.md) and report
the capability gap. Never substitute project grants or another identity.

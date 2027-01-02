<!-- generated from https://docs.dreamlake.ai/mcp.md at 0.1.472 bb8f1b056; do not edit -->

# MCP

  One endpoint turns your DreamLake into tools for any MCP client — Claude,
  ChatGPT, Cursor, or your own agent. Authenticated with the token you already
  have; every call runs as you.

```
https://mcp.dreamlake.ai/mcp
```

Read and write tools, each authorized by your own DreamLake permissions. Your
client's tool list is the live catalog. Source: [dreamlake-ai/dreamlake-mcp](https://github.com/dreamlake-ai/dreamlake-mcp).

## Install with an agent

Paste this to a local agent (Claude Code, Codex, Cursor) — it installs and
verifies the server for you:

```text
Install the DreamLake MCP server into this client and verify it.
It's a remote Streamable-HTTP MCP server at https://mcp.dreamlake.ai/mcp,
authenticated with my DreamLake token as a bearer header.

1. If the DreamLake CLI is missing, install it:
   curl -fsSL https://dl.dreamlake.ai/install.sh | bash
   Check the active profile with `dl auth status`.
2. Register the URL using the client’s OAuth flow or its bearer-token environment
   option. For a client that saves an explicit Authorization header, explain
   that the client configuration will contain the token.
3. Reconnect, call `whoami`, and list the tools I now have.
```

## Install manually

**Claude Code**

```bash
claude mcp add --transport http dreamlake https://mcp.dreamlake.ai/mcp \
  --header "Authorization: Bearer $(dl auth token)"
```

**Codex OAuth**

OAuth (auto-renews):

```bash
codex mcp add dreamlake --url https://mcp.dreamlake.ai/mcp
codex mcp login dreamlake
```

**Codex bearer token**

The configuration stores the variable name. Refresh the variable in the environment that starts Codex when the token expires:

```bash
export DREAMLAKE_TOKEN=$(dl auth token)
codex mcp add dreamlake --url https://mcp.dreamlake.ai/mcp \
  --bearer-token-env-var DREAMLAKE_TOKEN
```

**ChatGPT / web Claude**

Add a **custom connector** (ChatGPT) or **custom MCP server** (claude.ai) with
this URL — a DreamLake sign-in window does the rest (OAuth 2.1, no token to paste):

```
https://mcp.dreamlake.ai/mcp
```

**Cursor / mcp.json**

```json
{
  "mcpServers": {
    "dreamlake": {
      "url": "https://mcp.dreamlake.ai/mcp",
      "headers": { "Authorization": "Bearer ${DREAMLAKE_TOKEN}" }
    }
  }
}
```

**Any HTTP client**

```
URL:     https://mcp.dreamlake.ai/mcp
Header:  Authorization: Bearer <your-dreamlake-jwt>
```

A full [API token](https://docs.dreamlake.ai/api-tokens) also works as the bearer. It has a name and an end
date, and you can revoke it. A limited token cannot use the tools.

`dl auth token` prints a JWT for your login; bearer tokens expire
(`401`), so refresh the credential used by your client after `dl login`. OAuth sign-ins —
ChatGPT, web Claude, `codex mcp login` — refresh automatically. Then call
`whoami` to confirm.

## Tool UIs

Some tools ship their own UI: on a host that supports **MCP Apps (MCP-UI)**, a
tool returns a self-contained HTML view (`text/html;profile=mcp-app`) the host
renders inline — e.g. ChatGPT shows `memos_list` as a card wall instead of raw
JSON. Still rolling out; tools without a view just return structured data.

## Tools

The read and write lists show examples. Your client's tool list has every
tool the server currently offers.

### Read

- **Identity** — `whoami`
- **Memos** — `memos_list` · `memos_search` · `memos_read` · `memos_sections`
- **Sources** — `sources_list` · `sources_read` · `sources_browse` · `sources_stat` · `sources_file_read`
- **Projects** — `projects_list` · `projects_read` · `projects_access` · `projects_audience` · `projects_grants`
- **Hosts** — `hosts_list` · `hosts_read` · `hosts_lifecycle` · `hosts_metrics` · `hosts_check`
- **Jobs & runs** — `jobs_list` · `jobs_read` · `runs_list` · `runs_read` · `runs_logs`
- **Workflows** — `workflows_list` · `workflows_read` · `workflows_runs_list` · `workflows_run_read` · `workflows_run_logs`
- **Live workflows** — `list_live_workflows` · `get_live_workflow`
- **Pipelines** — `pipelines_list` · `pipelines_read` · `pipelines_versions` · `pipelines_version` · `pipelines_version_nodes` · `pipelines_version_node`
- **Artifacts** — `artifacts_list` · `artifacts_read` · `artifacts_history` · `artifacts_meta`
- **Datasets & episodes** — `datasets_list` · `datasets_read` · `episodes_list`
- **Bindrs** — `bindrs_list` · `bindrs_read` · `bindrs_project_list`
- **Namespaces** — `namespaces_list` · `namespace_stats`

### Write

- **Memos** — `memos_create` · `memos_write_body` · `memos_patch_body` · `memos_section_replace` · `memos_section_delete` · `memos_update_metadata` · `memos_tag_version`
- **Catalog** — `projects_create` · `projects_update` · `datasets_create` · `datasets_update` · `datasets_add_bindrs` · `episodes_create` · `episodes_update` · `bindrs_create` · `bindrs_update` · `bindrs_tag_node` · `bindrs_mount_resource`

### API tokens

`api_tokens_list` · `api_tokens_revoke` · `api_tokens_create_link` list and revoke
your [API tokens](https://docs.dreamlake.ai/api-tokens), and return a Settings link to create one. They never
show a token. They need your login, not an API token.

### Assistant connections

`assistant_connections_get` · `assistant_connections_change` read and tighten your
personal connection settings. This server has no tool that reads or sends your Gmail
or Slack messages, or that confirms an app action or reads its receipt. See
[Assistant connections for agents](https://docs.dreamlake.ai/agents/assistant-connections#mcp).

### Business writes

Each operation uses your login and checks your permissions. Your client
may ask for approval before it sends a request.

- **Memos** — `memos_create_with_visibility` · `memos_change_settings` · `memos_delete` · `memos_set_share_link` · `memos_rotate_share_link` · `memos_revoke_share_link` · `memos_revoke_share_access`
- **Projects** — `projects_create_with_access` · `projects_change_settings` · `projects_set_access` · `projects_set_grant` · `projects_revoke_grant`
- **Datasets & episodes** — `datasets_rename` · `datasets_delete` · `datasets_remove_bindrs` · `episodes_create_with_settings` · `episodes_change_settings`
- **Bindrs** — `bindrs_change_visibility` · `bindrs_attach_member` · `bindrs_mount_with_grant`
- **Workflows** — `workflows_create` · `workflows_update` · `workflows_delete` · `workflows_trigger` · `workflows_approve_run`
- **Live workflows** — `start_live_workflow` · `append_live_workflow` · `control_live_workflow`
- **Pipelines & runs** — `pipelines_create` · `pipelines_update` · `pipelines_delete` · `runs_cancel`

DreamBot runs them only under your DreamBot permissions. See
[DreamLake MCP business writes](https://docs.dreamlake.ai/agents/assistant-connections#dreamlake-mcp-business-writes).

## Live workflows

Use these tools to [show a program as it runs](https://docs.dreamlake.ai/workflows/stream). Use
`workflows_create` for a WorkflowSpec and `workflows_trigger` to run one.

Pass `namespace` to each tool. Include the workflow `name` for all calls
except `list_live_workflows`. For writes, give the session ID in `session`. Choose
`live_` followed by 8 to 40 lowercase letters or digits for a new session.

### Find a run

- `list_live_workflows` returns previews. Use `page` and `pageSize` to
  browse them.
- `get_live_workflow` lists sessions for one workflow. Add `session` for
  a snapshot. Add `history: true` as well to read batches.

### Report work

- `start_live_workflow` opens a session. You can set a `title` and
  `description`. Reuse the session ID on retry.
- `append_live_workflow` takes a batch `ref` and an ordered `events`
  array. End the run with a `session` event.
- `control_live_workflow` takes `ref`, `at` in epoch milliseconds and a
  `verb`. Use `message` with `text`, or use `pause`, `resume` or `stop`.
  Set `node` to address one agent.

Send [function calls](https://docs.dreamlake.ai/workflows/live#record-a-function) as `node` events
with `kind` set to `udf`. Each call gets a new ID. Include `bundle`,
`version` and `method` together if known. Use `result` only for one
reviewed image already stored in the workflow. The tool cannot upload
a file or execute a method.

For example, after you start a session, send these arguments to
`append_live_workflow`. Substitute your namespace, name and session ID.
Use the current time in milliseconds for `at`.

```json
{
  "namespace": "acme",
  "name": "tool-check-mcp",
  "session": "live_widths01",
  "ref": "d1db93aa-09b5-46a3-bd97-46aba0ff2fe8",
  "events": [
    {
      "op": "node",
      "at": 1700000000000,
      "id": "check",
      "set": {
        "kind": "agent",
        "title": "Check image widths",
        "status": "working"
      }
    }
  ]
}
```

Read the snapshot and look for `nodes.check`. To read more history, pass
`next` as `after` until `next` is null. If `complete` is false, some
events are missing from storage.

Choose a unique `ref` for each batch or control. Use 8 to 64 letters,
digits, underscores or hyphens. If you lose the reply, send the same
arguments again. The server recognizes the last 500 batch references
in the session.

DreamBot uses your business write permissions. After approval, read
the session again. A successful control call records a request. Check
`acts` for the program's [reply](https://docs.dreamlake.ai/workflows/stream#ask-for-a-change).

  Call a chat model with your DreamLake token instead of a provider key.
  Give DreamLake access to a bucket or service, then use it from a Source.
  The full DreamLake CLI the read tools mirror.

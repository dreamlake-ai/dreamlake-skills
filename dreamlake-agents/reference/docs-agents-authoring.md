<!-- generated from https://docs.dreamlake.ai/agents/authoring.md at 0.1.422 969639ed4; do not edit -->

# Authoring agents

Agent definitions support inline Markdown or a main instruction memo with
optional skill memos and folders. CLI and SDK availability depends on the
installed client version; see the linked client documentation below.

An agent is a runnable with `kind: "agent"`. Creating one saves a definition;
it does not create a session or execute its instructions. Open **Agents** to use
the same list and document layout as Memos. The document opens read only.
Choose **Enable editing** before changing it; ordinary typing never unlocks it.
Local edits renew a ten-minute editing window in the current browser tab.
**Lock editing** closes that window immediately. Expiration preserves unsaved drafts.
The editor uses a visible caret and focus outline.

To link the definition in Chat or a Memo, choose `:agent` and select it by
name. The [reference](https://docs.dreamlake.ai/memos/linked-items#chat-and-memo-references) keeps
the namespace and full agent ID. Readers open the definition without running it.

The agent view described in [Agent files](#agent-files) is unreleased: it needs
a server that serves `definition-files`. The file tree in the right sidebar
lists `README.md`, `PROMPT.md`, each skill and `agent.json`; selecting one
switches the document on the left. A nonempty README opens first; otherwise the
prompt opens. Below the tree, the table of contents follows the open document.
The sidebar also shows arguments with type badges, execution settings, and
Spec, Tasks, Access and Try it views. Spec contains the name, description,
runtime configuration and instruction sources as JSON, preserving nested values.
Save definition fields with **Save**. Memo-backed instruction edits synchronize
independently; changing their memo reference waits for pending edits to sync.

Agents created in the UI start with a main instruction memo. When creating an
agent inside a project, its main memo is filed there too. Existing inline agents
remain directly editable without an editor-conversion step. On narrow screens,
the details follow the document in the same scrolling surface.

Use a main instruction memo plus optional skill memos or project folders when
instructions should be reusable. The runnable stores references, not copies of
private memo bodies. Draft execution resolves readable memos when selected. Published execution uses the captured prompt and skill content from its immutable release. Both paths check current access; a release does not preserve a revoked permission.

## Create through the resource API

Send an authenticated `POST /namespaces/{namespace}/runnables` with:

```json
{
  "name": "Reviewer",
  "module": "agents",
  "qualname": "reviewer",
  "kind": "agent",
  "projects": ["example-project"],
  "content": {
    "instructionNoteId": "0123456789abcdef01234567",
    "skills": [
      { "kind": "note", "id": "123456789abcdef012345678" },
      { "kind": "folder", "id": "23456789abcdef0123456789" }
    ]
  },
  "metadata": {
    "agent": {
      "runtime": "builtin-v1",
      "tools": ["dreamlake_notes_read"]
    }
  }
}
```

Replace example IDs with actual memo IDs and project folder node IDs. Sources
must be readable by the caller and belong to the runnable's namespace. At most
20 distinct skill references are accepted. Folder expansion is deterministic
and bounded: at most 20 folders, 200 children per folder, 50 distinct memos and
16,000 combined instruction characters. Empty main instructions cannot run.

For inline instructions, omit `content` and supply a `markdown` string instead.
Both sources cannot be populated together. Project filing and runnable creation
are atomic: failed filing leaves no new runnable. Existing project members can
read filed agents; write members can edit them through their inherited access.

## Read, update, archive and delete

| Request | Behavior |
| --- | --- |
| `GET /namespaces/{namespace}/runnables?kind=agent` | Paginated agent catalog; archived entries are excluded by default. Add `includeArchived=true` to include them. |
| `GET /namespaces/{namespace}/runnables/{id}` | Read an accessible definition, including its `updatedAt`. |
| `PATCH /namespaces/{namespace}/runnables/{id}` | Update supplied fields. Include `expectedUpdatedAt` from the read to reject a concurrent change with HTTP 409. |
| PATCH body `{ "archived": true }` | Hide from ordinary discovery while retaining the definition, filings and history. |
| PATCH body `{ "archived": false }` | Restore discovery. Other edits do not automatically restore an archived agent. |
| `DELETE /namespaces/{namespace}/runnables/{id}` | Soft-delete the runnable and remove its project filings. Immutable version history remains. |

To replace inline instructions with references, patch both `content` and
`markdown: null`. To switch back, patch `content: null` and the new `markdown`.
Metadata updates replace the supplied metadata object, so retain unrelated keys
when editing `metadata.agent`. Renaming a filed agent updates its filing names;
a name collision rejects the entire change.

The Agents list supports archive, restore, confirmed deletion and dragging an
agent to the saved sidebar. A project can create an agent from its add menu.
In the built-in prompt, `/agent` and `@agent` open the definition picker;
`/agents` opens the agent list. Selecting a built-in definition prepares a prompt; sending
that prompt starts its run. Hosted definitions instead show **Launch on host**.
The built-in assistant can also create definitions and operate resource APIs;
see [Resource tools](docs-agents-resource-tools.md). CLI and TypeScript examples live
in the [CLI agent guide](https://cli.dreamlake.ai/agents); Python 0.55.0 examples are in the
[SDK runnable API documentation](https://github.com/fortyfive-labs/dreamlake/blob/5f4c36dd4da43bb854152b90c3709a7979836bcb/docs/api/runnables.md).

## README and whole-agent releases

Saving a linked prompt or skill changes the draft. If the agent already has
a release, new runs keep using that release until someone publishes the draft.

**Who can publish?** You can publish with write access to the agent or to a
project that contains it. You also need to be able to read its source memos.
Someone who can edit just the prompt can contribute a change and send it to a
project writer for release.

**Share the review.** Save your edits and wait for the memos to sync. Open
**Versions** and copy the page address. The link opens the release controls
for that agent and respects the recipient’s access. Select the active release
and open **Changes** to compare it with the draft. In a terminal, use
`dl agents diff <agent> --namespace <workspace>`.

**Publish the draft.** Choose **Publish draft** and check which release is
marked active. Select the agent again with `/agent` to try it in a new chat.
An existing run keeps its original version. If you’re using a read-only
assistant, open the release link yourself.

The **README** view edits or imports Markdown stored in `metadata.readme`.
Document the agent's goal, constraints and loop harness there. It is independent
of the prompt: `{{prompt}}` within an explicit README is literal text, not an
interpolation directive. A legacy README containing only `{{prompt}}` is treated
as absent, so the prompt opens instead. Keep the README outside `metadata.agent`,
whose keys configure the runtime. **Prompt** displays the instruction source as
text, including Markdown syntax.

An immutable release includes the name, description, README, inline or
memo-backed prompt, argument and tool configuration, channel, metadata,
executable source-version reference, and the resolved instruction/skill content
with each memo's revision and hash. Folder membership is captured at publication.
The referenced memos are individually coherent reads; publication does not lock
all collaborative documents into a simultaneous cross-document transaction.

Release identity is SHA-256 of the canonical whole definition. Optional labels
are display names, not unique identifiers. Publishing identical content reuses
the original immutable release and its label. `publishedDefinitionVersion` is
the active release pointer. Existing `latestVersion` and `/versions` retain their
original executable-source SHA-256 meaning.

| REST surface, under `/namespaces/{namespace}/runnables/{id}` | Behavior |
| --- | --- |
| `GET /definition-versions?page=1&pageSize=20` | Bounded history summaries, without prompt bodies. |
| `POST /definition-versions` | Publish and activate the saved draft. Body: `{"expectedUpdatedAt":"<timestamp from GET>","label":"v1"}`. Label is optional. |
| `GET /definition-versions/{hash}` | Read the frozen definition and prompt after current source-access checks. |
| `POST /definition-versions/{hash}/activate` | Activate an existing release. Body: `{"expectedUpdatedAt":"<timestamp from GET>"}`. Preserves the draft. |

Publish and activate reject stale timestamps with HTTP 409. After an uncertain
write, read the head and history before retrying. **Activate release** provides
rollback without rewriting history or replacing a newer draft. Missing,
deleted, or inaccessible source memos prevent release detail reads and execution;
there is no fallback to the draft. Credentials and permissions remain live and
are not captured as historical authority. The captured definition is capped at 1 MiB.

`GET /agent/definitions?namespace={namespace}` defaults to published releases,
with draft compatibility for agents that have never been published. Add
`view=draft` to inspect drafts. `/agent/chat` accepts an `agentDefinition` with
`id`, catalog `revision`, optional `version` (`draft` or a full release hash),
and `arguments`. Runs retain the selected version and resolved arguments;
subsequent draft edits or activation changes cannot repoint a pinned run.

GraphQL remains read-only: `Runnable.publishedDefinitionVersion` identifies the
active release, and `agentDefinitionVersions(namespaceSlug, id, page, pageSize)`
returns bounded history summaries. Frozen bodies use the authorized REST detail
route. Built-in resource tools discover the same REST schemas. The local MCP
adapter offers `agent_definition_versions`, `agent_definition_version_get`,
`agent_definition_publish`, and `agent_definition_activate`; these do not start
an assistant turn. TypeScript, CLI and Python adapters use the same CAS contract.

## Agent files

Open the file tree to see the files that make up the agent. The table shows
where each file gets its contents.

| File | Stored as | Purpose |
| --- | --- | --- |
| `README.md` | `metadata.readme` | Documentation for people. Never sent to the model. |
| `PROMPT.md` | `content.instructionNoteId`, or inline `markdown` | The prompt entry: every run starts with this text. |
| `skills/<name>/SKILL.md` | one memo per entry of `content.skills`; folders are expanded | Skill text, appended after the prompt entry in order. |
| Other relative paths | `content.files` memo references | Supplementary documents kept out of the runtime prompt. |
| `agent.json` | name, description, `metadata.agent`, channel, references | Configuration. |

To link supplementary documents, set `content.files` to an array of entries
such as `{"path":"docs/guide.md","memoId":"<memo ID>"}` alongside
`instructionNoteId`. Paths are relative, may include folders, and cannot
overlap the generated README, prompt, configuration, or skill paths. The
agent and the referenced Memos retain their own permissions. A release captures
the text, revision, and hash for each file, so later Memo edits leave it intact.

Agents created in the UI start with a README that names the agent. The prompt
entry is its own file so that skills can change without the prompt changing.
A skill uploaded with [`dl agents push`](https://cli.dreamlake.ai/agents) is
shown under its directory name, recorded in `metadata.package.skills`; other
skills are shown by memo ID. A skill memo's attachments under `references/`,
`scripts/` and `assets/` appear beneath the selected skill with their relative
paths. DreamLake stores those files and never executes them; the built-in
runtime receives the prompt and skill text only.

`GET /namespaces/{namespace}/runnables/{id}/definition-files?version=draft`
returns these files with their text for the draft; pass a full release hash as
`version` to read a release. The response also carries `definitionVersion`, the
hash that publishing this content would produce, so equal values mean identical
definitions. Reading requires the same access as the agent and its source
memos. A draft whose instruction memo is empty or unreadable returns the same
error as publishing it would.

### Protection and convention

Each file carries a `guard` naming what the server enforces for it:

| `guard.kind` | Applies to | Enforced rule |
| --- | --- | --- |
| `immutable-release` | every file of a release | A release never changes. |
| `memo-permission` | a draft prompt or skill backed by a memo | Editing needs write access to that memo. |
| `agent-permission` | draft README, inline prompt and configuration | Editing needs permission to update the agent. |

`guard.writable` says whether the caller may edit that file now. The response
lists separately, under `conventions`, what is **not** enforced:

- The file names are display paths. Nothing stores or checks them.
- Keeping the prompt entry apart from skills is not a write barrier. Anyone who
  may edit both memos may change either. To let someone change skills but not
  the prompt, give them write access to the skill memos only.
- Skill attachments are stored, not executed, and are not captured in a release.

**Enable editing** in the agent view prevents accidental typing in one browser
tab. It is not a permission.

### Compare versions

In **Versions**, select a release and open **Changes** to compare it with the
draft or with another release. The comparison is per file and uses the same
inline marks as memo text changes. Skills are matched by memo, so renaming a
skill directory is one changed file. `dl agents diff` prints the same
comparison. Both read `definition-files` for the two versions; there is no
separate diff endpoint.

Releases published before this view keep their IDs and content. Their skills
are separated from the prompt by checking each recorded memo hash against the
captured text. When a release's hashes do not allow that, `combined` is true
and `PROMPT.md` holds the whole captured instruction text. Attachments are not
part of any release and are not compared.

## Launch on a configured host

Optional top-level metadata fields select an existing session runner and its
working environment. `metadata.agent.runtime` selects the runtime:

```json
{
  "host": "0123456789abcdef01234567",
  "isolation": "worktree",
  "workingDirectory": "/workspace/project",
  "agent": {
    "runtime": "codex",
    "arguments": [{"name": "topic", "type": "string", "required": true}]
  }
}
```

`host` is the ID of an owned runner registered by `dl sessions serve`, selected
by hostname and Unix user in the UI. Supported configured runtimes are `codex`
and `claude`; the runner must advertise the runtime, isolation and tmux mode.
Isolation is `repo` (default), `worktree`, or `pod`. A working directory must be
absolute and cannot contain `.` or `..` path segments. If omitted from the
definition, enter it at launch. A definition-fixed directory cannot be overridden.
No host means the existing built-in launch path. A configured but unavailable
host never falls back to another machine or runtime. Host selection does not
provision infrastructure. Native runtimes do not accept built-in tool allowlists
or workflows; those configurations are unavailable rather than silently ignored.

`POST /agent/definitions/launch` accepts `namespace`, a `definition` selection
(`id`, catalog `revision`, optional `version`, and typed `arguments`), a UUID
`requestId`, optional `workingDirectory`, and `permissionLevel` (`read-only` or
`workspace-write`). The selected immutable release controls the host and runtime
when a published version is selected. Source access and revision checks precede
the command; the existing session queue checks active personal ownership and
runner capabilities. Organization access alone does not authorize a runner.

The response contains a session command receipt. **Refresh launch status** reads
that command; a queued receipt is not proof that the process has started. Retry
an uncertain response with the same request ID and unchanged inputs. The queue
uses `agent-definition:<requestId>` as its idempotency key. Choose a new definition
selection only when intentionally starting a separate launch. The UI defaults
to read-only permissions and offers workspace write explicitly.

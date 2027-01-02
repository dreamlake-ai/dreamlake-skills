<!-- generated from https://cli.dreamlake.ai/agents.md at 0.229.0 ca54989a; do not edit -->

# Agents

Use [folder and Bindr links](https://cli.dreamlake.ai/projects#link-sessions-and-agents-to-folders-and-bindrs)
to keep an existing agent definition with your project materials. A link leaves
the prompt, tool permissions and published version unchanged.

## Chat with the built-in agent

Available in CLI 0.119.0 and later. `dl agent` is an alias of `dl agents`.
Use `chat` for the same server-owned agent used in the browser; definition
commands such as `create`, `list` and `edit` keep their existing behavior.
`dl sessions chat` uses the same handler and options.

```bash cli-help="agents chat"
# Interactive conversation; /exit or Ctrl+D leaves it.
dl agent chat
# One request, with streamed answer and tool receipts.
dl agent chat "Search my workspace for rope assets"
# Chat with one of your team's agents instead of the built-in one.
dl agent chat --namespace my-team --agent my-reviewer "Review this run"
# Continue the conversation ID printed by a previous turn or the browser URL's s parameter.
dl agent chat --conversation <id> "Read the first result"
# One UTF-8 request from a file or pipe, with JSON events on stdout.
dl agent chat --file request.txt --json
printf '%s' 'Search my workspace for rope assets' | dl agent chat --json
# The request file identifies the Source namespace/ID, prefix and relative path.
# Allow changes to that explicit target, matching the browser tool-changes toggle.
dl agent chat --extensions --tools-write --file source-request.txt --json
```

Each positional message, file, or complete stdin stream is **one turn**. Without
one, a terminal opens a conversation loop. `--json` requires one-turn input and
emits newline-delimited events, including `context` (with `sessionId` and
`turnId`), `delta`, `tool`, `done`, or `error`. Stream failures exit nonzero;
a connection ending before `done` is a failure. Inspect the saved conversation
before retrying a potentially completed write. Ctrl+C interrupts the local
request; it does not roll back server work.

Prompts, skills, search and resource permissions come from the server's
existing agent configuration. This command does not load local
skills or create a separate harness. `--extensions` enables personal extensions
and MCP discovery when available on the server, matching a browser that
advertises this capability. It is opt-in here to preserve existing CLI defaults;
inspect the `context.extensions` JSON event to verify actual availability.
This is separate from the server's built-in skill bundle, which does not require
the flag. Browser-executed external actions still need a browser executor.
`--namespace <slug>` explicitly selects the
agent namespace; `--page <pathname>` supplies page context (default `/`). Neither
option grants access. Without `--namespace`, the server resolves conversation
and page context as it does for existing `sessions chat` requests.

`--agent <name>` chats with an agent from the namespace instead of the built-in
one, like picking it with `/agent` in the browser. It is available in CLI
0.222.0 and later. Give the exact name or ID that `dl agents list` prints. The
command uses the published version, or the draft if the agent was never
published. Without `--namespace` it looks in your selected CLI namespace. If the
agent is missing or unavailable, the command fails and sends no message. A
conversation remembers its agent, so later turns with `--conversation` do not
need the option again. Typing `/agent` inside a message does not switch agents.

Writes are opt-in: `--tools-write` enables the browser's tool-changes capability;
`--notes-write` and `--control` retain the narrower memo and session capabilities.
File-tool availability depends on the deployed backend. The CLI does not
implement Source file tools itself or grant a local filesystem to the agent.
Browser-only layout/cache actions require an active browser executor; passing a
page path does not supply one.

### Select the file target explicitly

Editing a Project and editing files in a Source are separate operations with
separate APIs. Attaching or linking a Source to a Project does **not** select
that Source as a default writable target, even if it is the only attached
Source. `--namespace` and `--page` are conversation context, not a file endpoint.

For a Source file request, identify the Source namespace and ID, prefix, and
relative path in the request. For example, save this as `source-request.txt`,
replacing `TEST_SOURCE_ID` with the ID of a disposable test Source you own:

```text
Use Source file operations on namespace alice, Source ID TEST_SOURCE_ID.
Under prefix workspaces/v1/agent-chat-test, create scene/manifest.json with
exact content {} followed by a newline, using create-only semantics.
If the path already exists, read it without overwriting it. Read back the file
and report its Source ID, prefix, relative path, exact content and revision.
Do not edit Project settings, infer a target from Project attachments,
create a Source, change bindings, or substitute Memo attachments or Project files.
If these Source tools are unavailable, report that and make no substitute write.
```

Use the same resolved request text in the CLI and browser for comparison.
For direct deterministic Source file operations, see [Source text files](https://cli.dreamlake.ai/sources).
A Project-targeted request must instead name the Project and its own supported
operation; it is not a fallback for a failed Source request.

Continue in the browser by opening the same account/page with `?s=<conversation-id>`
(or adding `&s=...` to an existing query). Continue back in the CLI using
`--conversation`. Inspect durable results with
`dl sessions tool-calls <conversation-id> --json`; use its `nextCursor` with
`--cursor` for later pages.

## Remote execution in agent chat

Use `dl agents chat --host-execution` to grant the built-in agent remote
execution tools for this turn. `--tools-write` also includes that scope,
matching the browser's Full access setting. Neither flag creates host access:
the server checks the caller's current connection permission and exact host
and enrollment on every operation. `--control` alone grants session control,
not arbitrary host commands.

The agent uses `dreamlake_exec`, `dreamlake_ssh`, and their execution
read/write/resize/cancel tools. Streaming output is printed to stdout or stderr;
`--json` preserves each `execution_output` event, including its base64 bytes,
execution ID and cursor. Async execution returns a handle the agent can use
in later turns. These are agent tool modes, not new flags on `dl exec` or `dl ssh`.

```bash
# Name the exact existing host and requested command in your prompt.
dl agents chat --namespace my-team --host-execution "On my-team/dev/worker, run pwd and report the exit code."
```

See [Remote shell execution](https://docs.dreamlake.ai/agents/resource-tools#remote-shell-execution)
for shell versus argv behavior, prerequisites, output limits and uncertain-start
recovery. Missing tools indicate that the server or selected agent definition
does not offer this capability; do not retry through a broader identity.

## Agent definitions

An agent is a **prompt with a name**. Nothing else is required, and an agent
with nothing else is the normal case, not a degraded one.

```bash file="terminal"
dl agents create triage --prompt 'You triage failed runs. Read the
terminal event first, classify the failure, quote the line that decided it.'
```

An agent is a `Runnable` of kind `agent`, so everything on
[Declaration collections](https://cli.dreamlake.ai/collections) applies to it — versions, `--if-exists`,
the 409 semantics. This group exists because authoring a prompt through
`declare` and a JSON file is miserable.

Creating an agent stores its definition; it does not create or run a session.
Use `--runtime builtin-v1` for the built-in DreamLake assistant. The default
continues to declare an external Claude agent.

## Built-in agents and project filing

Available in CLI 0.104.0 and later with the agent resource API. An agent is a
first-class runnable. Its
instructions can be inline Markdown, or one main Memo plus optional skill Memos
and folders.
Projects are filed atomically with creation; a failed filing creates no orphan.

```bash cli-help="agents create"
dl agents create reviewer --runtime builtin-v1 \
  --prompt 'Read the evidence and summarize it with citations.' \
  --tools dreamlake_notes_read --project dreamlake --namespace fortyfive

# Existing Memo/folder IDs; references remain live and are authorized per caller.
dl agents create researcher --instruction-note "$MAIN_MEMO_ID" \
  --skill-note "$SKILL_MEMO_ID" --skill-folder "$SKILLS_FOLDER_ID" \
  --project dreamlake --namespace fortyfive
```

Do not combine `--instruction-note` with inline/file/stdin instructions. Built-in
agents accept DreamLake tool names and typed `--arg` declarations. For example,
`--prompt 'Review {{topic}}' --arg 'topic:string!'` declares a required string.
Built-in definitions allow up to 20 unique arguments and 80 tools; enum arguments
allow up to 30 string values. Inline files contain plain Markdown; Claude
frontmatter is not parsed in built-in mode. External
Claude permissions, models and machine options do not apply to this runtime.
Open the returned agent link to edit its Description and Spec in the right panel.

```ts
import { createClient } from '@dreamlake/dreamlake-cli/api'

// Use the client construction documented in the TypeScript API guide.
const client = createClient({ remote: 'https://api.dreamlake.ai', token: process.env.DREAMLAKE_API_KEY! })
const agents = client.runnables('fortyfive')
const agent = await agents.create({
  name: 'Researcher', module: 'agents', qualname: 'researcher', kind: 'agent',
  content: { instructionNoteId: process.env.MAIN_MEMO_ID!, skills: [
    { kind: 'note', id: process.env.SKILL_MEMO_ID! },
  ] },
  projects: ['dreamlake'],
  metadata: { agent: { runtime: 'builtin-v1', tools: ['dreamlake_notes_read'] } },
})
await agents.update(agent.id, { description: 'Summarize evidence', expectedUpdatedAt: agent.updatedAt })
await agents.archive(agent.id)
await agents.restore(agent.id)
```

Archive hides a runnable from ordinary lists; pass `includeArchived: true` to
`list` to find it. Restore is explicit. Delete removes the definition from live
lists and unfiles its project mounts. Conditional edits return a conflict if
`expectedUpdatedAt` is stale.

## Upload an agent directory

Unreleased: `agents push`, `agents files` and `agents diff` need a server that
serves `/runnables/{id}/definition-files`.

Keep an agent in a directory and upload it as one unit. The README is for
people, `PROMPT.md` is the prompt entry, and each skill is its own directory:

```text
reviewer/
  README.md                      documentation shown first in the agent view
  PROMPT.md                      the prompt entry (required)
  agent.yaml                     name, description, runtime, tools, arguments, projects
  skills/
    cite-sources/
      SKILL.md                   one skill Memo
      references/guide.md        attachments of that Memo, kept under
      scripts/check.py           the same relative path
      assets/example.png
```

```bash cli-help="agents push"
# Validate the directory and print what would change. Nothing is written.
dl agents push ./reviewer --namespace fortyfive --dry-run
# Create the agent, or update the draft of the agent with the same name.
dl agents push ./reviewer --namespace fortyfive
```

`push` uses the existing agent model; it adds no package format on the server.
`README.md` becomes `metadata.readme`, `PROMPT.md` the instruction Memo, and
each `SKILL.md` a skill Memo reference. Files under a skill's `references/`,
`scripts/` and `assets/` become attachments of that skill Memo with the same
relative path, so a link such as `[guide](references/guide.md)` in `SKILL.md`
names a file that travels with the skill. DreamLake stores those files and never
executes or installs them; the built-in runtime receives the prompt and
`SKILL.md` text only. A link to a file that is not in the package is reported
as a warning.

`agent.yaml` is optional. `name`, `description` and `projects` are read from it;
every other key is stored as the runtime configuration (`metadata.agent`), with
`runtime: builtin-v1` as the default. The name falls back to the directory name;
`--name` overrides both. Projects are applied when the agent is created.

A package is refused before any upload when `PROMPT.md` is missing or empty, a
skill directory name is not lowercase letters, digits and hyphens, a skill
contains anything other than `SKILL.md`, `references/`, `scripts/` and
`assets/`, any entry is a symbolic link, there are more than 20 skills, or
`PROMPT.md` plus all `SKILL.md` files exceed 16,000 characters.

`README.md` is optional, and leaving it out is different from leaving it empty.
When the agent already exists, a directory without `README.md` keeps the
agent's current README exactly as it is, including one written in the UI. An
empty `README.md` clears it. A new agent starts with an empty README either way.

Pushing again updates the draft of the agent with the same name:

- a Memo is rewritten only when its text differs, conditional on the body that
  was just read, so a concurrent edit is refused rather than overwritten;
- attachments are uploaded with overwrite; a file deleted locally stays attached;
- a skill removed from the package is detached from the agent and its Memo is
  kept. Nothing is deleted;
- skill folders and Memos added to the agent elsewhere keep their place ahead of
  the packaged skills;
- the agent is saved last with its `updatedAt`, so a concurrent agent edit
  returns a conflict.

The skill directory name is recorded in `metadata.package.skills` as
`{ "<name>": "<memoId>" }`. That is how a later push finds the same Memo.

If a push fails after creating Memos, the error lists their IDs and they are
kept. Each created Memo is also recorded in `.dreamlake/agent-push.json` inside
the directory, per server, namespace and agent name. Pushing the same directory
again reuses those Memos instead of creating a second set, and the record is
removed once the agent is saved. A recorded Memo that can no longer be read is
replaced by a new one. Keep `.dreamlake/` out of version control. The record
cannot cover a create request whose response was lost: that Memo exists but was
never reported, so check the namespace's Memos if a create call timed out.

An agent whose prompt is stored inline is refused. `--convert-inline` moves the
prompt into a Memo; from then on people need access to that Memo to run the
agent, which inline text did not require. An archived agent must be restored
first.

`push` changes the draft only. Runs keep using the active release until you
publish; the command prints the exact
[`runnable definition publish`](cli-runnable-api.md) line for the saved draft.

### Suggest tools from past chats

```bash cli-help="agents suggest-tools"
# Read your recent chats and print advice. Nothing is changed.
dl agents suggest-tools reviewer --namespace fortyfive
# Also learn from a chat where another agent did the same job.
dl agents suggest-tools reviewer --from-chat "$CONVERSATION_ID"
# Save the suggested list, plus one tool you chose, to the draft.
dl agents suggest-tools reviewer --add dreamlake_note_files --apply
# Save the evidence for a person or a coding agent to review.
dl agents suggest-tools reviewer --evidence reviewer-tools.json
```

An agent in DreamLake Chat can use only the tools on its list. `suggest-tools`
compares that list with your recent chats and with the agent's prompt and
skills, then gives each tool one of these labels:

- `keep`: listed, and it worked in a chat or the instructions name it.
- `add`: not listed, only reads, and the instructions name it or it worked in a
  `--from-chat` example. If the whole list is empty, tools that worked in
  earlier chats are suggested too.
- `decide`: the same evidence, but the tool can change things. It is added only
  if you name it with `--add`.
- `check`: listed but unused, never worked, unknown or deprecated; or used
  before and no longer listed. The command never removes these for you. Use
  `--remove` when you are sure.

It reads only your own chats, so the counts are not team totals. The instructions
may name a tool to forbid it, and a tool may fail only because of how it was
tested, so read the reasons before you save. Tool calls that the server refused
because the tool was not listed are not in the chat history; use `--from-chat`
to find such missing tools. Files attached to a skill are not searched.

The labels count calls and match names; they do not read what was said. For that,
`--evidence <file>` saves the labels, the agent's prompt and skills, the full
messages and tool calls of the chats with their dates and agent versions, and
what every tool does. A person or a
coding agent can then judge why a tool failed or what the agent could not do.
The file holds your private chats: only your user account can read it, the
command never overwrites an existing file, and nothing is uploaded. Messages
over 8,000 characters are cut and marked `cut`.

`--apply` asks before saving and changes only the tool list of the draft. If
someone else changed the agent meanwhile, the save is refused. Chats use the new
list after you publish; the command prints the exact line. This command is
available in CLI 0.223.0 and later; `--evidence` needs CLI 0.224.0 or later.

### Read the files and compare versions

```bash cli-help="agents files"
# The draft as files, with what the server enforces for each.
dl agents files reviewer --namespace fortyfive
# One file from an exact release.
dl agents files reviewer --at "$VERSION" --path PROMPT.md
```

```bash cli-help="agents diff"
# Active release → draft: what publishing now would change.
dl agents diff reviewer --namespace fortyfive
# Two releases.
dl agents diff reviewer --from "$OLD_VERSION" --to "$NEW_VERSION"
```

`files` lists `README.md`, `PROMPT.md`, each skill and `agent.json` for the
draft or a release (`--at` takes `draft` or a full version hash). Every file
names its guard: a release file is frozen; a draft prompt or skill is editable
only with permission on its Memo; the README and configuration only with
permission to update the agent. The command then prints the conventions the
server does **not** enforce: the file names are display paths, and keeping the
prompt entry apart from skills is not a write barrier, because anyone who may
edit both Memos may change either.

`diff` compares two versions file by file, by default the active release
against the draft. Skills are matched by Memo, so renaming a skill directory is
not reported as a removal and an addition. Changed files are rendered with the
same suggested-edit marks as [`memos suggest-diff`](https://cli.dreamlake.ai/notes/suggest-diff). When
both sides hash to the same definition it reports that publishing would reuse
the release. Releases published before skill names were recorded list skills by
Memo ID, and a release whose skills cannot be separated from its prompt shows
the whole captured text as `PROMPT.md`. Attachments are not part of a release
and are not compared.

```ts
const files = await client.runnables('fortyfive').definitionFiles('reviewer')            // draft
const frozen = await client.runnables('fortyfive').definitionFiles('reviewer', version)   // release
```

## Browse, inspect, and save external Claude agents

The agent management commands below are available in CLI 0.104.0 and later.

```bash cli-help="agents list"
dl agents list --namespace my-workspace
# Stable text, even in a terminal; redirected output also defaults to text.
dl agents list --namespace my-workspace --plain
# Prefixes match the beginning of a scoped agent name or registry ID.
dl agents list --prefix my_repo. --project research
```

On a TTY, use the arrow keys to select an agent and Enter to inspect or edit it.
Choose **Edit prompt** or **Edit parameters and projects (YAML)** to open your
configured terminal editor, then choose **Save** to write both together.
Leaving with **Back / discard changes** does not save. Ctrl+C exits.
The TUI requires both stdin and stdout to be terminals; pipes print a text table.
`--json` explicitly selects JSON and bypasses the TUI.

```bash cli-help="agents show"
dl agents show my_repo.tri --namespace my-workspace
```

Use the full ID to [link the definition in Chat or a Memo](https://cli.dreamlake.ai/notes/rich-content#task-agent-benchmark-and-evaluation-references).
Opening a reference leaves the agent idle.

A unique name or ID prefix identifies an agent. Exact matches take precedence;
ambiguous prefixes fail with the matching names. Show prints the complete prompt
and parameters. Use `--json` for the registry record.

```bash cli-help="agents edit"
dl agents edit my_repo.tri --namespace my-workspace
# Browser form: follow the localhost URL printed by the command.
dl agents edit my_repo.tri --namespace my-workspace --web
```

The browser form has separate prompt and YAML parameter fields and a **Save**
button. Keep the command running while editing; Ctrl+C closes its local server.
It binds only to `127.0.0.1`, uses a random session URL, and keeps registry
credentials in the CLI process. On a remote machine, localhost refers to that
machine; forward its printed port explicitly if you need to use a local browser.

Save validates prompt placeholders, typed arguments, permissions, project
references, and credential-shaped fields before writing. Other registry metadata
is preserved. Errors leave the form draft available. An observed concurrent edit
is refused: reopen the agent before saving. The existing registry PATCH has no
atomic compare-and-swap contract, so the pre-save check cannot prevent a change
made in the interval between that check and the write.

These commands update the mutable agent declaration; Save does not execute an
agent, register an immutable version, or publish it.

## Project affiliation

`dl agents list --project research` checks the project's visible runnable
filings at every folder depth and external agents' declared affiliations.
It requires read access to the project and the namespace's agent catalog.
Use the current project slug for a filed built-in agent. To find references
created with `dl associations`, list the folder or Bindr directly. A reference
does not file an agent in the project.

Affiliate an agent with one or more existing projects in its namespace:

```bash
dl agents create triage --scope my_repo \
  --project research --project operations --prompt 'Triage failed runs.'
dl agents list --project research --plain
```

Agent frontmatter and the parameter editor accept the same list:

```yaml
projects: [research, operations]
arguments:
  - { name: target, type: string, required: true }
```

Creation and Save resolve each project with your existing namespace identity.
Project affiliation is stored as project slug references in `metadata.agent.projects`.
It is used for organization and list filtering; it does not change registry
ownership, project access, or create a node in the project's file tree. This
paragraph describes external Claude affiliation; built-in agents created with
`--runtime builtin-v1 --project` use actual project filings instead. If an
affiliated project is renamed, update the stored reference in the agent editor. Remove an affiliation
by removing its slug, or set `projects: []` to remove all.

## Three ways to write the prompt

### A heredoc

Quote the delimiter — `<<'AGENT'`, not `<<AGENT` — or the shell expands
`$VARIABLES` and backticks inside your prose before the CLI ever sees it.

```bash file="terminal"
dl agents create triage --file - <<'AGENT'
# Run triage

You triage failed invocations. Read the terminal event before the logs — it
says whether the worker died, the container exited, or the body raised, and
those three send you to different places.

Quote the single log line that decided your classification. One line.
AGENT
```

That file has no frontmatter and does not need any.

### A Claude agent file

Add frontmatter when you want to constrain the agent or give it a machine.
`--file <path>` reads one; `--file -` reads stdin.

```yaml file="agent.md"
---
name: run-triage
description: Triages a failed invocation and proposes the smallest fix.
tools: [Read, Grep, Bash]
model: claude-opus-5
permissions:
  allow: [Read(./runs/**), Bash(lakeshore logs:*)]
  deny:  [Read(./.env), Bash(rm:*)]
run_config: gpu-a10g
arguments:
  - { name: invocation_id, type: string, required: true }
---

Triage invocation {{ invocation_id }}. Read its terminal event first.
```

### `$EDITOR`, on a scaffold

```bash file="terminal"
dl agents create run-triage --edit
```

Opens a filled-in scaffold and declares whatever you save.

## The frontmatter fields

The file format is **Claude's agent file** — the same bytes work in
`.claude/agents/` — plus fields this platform needs. Every field is optional.

| Field | Type | Whose | Meaning |
| --- | --- | --- | --- |
| `name` | string | Claude | the agent's name. The positional argument or `--name` wins over it |
| `description` | string | Claude | one line on **when** to use this agent |
| `tools` | list | Claude | e.g. `[Read, Grep, Bash]`. Omit to inherit all |
| `model` | string | Claude | a model id (`claude-opus-5`) or an alias: `opus`, `sonnet`, `haiku`, `inherit` |
| `permissions.allow` / `ask` / `deny` | list of rules | Claude | `Tool` or `Tool(specifier)`, e.g. `Read(./runs/**)`, `Bash(npm run test:*)` |
| `permissions.additionalDirectories` | list of paths | Claude | extra roots the agent may read and write |
| `permissions.defaultMode` | string | Claude | what happens to a call no rule matches: `default`, `acceptEdits`, `plan`, `bypassPermissions` |
| `run_config` | string | Lakeshore | names an existing `RunConfig` — the machine it lands on |
| `queue` | string | Lakeshore | the queue to submit on |
| `grants` | list | Lakeshore | `domain.resource.verb` resource grants |
| `arguments` | list | Lakeshore | typed prompt arguments — see below |
| `projects` | list of project slugs | Lakeshore | project affiliation in the agent namespace; does not grant access |
| `channel` | mapping | Lakeshore | `{ kind, target? }`, e.g. `{ kind: http-sse, target: /v1/agents/triage/stream }` |

An `arguments` entry is
`{ name, type, required?, default?, values?, description? }`, where `type` is
one of `string | integer | number | boolean | enum` and `values` lists an
enum's fixed set. `required: true` and a `default` on the same argument are
rejected — they contradict each other.

That is the whole vocabulary. There is no thinking-level or effort field —
`model` is the only model-shaped knob, matching Claude's format — and no
placement field beyond `run_config`: the machine is described in the `RunConfig`.

Three rules about keys the table does not list:

- An unknown key **under `permissions`** is refused. The merge is an
  allowlist, and an allowlist that silently drops a `permissions.allowed`
  typo declares nothing and says nothing.
- An unknown key **at the top level** is ignored, so a Claude agent file
  carrying fields this platform does not read still declares cleanly.
- A **credential-shaped key anywhere** — `token`, `secret`, `api_key`,
  `authorization`, … — is refused before any merge, ignored or not. See the
  callout at the bottom for why.

When a field appears in both the file and a flag, the flag wins for `model`,
`run_config`, `queue`, `defaultMode` — and for `tools`, where `--tools`
replaces the file's list wholesale. Rule lists (`allow`, `ask`, `deny`,
`grants`, `additionalDirectories`) concatenate, file first then flags; a
`--arg` replaces a file argument of the same name.

## Or stay on one line

Every property has a flag.

```bash file="terminal"
dl agents create run-triage \
  --description 'Triages a failed invocation.' \
  --tools Read,Grep,Bash --model claude-opus-5 \
  --allow 'Read(./runs/**)' --deny 'Bash(rm:*)' \
  --run-config gpu-a10g --queue gpu-a10g \
  --arg 'invocation_id:string!' \
  --arg 'max_log_lines:integer=200' \
  --prompt 'Triage {{ invocation_id }}. Read at most {{ max_log_lines }} lines.'
```

Quote every rule and every `--arg`. `Bash(npm run test:*)` contains a glob and
parentheses; unquoted, the shell gets there first.

| Flag | Meaning |
| --- | --- |
| `--name <kebab>` | the agent's name, if not in the file or the positional argument |
| `--description <text>` | one line on **when** to use this agent |
| `--tools <csv>` | e.g. `Read,Grep,Glob,Bash`. Omit to inherit all |
| `--model <id>` | e.g. `claude-opus-5`, or an alias: `opus`, `sonnet`, `haiku`, `inherit` |
| `--allow` / `--ask` / `--deny <rule>` | permission rules, repeatable |
| `--permission-mode <mode>` | what happens to a call no rule matches: `default`, `acceptEdits`, `plan`, `bypassPermissions` |
| `--add-dir <path>` | extra root the agent may read and write, repeatable |
| `--run-config <name>` | attach a `RunConfig` — the machine it lands on |
| `--queue <name>` | the queue to submit on |
| `--grant <string>` | a `domain.resource.verb` resource grant, repeatable |
| `--arg <spec>` | a typed prompt argument, repeatable |
| `--channel <kind[:target]>` | e.g. `http-sse:/v1/agents/triage/stream` |
| `--scope` / `--qualname` | override the stored scope / leaf name |
| `--dry-run` | resolve, validate and print — send no request at all |
| `--if-exists <mode>` | what a 409 means: `fail` (default) or `ok` |
| `--json` | emit JSON instead of prose |

## Typed arguments

A `{{ placeholder }}` in the prompt **must** have a matching `--arg` or the
create is refused. A typo'd `{{ invocaton_id }}` must never reach a model as
literal braces.

```text file="the mini-syntax"
invocation_id:string!                               required
max_log_lines:integer=200                           defaulted
verdict_detail:enum(terse|normal|forensic)=normal    fixed set
dry_run:boolean=false
```

`!` and `=` are mutually exclusive: required plus a default are two statements
that contradict each other.

## Naming

An agent has a name, not a module path — it is not a UDF and nothing here asks
you to think in packages. The name is **scoped to the repository you are
standing in**, so two repos can each hold a `triage` without colliding.

```text file="output"
dl agents create triage        # in dreamlake-starter-kit
→ agent `triage`, scope `dreamlake_starter_kit`
```

With no name at all one is generated — from the description if there is one,
otherwise `agent-<8 hex>`. The generated form is meant to *look* generated, so
it invites being renamed rather than being left forever. Scope and name are
both printed before anything is sent.

## Attaching a machine

Most agents need none. Attach one when the agent has to run somewhere in
particular — a GPU, a specific image, a prepared host:

```bash file="terminal"
dl agents create colmap-driver --file agent.md \
  --run-config colmap-docker-gpu --queue colmap-gpu
```

`--run-config` names an existing `RunConfig` **by name**; it is a reference,
not a copy, so the machine can be re-tuned without touching the agent.
The `RunConfig` is the only place that says "this needs a GPU"; the agent has no
second field for it.

## What actually gets stored

`markdown` and `channel` are real columns. `tools`, `model`, `permissions`,
`run_config`, `queue`, `grants` and `arguments` have none and ride in
`metadata`, which round-trips unchanged.

> **Warning:** The server walks `channel` for credentials at full depth and walks **nothing
> else** — so a token under `metadata` would be stored in plaintext and returned
> by `GET`. This command refuses one locally, because the server will not.

## Workspace context

An agent can declare resource references alongside its prompt and arguments:

```yaml
context:
  - {kind: repo, repo: udf-recipes, snapshot: SNAPSHOT_ID, path: docs/, mode: ro}
  - {kind: source, source: training-data, revision: DATA_REVISION, path: samples/, mode: ro}
  - {kind: bindr, bindr: BINDR_ID, mode: ro}
```

| Field | Contract |
| --- | --- |
| `context[].kind` | `repo`, `source`, or `bindr`. |
| `context[].repo/source/bindr` | Nonempty reference matching the kind. |
| `context[].path` | Optional relative path, no traversal or absolute paths. |
| `context[].mode` | `ro` or `rw`; runtime default is planned as `ro`. |
| `context[].snapshot` | Optional immutable repo snapshot reference. |
| `context[].revision` | Optional Source version reference. |

The editor and registration path store validated declarations. They do not
materialize context or grant resource access. The execution identity must
resolve and authorize all required resources before starting. Mutable context
cannot promise exact replay. A reusable named execution workspace is proposed;
it is distinct from namespace/account ownership and is not resolved by this CLI.

## Find memos linking an agent

```bash cli-help="agents memos"
dl agents memos 507f1f77bcf86cd799439012 --namespace lab --json
```

Use the full ID, including for a retired agent. The namespace selects the memos
to search. This is a text lookup for `:agent[namespace/id]` and
`/namespace/agents?agent=id`. It can include quoted examples and code. It
returns each visible memo once with the first matching line. Add
`--include-archived` to search archived memos. Check `truncated`, `partialNotes`
and `staleNotes` before relying on a negative result.

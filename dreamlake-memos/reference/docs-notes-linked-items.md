<!-- generated from https://docs.dreamlake.ai/notes/linked-items.md at 0.1.473 63f2a9bd2; do not edit -->

# Linked memo items

Turn a list item into a memo while keeping the parent list compact.

**Development preview:** available in the Memos extraction development UI. Production UI release is not yet verified.

1. Click **Turn list item into a memo** at the right edge of any numbered, bullet or checkbox item.
2. The item text and nested content move into a new private memo. Its first line becomes the title. The parent keeps its number or checkbox.
3. The reference displays a short hash and title, with an ellipsis when the title is too long.
4. Click the reference to open an editable tab in the panel on the right. Create that panel only when absent; subsequent references add tabs there. References opened from a side Memo add tabs in that same side panel. An already-open Memo is focused instead of duplicated. On a narrow screen, navigation fills the viewport. Closing a tab does not delete the Memo.

## Memo references

New Memo references use `:memo[full-id]`. Existing Markdown links remain supported:

```markdown
1. :memo[0123456789abcdef0123101b]
   - [ ] Discuss :memo[0123456789abcdef0123101c] before the demo.
```

Use the full ID returned by DreamLake. After creation, copy the returned
`directive` (`:memo[<24-hex-id>]`) into the parent Memo or Chat. The bracket holds
only the immutable ID, never `name`, `title`, a slug, URL or shortened display
hash. Titles are resolved labels: duplicate names and later renames do not change
the reference. A Memo in another namespace still uses its ID; access is checked
when it is opened. If creation returns no confirmed ID, inspect the result before
trying again; never insert a title or fall back to a legacy directive.

Copy Reference returns `:memo[id]`;
Copy URL continues to return a URL. Do not replace the ID with a title or short hash. Text before
and after a link remains ordinary Markdown. References inside code remain literal.

Linked memos retain their own permissions. Creating a reference does not grant access to the child or make it public. A missing or inaccessible memo displays **Unavailable memo**.

If an item changes during creation, the source stays intact and the new memo opens separately. If a request fails, inspect Memos before trying again. Undoing the parent replacement does not delete the child.

## Rich-component notation

Memo insertion, search/create, list-item extraction and Copy Reference produce
`:memo[id]`. Both `:memo` and legacy `:note` render in Memos and Chat.
The renderer also accepts saved `:note[<full-memo-id>]`,
`#note:<full-memo-id>` and `:note{id="<full-memo-id>"}` references. Preserve existing
source, attributes and fragments exactly; do not bulk-rewrite stored content.

For an artifact, use `:artifact[bob/pitch-deck]`; saved
`:artifact{namespace="bob" id="pitch-deck"}` and `#artifact:bob/pitch-deck`
remain supported. Brackets hold primary content; braces are only named attributes.
This is the remark-directive Markdown extension convention, not core CommonMark;
DreamLake defines resource semantics. Bare `:note{ID}` / `:artifact{namespace/id}`
are invalid. Other preferred forms are `:bindr[id]`,
`:asset-reference[id]{caption="plot"}`, `:placeholder[owner name]` and
`:chatgpt-content-reference[0]`. Imported ChatGPT forms remain unresolved;
never invent resources. Saved attribute forms and `[ owner name ]` remain supported.
The artifact extension is a development preview, not a verified production release.
Artifact IDs require their namespace; references grant no access. See
[Memos reference syntax](https://docs.dreamlake.ai/memos/writing#artifact-references-development-preview).

## Experiments, projects and folders

Every path starts with the DreamLake namespace. Experiments ids are the ones in
the Experiments URL, `/<namespace>/experiments/<project id>/<experiment id>`.

```markdown
:dashboard[bob/398712/baselines]
:dashboard[bob/398712]
:experiment[bob/398712/exp-3]
:project[bob/demo-project]
:folder[bob/demo-project/datasets/2026]
```

- `:dashboard[<namespace>/<project id>/<folder path>]` shows that folder's
  `.dashrc` charts on a panel beside the memo. Omit the folder path for the
  project root.
- `:experiment[<namespace>/<project id>/<experiment id>]` opens one experiment
  on a panel.
- `:project[<namespace>/<project slug>]` and
  `:folder[<namespace>/<project slug>/<folder path>]` link to the DreamLake
  project and to a folder inside it.

Badges show titles only after your access is checked. Otherwise they read
**Unavailable dashboard** (or experiment, project, folder) and do nothing when
clicked. A reference grants no access. Invalid paths stay literal text. Use
`:experiment`, not `:run`: in DreamLake, runs are Lakeshore function
invocations.

## Chat and Memo references

People and agents use one conversation in the native agent interface. Inviting
someone keeps the same composer and transcript.

In the chat composer, type `@` to search people and common sources: Memos,
Artifacts and Bindrs. Choose **Source types…** to narrow the search to one kind,
including Assets, Bundles, 3D previews, Tasks, agent definitions, Benchmarks,
Evaluations or Sources. Project-scoped Assets require a Project context. Memo files
and comments are relative to their owning Memo and are not offered in this
picker.

Click a result, or use the arrow keys and Enter. The selection replaces the
`@` query at the caret and keeps the surrounding draft. Selecting a source
inserts its reference; it does not navigate, send the message or grant access
to that source. Press Escape to dismiss the picker.

Colon directives remain supported. Paste the same reference Markdown into a
Memo or the chat composer. Type `:` and the resource name, press Enter to
search, then choose a result with the arrow keys and Enter. Choose a Project
first if the task picker asks. Selecting a reference leaves it in the composer.

These examples show supported syntax with sample IDs. Use the picker to get
addresses you can open.

```markdown
:task[acme-robotics/demo/507f1f77bcf86cd799439011]
:agent[acme-robotics/507f1f77bcf86cd799439012]
:benchmark[acme-robotics/checks@v1.2.0#sort]
:eval[acme-robotics/10a00000-0000-4000-8000-000000000001]
:workflow[acme-robotics/lift-review]
:source[acme-robotics/lift-tests]
```

- **Task** opens the [Task in its Project](#task-references).
- **Agent** opens the [custom agent definition](https://docs.dreamlake.ai/agents/authoring) by full
  runnable ID. Opening it starts no conversation or job.
- **Benchmark** opens the released entry in [Harbor](https://docs.dreamlake.ai/harbor). Keep the
  immutable release tag and entry together. Moving aliases such as `latest`
  and bare bundle names stay literal.
- **Eval** opens the recorded Harbor trial by UUID. For a GitHub-backed
  run on the Evaluations page, use the full installation and job ID pair,
  for example `:eval[acme-robotics/12345-987654321]`. The picker writes
  `:eval`. The app also reads `:evaluation` and preserves that spelling.
- **Workflow** opens the [workflow](https://docs.dreamlake.ai/workflows) by its name.
- **Source** opens the [Source](https://docs.dreamlake.ai/sources), or a
  [file or folder in it](#source-references).

The source contains the address. Each reader needs access before a title or
link appears. Missing and inaccessible targets show **Unavailable**. Code
spans and fenced examples stay literal. Reopening a built-in conversation
resolves references again. Passive session archives keep their read-only
display. Referencing a source never grants another participant access to it.

## Task references

In Chat or a Memo, type `:task[` and paste the full Task ID. You can also
select **Copy Task reference** on the Task page to include the namespace and
Project. Both forms below refer to the same Task.

```markdown
Review :task[507f1f77bcf86cd799439011].
Review :task[acme-robotics/demo/507f1f77bcf86cd799439011].
```

With only an ID, DreamLake looks up the Task’s current namespace and Project
using the reader’s permissions. A reference that includes a Project stays
scoped to that Project. Sharing the text does not grant access.

The badge shows the Task title after DreamLake checks access to the Task.
Open the badge to go to the Task page. Missing, deleted, or inaccessible
Tasks show **Unavailable Task**. References in code remain literal.

The Task ID stays the same when a Task is renamed or moved within its
Project. Existing Task-to-Memo role links keep their current operation.
Mapped HTML from the Memo API carries the source range and Task address
as an unresolved badge. The browser reads the title from the authorized Task API.

You can also [copy a reference with the CLI](https://cli.dreamlake.ai/tasks/#copy-a-task-reference-for-a-memo).

## Source references

`:source[...]` refers to a [Source](https://docs.dreamlake.ai/sources), or to one file or folder in it.
Write the path after `#`. A folder ends with a slash.

```markdown
:source[acme-robotics/lift-tests]
:source[acme-robotics/lift-tests#trial-1/]
:source[acme-robotics/lift-tests#trial-1/lift.mp4]
```

Write the path as it is, with its spaces and without percent codes. Put a
backslash before `[`, `]` and `\`. A path that starts with a slash or contains
`..` stays literal text, and so does a name with capital letters.

The badge shows the name of the file, the folder or the Source after DreamLake
checks your access to the Source. Otherwise it reads **Unavailable source** and
shows no name. DreamLake does not check that the file is still there: open the
badge to see it. The picker finds Sources; add the path yourself.

To show a file attached to the memo, use [`:file[...]`](https://docs.dreamlake.ai/memos/files).

## Bundles

`:bundle[...]` refers to a [bundle](https://docs.dreamlake.ai/bundles) or to one entry of a bundle. The
bracket holds the same reference as bundle `refs` and lock files:

```markdown
:bundle[fortyfive/kitchen]
:bundle[fortyfive/kitchen@4]
:bundle[fortyfive/kitchen@4#mug-01]
:bundle[fortyfive/kitchen#mug-01]
```

- Without `@N`, the card shows the latest version. With `@N`, it shows that
  version. `@latest` is not accepted.
- The card shows the thumbnail (or an icon for the kind), the kind, the title
  and the displayed version. Click it to open the bundle or entry page.
- Type `:bundle[` (or `/bundle` in the slash menu) to search. Type a word to
  find bundles in this namespace and matching entries. Type `ns/` to search
  another namespace, and `ns/name#` to choose an entry of one bundle. The
  inserted reference is pinned: a bundle to its latest version, an entry to its
  displayed version. Delete `@N` to follow the latest version.
- In **⌘K**, `/bundle <query>` opens a bundle or an entry.
  `/bundle ref <query>` copies the reference (`ns/name@N#entry`) and
  `/bundle pull <query>` copies the `dl bundle pull` command.
- A `:bundle` reference in a Memo is a linked item: **Related** lists it under
  "Mentioned in this memo" when you can read it.
- Unreadable or missing targets show **Unavailable bundle** and do nothing
  when clicked. A reference grants no access. Invalid references stay literal
  text.

## 3D previews

`:viewer[...]` shows the 3D Preview of a bundle entry, a library asset or a
scene version: the same viewer as the library asset panel, the bundle entry
page and the scene page (MuJoCo, URDF, mesh, USD and splat).

```markdown
:viewer[fortyfive/teleop-berry@1#scene]
:viewer[fortyfive/teleop-berry#scene]
:viewer[library:fortyfive/flexiv#mjlab-flexiv-rizon4s-claw--v2]
:viewer[scene:fortyfive/s1-lab@3]
:viewer[fortyfive/teleop-berry@1#scene]{embed="true" height="420"}
```

- Prefer the bundle form. Libraries move to bundles at cutover; `library:`
  references stay readable.
- The card shows the thumbnail, `3D`, the kind, the title and the version.
  Click it to open the **Preview** panel on a tab beside the memo. A modified
  click opens the resource's page.
- `embed="true"` shows the live 3D preview inline, at `height` pixels
  (default 360).
- The Preview panel owns its controls: entry or representation switch, reload,
  open page and fullscreen. Camera and drag = force belong to the viewer. Drag,
  dock and tab the panel like any other; the address keeps it.
- The Preview tab's copy button copies the exact directive, pinned to the
  version the panel shows. Paste it in a memo to get the same card. Every tab
  with a directive (memo, artifact, session, dashboard, experiment, Preview)
  has this button.
- Type `:viewer[` (or `/viewer` in the slash menu) to search bundle entries,
  scenes and library assets. In **⌘K**, `/viewer <query>` opens the Preview
  panel and `/viewer ref <query>` copies the directive.
- A `:viewer` reference is a linked item: **Related** lists it under
  "Mentioned in this memo" when you can read it. The DreamLake agent receives
  the references on the page, gets `viewerDirective` from bundle entry and
  library asset tools, and can open the Preview panel with a layout action.
- Unreadable or missing targets show **Unavailable preview**. A reference
  grants no access. Invalid references stay literal text.

## Terminal references and actions

A confirmed tmux session can be copied as
`:tmux[<enrollment-id>/<server-id>/<percent-encoded-exact-session-name>]`.
Pasting it into a Memo or Chat preserves the exact session identity. Opening it
checks current access and attaches to that name; it never creates a replacement
for a missing session. A reference grants no machine access.

For an action, use the same command grammar as the CLI and palette:

```text
:tmux[new research --host alice/dev/my-computer]
```

The directive shows **Run**. It creates a new session only when explicitly run;
viewing, editing, previewing or importing the Memo does not execute it. An
existing name produces a conflict. To open a session that already exists, use
its copied reference instead. Code examples and escaped directives remain
literal text.

See [named tmux sessions and release prerequisites](https://docs.dreamlake.ai/lakeshore/hosts/browser-terminal#create-a-named-tmux-session-and-copy-its-reference)
for the shared CLI, palette and API contract. Transient shell handles and saved
agent conversations are separate from tmux references; terminal output is not
automatically saved or indexed.

## Create and link a memo

Use **+ Memo** to create a Memo, or extract a list item where that action is
available. Copy its reference and insert the ordinary link in the parent.
Typing `:note[` no longer offers Memo search or creation suggestions. Do not
introduce new directives when editing an existing Memo.

## Sync recovery

Each open memo has its own collaborative state. If sending pauses, preserve the
local draft before choosing **Out of sync ▾ → Use server version**. Downloading
the parent draft does not back up unsent text in the child editor. Follow the
[Memos recovery steps](https://docs.dreamlake.ai/memos/collaboration#reconnect-and-recovery) for each affected memo.
Do not retry extraction or rewrite a parent from stale text to bypass a sync hold.

## Agent skill

Linked-item extraction, raw full-ID references, concurrency checks and CLI
readback are part of the `dreamlake-memos` skill: run `dl init` once,
then `dl skill install dreamlake-memos`; or copy `dreamlake-memos/`
and `dreamlake-cli/` from the latest
[dreamlake-skills release](https://github.com/dreamlake-ai/dreamlake-skills/releases/latest)
tarball into your agent's skills directory.

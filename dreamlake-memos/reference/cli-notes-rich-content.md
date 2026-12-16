<!-- generated from https://cli.dreamlake.ai/notes/rich-content.md at 0.188.0 fc648595; do not edit -->

# Rich content and HTML

Memos store source text. Use the supported Markdown syntax for rich content,
and patch that source through the [normal editing workflow](cli-notes-editing.md).
Saving source and verifying its visible rendering are separate checks.

## Highlights and text color

```markdown
:highlight[Review this sentence]
:highlight[Key finding]{color="#60a5fa"}
:highlight[Review needed]{user="geyang" comment="Check the source"}
:color[Important]{color="red"}
```

`:highlight[...]` adds a background tint; the default is yellow. `:color[...]`
changes the text color. Raw `<span style="...">` is not a substitute: Memos do
not enable arbitrary HTML/CSS styling.

Directive content is plain text, including any Markdown markers. Escape brackets
and backslashes with a backslash. Colors must be quoted supported names or
3-, 4-, 6-, or 8-digit hex values. Invalid colors and unknown attributes remain
literal. Attribute-only forms also work:

```markdown
:highlight{text="Review needed" color="yellow"}
:color{text="Important" color="#ef4444"}
```

Rendering support differs by surface. The app supports these directives; CLI/API
HTML snapshots currently preserve color directives as source text. Check the
[Markdown authoring guide](https://docs.dreamlake.ai/notes/markdown/) for supported
colors, tables, references, and current rendering limits.

### Highlight metadata from the CLI

`user` and `comment` are optional quoted strings. Use the canonical public user
handle, such as `geyang`, rather than an internal user ID or display name. A single
leading `@` is accepted without rewriting saved source. The app resolves exact
personal-profile handles for sidebar names and avatars; missing profiles and
legacy names remain unresolved, with no fuzzy account matching. Attribution is
self-declared and does not verify authorship or grant access.

Metadata is plain text; JSON escaping supports `\"`, `\\` and `\n`. Duplicate or
unknown attributes and malformed quoting keep the directive literal. Existing
colors and plain highlights are unchanged.

Use the existing inline/sidebar comments toggle to review annotations. Sidebar
mode shows comment cards; clicking the highlighted text or a sidebar reveal
action exposes its Markdown source. Read-only memos expose no edit controls.
In the sidebar, **done** removes a highlight and its comment while keeping the
passage text. It is an undoable editor change; read-only memos have no Done
control. Insert, delete, and replace suggestions keep their separate accept/reject
actions. Connectors follow the annotation color, and hovering a card emphasizes
its passage and line in either theme. These browser controls require a frontend
including `de637cdb`; the CLI source syntax is unchanged.

Both supported forms can carry a comment:

```markdown
:highlight[Review needed]{user="geyang" comment="Check the source"}
:highlight{text="Review needed" user="geyang" comment="Check the source"}
```

Attribute-only comments require a frontend containing the scanner fix from
`752c4df2` to appear in the comment rail. Both forms are accepted as Memo source
by CLI 0.86.1; frontend rendering and CLI storage support are separate.

No dedicated highlight command is needed. `memos create --text` or `--file` stores
the syntax, and `memos replace` edits it by matching text. Set `MEMO_ID` to the
ID returned by create/list. This complete example annotates an existing highlight:

```bash
SNAPSHOT=$(mktemp)
dl memos read --legacy --note "$MEMO_ID" --json > "$SNAPSHOT"
REV=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["etag"])' "$SNAPSHOT")
dl memos replace ':highlight[Review needed]' \
  --text ':highlight[Review needed]{user="geyang" comment="Check the source"}' \
  --note "$MEMO_ID" --if-match "$REV"
dl memos read "$MEMO_ID" --json
rm "$SNAPSHOT"
```

The replacement helper needs the legacy ETag, not a v2 `rtc:` revision. Exactly one
match is expected; if the memo changed, read again before retrying. Do not rewrite
the whole memo to edit one annotation. These commands already support the syntax;
CLI 0.31.3 updates the bundled guidance, not the memo storage API.

## References and placeholders

Keep existing raw memo references intact:

```markdown
#note:507f1f77bcf86cd799439011
```

Use an actual accessible memo ID, not that example ID. Do not convert references
into guessed URLs or silently replace their source syntax. The authoring guide
is the reference for newer directives and development-preview features.

Short bracket placeholders such as `[ owner name ]` render as placeholders in
the app. Preserve their source when patching surrounding text. Rendered chips,
generated labels, and editor decorations are not replacement document source.

## Task, agent, benchmark and evaluation references

Chat and Memos use the same Markdown. The addresses below are examples of
supported app syntax. Replace the sample values with records you can read.

```markdown
:task[acme-robotics/demo/507f1f77bcf86cd799439011]
:agent[acme-robotics/507f1f77bcf86cd799439012]
:benchmark[acme-robotics/checks@v1.2.0#sort]
:eval[acme-robotics/10a00000-0000-4000-8000-000000000001]
```

| Target | Where to get the address |
| --- | --- |
| Task | Copy the [Task directive](https://cli.dreamlake.ai/tasks#copy-a-task-reference-for-a-memo) with its Project slug. |
| Agent | Use the full definition ID from [Agents](https://cli.dreamlake.ai/agents). A session ID addresses a different resource. |
| Benchmark | Copy the released `ref` from `dl benchmarks benchmarks list`. Keep the immutable tag and entry. |
| Evaluation | Use the trial UUID from `dl benchmarks runs list`, or copy the installation and job ID pair from [CI/CT runs](https://cli.dreamlake.ai/cict). |

The app also reads `:evaluation[acme-robotics/12345-987654321]`. Keep the
original spelling when editing surrounding prose. Use the
[app picker](https://docs.dreamlake.ai/notes/linked-items/#chat-and-memo-references)
to verify the destination. CLI source and mapped HTML may show the address
literally. They do not establish the reader’s access or resolve private names.

## Read a rendered HTML snapshot

```bash
MEMO_ID=release-plan
dl memos read "$MEMO_ID" --view html > preview.html
```

The CLI writes the complete server-rendered HTML byte-for-byte, with no text
metadata prefix, JSON wrapper, or added newline. It validates the memo identity,
source hash, and revision before emitting output. To inspect the acknowledged
result of an edit:

```bash
ACK=$(jq -er .revision receipt.json)
dl memos read "$MEMO_ID" --view html --if-match "$ACK" > verified.html
```

A revision mismatch exits `3` without output. HTML reads require the matching
server contract and CLI 0.26.2+. They cannot be combined with `--json`, `--since`,
`--format`, `--legacy`, `--linger`, or partial/numbered reads.

## Map an element back to source

| Attribute | Meaning |
| --- | --- |
| Root `data-note`, `data-hash`, `data-revision` | Memo and snapshot identity |
| Root `data-source-type`, `data-offset-unit`, `data-source` | Canonical source and its encoding/unit contract |
| Element `data-start`, `data-end`, `data-map` | Source range and mapping kind |

Decode the root source attribute exactly once. Offsets count Unicode code points,
not DOM UTF-16 units. Atomic mappings require whole-range edits; generated content
has no editable source range. Use the mapped canonical source and original
revision to prepare a patch. Never upload preview wrappers or metadata as the
memo body.

For attaching an HTML file with its own preview URL, see
[Attachments](cli-notes-attachments.md).

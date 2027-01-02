<!-- generated from https://docs.dreamlake.ai/notes/writing.md at 0.1.473 63f2a9bd2; do not edit -->

# Writing and formatting

## Native rich Markdown editor

Memos uses the native rich Markdown editor. The former CodeMirror fallback and
browser experiment switch have been removed, including for browsers that saved
the old fallback preference. Source mode uses Monaco and keeps the same shared
Markdown document.

The native editor keeps canonical Markdown in the same collaborative RTC
document. It supports rich Markdown presentation, formatting and insertion
commands, comments and suggestions, references, folding and section navigation,
Vim mode, audio controls, and collaborator cursors and selections. Memos keep
their existing save, sync, version history, and recovery controls. Switching
between rich presentation and raw Markdown does not change the memo source.
**Settings → Appearance → Memo editor** sets whether memos open in live preview and
whether Vim keys are on; the memo header's controls change the same settings.

In rich presentation, native headings align with the surrounding prose: the
heading marker and its separator whitespace do not add a visual indent. Paragraphs
and lists use consistent spacing. Blank lines between blocks are not shown and are
not caret positions: they render as the space between blocks, and a click or arrow
key that lands there places the caret at the end of the block above or, moving
down, at the start of the block below. Below a code block, rule, table or grid,
the blank line remains a place to start typing a new paragraph. **Home** and
**End** stop at the visible text, skipping hidden heading, list and checkbox
prefixes. These presentation rules preserve the original Markdown, including
heading spaces and line breaks; raw Markdown keeps the source visible.

### Stable prefixes and structural Backspace

List items show their marker in a fixed marker column: bullets, and ordinals
right-aligned with tabular digits. Every kind of marker takes the same width,
so content starts at the same position in every list, and each nested level
indents by the same step whatever the kinds: a checkbox takes the marker's
place, a numbered checklist keeps its number in the marker column with its
checkbox at the content position (or, written `- [ ] 1. item`, shows the
checkbox first and its ordinal after it: a number, letter, Roman or
Chinese numeral, or circled number), and numbers of three or more digits
extend to the left. Every list uses one item spacing, even with blank lines between
items.
The source prefix of a list item (`-`, `1.`, `[ ]`) is hidden. A heading's `#`
or a quote's `>` prefix shows in the left gutter while you edit that line.
Activating a line keeps its body text in the same position and preserves its
wrapping.

Typing a list prefix such as `- `, `* ` or `1. ` at the start of a paragraph
turns it into a list item; `[] ` or `[ ] ` on an empty line starts a checklist
item. In a list:

- **Enter** on an empty item leaves the list; on a nested empty item it first
  moves the item up one level.
- **Tab** and **Shift+Tab** indent or outdent the item with its subtree, and
  number it in its new list.
- **Backspace** at the start of an item's text outdents a nested item one
  level together with its subtree. On a top-level item it removes the marker:
  the text becomes a separate paragraph, and the items after it keep their
  numbers (in `1. 2. 3.`, the third item still shows 3). A second Backspace
  joins that paragraph to the end of the item above. Backspace on an empty
  item after the first deletes it.
- **Option+Backspace** and **Cmd+Backspace** (Ctrl+Backspace on Windows and
  Linux deletes a word) delete back to the start of the item's visible text,
  never its marker or checkbox. At the text start they act as Backspace: an
  empty item is removed and the list stays as it was.
- Pasting a Markdown list with the caret at the end of an item's text, or in
  an empty item, adds the pasted items at that item's level.
- Copying a selection that starts at an item's text includes its marker.

With a collapsed caret at the start of visible text, **Backspace** also
converts an `#`-style (ATX) heading to a paragraph, or removes one quote level.
Within text or at a soft wrap, Backspace performs ordinary character deletion.
**Undo** restores each structural edit as one action. Raw Markdown mode keeps
literal deletion behavior. These changes apply only to the native editor.
Underlined (Setext) headings have no leading marker and retain ordinary
deletion behavior.

### Undo steps

A burst of typing is one undo step; a pause starts the next one. After an undo
or redo, the next edit starts a new undo step rather than joining the one
before it. Typing, Tab and checkbox changes stay responsive in very large
memos.

### Block addresses and handles

The left gutter beside the rich editor shows one thing at a time for the block
under the pointer or caret:

- **Hovering a block's text** shows the block's address, such as `s1.p4` or
  `s1.ul2.li3`, in a small monospace label. A deep address that does not fit is
  cut from its start; the label's tooltip has the full address.
- **Hovering the gutter** shows the block's drag handle. Between blocks it
  belongs to the nearer one; below a list, that is the list's last item.
- **Editing a block** shows its drag handle, or, for a heading, its `#` prefix.

The address, the handle and a heading's prefix never show together. Viewers
who cannot edit see addresses only. These are the same addresses the CLI
prints in [addressed reads](https://docs.dreamlake.ai/memos/html-reads#focused-and-historical-reads), so
you can quote one from the editor in `dl memos read MEMO_ID --tag s1.ul2.li3`.
Addresses are local to one revision.

The native editor does not change the CLI, API, memo format, or permissions.

See [Markdown authoring](https://docs.dreamlake.ai/memos/markdown) for named footnotes and LaTeX math.
Only inline citations are superscript; reference entries use normal-sized
`[1]: ` labels on the text baseline, with a space before their content. Uncited
definitions remain visible, including suggestions, without broken return links.
Rendering never rewrites their source.

Use the DreamLake CLI for supported operations. Use Python or TypeScript APIs only when a required operation is unavailable through the CLI or the task explicitly requires SDK integration.

{/* <!-- skill-entrypoint:start --> */}

### Links and Cmd+K

To make a link in the rich editor, paste a URL or use the Link command.

- **Paste a URL over selected text.** Select the words and paste an `http` or
  `https` URL to get `[words](url)`. This applies only when the selection is one
  line of plain text that isn't already a link, a URL or code. Any other paste
  is inserted as it is.
- **Type `/link` at the start of a line.** The "/" menu's **Link** command
  inserts `[link text](https://)` with the URL selected, ready to type over.

When you are signed in, **Cmd+K** (Windows or Linux **Ctrl+K**) opens the
page’s command palette, including from the rich editor, Vim mode and source
mode. With the cursor in the Memo, **Cmd+/** (**Ctrl+/**) opens the same
palette with `/` already entered. The editor keeps its selection. In developer mode, **Cmd+Enter** can
still hand that selection to the agent. See [Agent conversations](https://docs.dreamlake.ai/agents/background-turns)
for the shortcuts used in a chat or a browser terminal.

## Placeholders

Use square brackets with whitespace immediately inside both brackets for text
that still needs to be filled in: `[ xxxxx ]`,
`[ owner name ]`, or `[ launch date ]`. Memos show these as blue highlighted inline
boxes with visible brackets and inner spacing: `[ owner name ]`. Hover over
a box to see **placeholder**. This works in the editor, table cells and
read-only view. Keep the brackets until you replace
the placeholder with its final value; the saved Markdown remains plain text. `[text]`, `[ text]`, and `[text ]`
are plain text, not placeholders. Empty brackets and whitespace-only content
are not placeholders.

```markdown
Owner: [ owner name ]
Launch: [ launch date ]
Review #note:0123456789abcdef0123101b before publishing.
```

References take precedence: Markdown links such as `[guide](https://docs.dreamlake.ai/memos)`,
reference links with a definition (`[guide][docs]` or `[docs]`), images, and
`#note:<full-memo-id>` keep their reference behavior. Do not turn a reference
into a placeholder. Task markers (`[ ]` and `[x]`) and brackets inside code
are not placeholders. Escape the opening bracket (`\[literal]`) when you want
ordinary bracketed prose without a highlight.

## Inline text color and highlights

Use a color directive to style an inline span in Memos previews, table cells,
and the app’s rendered Markdown:

```markdown
:color[Important]{color="#ef4444"}
:color[Ready]{color="green"}
:highlight[Review needed]
:highlight[Key finding]{color="#60a5fa"}
:color{text="Review needed" color="#f90"}
```

The content is plain text, including any Markdown markers. Escape brackets and
backslashes with a backslash in bracket content. Color values must be quoted:
3, 4, 6 or 8-digit hex colors, or `black`, `silver`, `gray`, `white`, `maroon`,
`red`, `purple`, `fuchsia`, `green`, `lime`, `olive`, `yellow`, `navy`, `blue`,
`teal`, `aqua`, `orange` or `rebeccapurple`. Unknown attributes and invalid colors
remain literal. Code, escaped directives and Markdown links remain literal too.
Selecting a directive in the editor reveals its original editable source;
saved Markdown is unchanged. `:color` changes the foreground; `:highlight` adds
a translucent background tint and keeps the surrounding text color. Omit the
`color` attribute to use yellow: `:highlight[Important]` or
`:highlight{text="Important"}`. Highlights
accept the same colors and plain-text content as color directives, including the
attribute-only form `:highlight{text="Review needed" color="yellow"}`.
Raw HTML and arbitrary CSS styles are not enabled.

See the [Markdown authoring guide](https://docs.dreamlake.ai/memos/markdown) for formatting examples,
color choices, tables and portability. CLI/API HTML snapshots currently keep
color directives as source text.

### Highlight metadata

Attach optional `user` and `comment` strings to a highlight:

```markdown
:highlight[Review needed]{user="bob" comment="Confirm the delivery date"}
:highlight[Key finding]{color="#60a5fa" user="bob" comment="Check the source"}
:highlight[重点 🤖]{comment="First line\nSecond line"}
```

Highlight annotations reuse the Memos inline/sidebar comments toggle. Inline
mode shows no annotation cards or hover popups. Click highlighted text in the
editor to reveal its editable source. Sidebar mode shows the handle and comment
in compact cards in the table-of-contents column, with an edit action for writers.
Cards follow the passages visible in the current viewport; a dense group scrolls
inside the column. Narrow panes fall back to inline mode. Read-only sidebar
cards show metadata without edit controls.

`user` is the canonical public user handle, such as `bob`, not an internal
user ID or a display name. A single leading `@` is accepted; the saved source is
not rewritten. Autocomplete inserts the canonical handle. Compact sidebar cards
show the handle. Legacy display-name values remain literal; the app never guesses
an account from a name. Attribution is self-declared and does not verify authorship
or grant access.

These are plain-text annotations on a highlight, not saved comment threads.
Either field may be omitted; empty strings add no label. Existing plain highlights
and colors keep their behavior. Select the directive in the editor to edit its
source, including metadata. Metadata does not change the highlighted text or
its source offsets, including in table cells and read-only app views.

Attribute values use JSON string escaping: `\"` for a quote, `\\` for a
backslash and `\n` for a newline. HTML in metadata stays text. Unknown or duplicate
attributes and malformed quoting leave the whole directive literal. Use `user`,
not `author`; only `color`, `user` and `comment` are accepted secondary attributes.

Agents should first read the memo and retain its revision, then replace the exact
existing directive using `--if-match` and read it back.
For example, set `MEMO_ID` to the target memo ID and read its legacy ETag
(the replacement helper uses an ETag, not a v2 `rtc:` revision):

```bash
# MEMO_ID is the ID returned by create/list; this edits an existing highlight.
SNAPSHOT=$(mktemp)
dl memos read --legacy --note "$MEMO_ID" --json > "$SNAPSHOT"
REV=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["etag"])' "$SNAPSHOT")
dl memos replace ':highlight[Review needed]' \
  --text ':highlight[Review needed]{user="bob" comment="Check the source"}' \
  --note "$MEMO_ID" --if-match "$REV"
dl memos read "$MEMO_ID" --json
rm "$SNAPSHOT"
```

The existing `memos create --text` / `--file` commands also accept this syntax.
There is no dedicated highlight command: these are ordinary Markdown directives,
so matching text with `memos replace` is enough; no line numbers are needed.

Do not overwrite the whole memo to update one annotation. CLI/SDK storage already
accepts this Markdown; no new client method or package version is required.
CLI/API HTML snapshots retain rich directives as source text; the app renders them.

### Web preview tags

Open a web page beside a Memo with a preview tag:

```markdown
:preview[https://example.com/deck/#slide-3]{title="Slide 3"}
```

The URL is required; the title is optional. Tags work in the editor, tables and
rendered Markdown. A normal click opens the built-in web preview panel beside
the Memo. New targets open as tabs in the existing panel on the right; a right
panel is created only when one is absent. Reopening the exact URL reuses its tab;
different URL fragments retain separate preview tabs. Memo references follow the
same rule. References opened from a side Memo add tabs in that same side panel,
preserving the current Memo and its edits. Modified clicks keep ordinary browser link behavior.
Only absolute HTTP(S) URLs without embedded credentials are accepted. Invalid
syntax, duplicate or unknown attributes, unsafe schemes, code and escaped tags
remain literal text. The saved source is unchanged by rendering.

A target must allow iframe embedding. Its own authentication and framing policy
still apply. A temporary tunnel URL works only while its tunnel and server run.
Browser static rendering retains an inert label before hydration; server CLI
HTML snapshots currently leave preview directives as literal source with the
existing source mapping. They do not load the target or create a panel.

### Embeds

See [Embeds and query arguments](https://docs.dreamlake.ai/memos/embeds) for responsive ratios, fixed
sizes, zoom, and the artifact/preview query API. Inline references stay in the text
flow; `embed` shows a content block; opening a reference shows its standalone
page in the preview/browser.

### Artifact references (development preview)

Use `:memo[id]` for new Memo references. Existing Markdown links remain supported. Rich resources use
Markdown directive notation:

```markdown
:memo[0123456789abcdef01231018]
:artifact[bob/pitch-deck]
:bindr[bindr-id]
:asset-reference[asset-id]{caption="plot"}
:placeholder[owner name]
:chatgpt-content-reference[0]
```

This follows the [remark-directive convention](https://github.com/remarkjs/remark-directive),
a Markdown extension, not core CommonMark. Brackets hold primary content; braces
hold optional named attributes. Resource semantics are DreamLake-specific.
The namespace and artifact ID are both required because artifact IDs are scoped
to their owner; memo IDs resolve globally. Memo extraction and copy-reference
controls produce `:memo[id]` with the full resource ID. Insertion menus and
search/create flows use the same form. Copy URL continues returning a URL.
Memo headers show a clickable `#…` badge with the last six ID characters.
Artifact headers use a copy icon and copy the complete artifact reference,
including its owner namespace. Copying either reference does not create a share
link or change access.

Saved `:note[<full-memo-id>]`, `#note:<full-memo-id>`, `#artifact:bob/pitch-deck`,
`:note{id="note-id"}`, `:artifact{namespace="bob" id="pitch-deck"}` and all
existing attribute-only rich components remain accepted. Do not bulk-rewrite
stored memos. Bare `:note{ID}` and `:artifact{namespace/id}` are invalid.
Secondary attributes currently include asset `caption`; values are double-quoted
JSON strings. Unknown/duplicate attributes, conflicting primary values, missing
fields and invalid IDs remain literal. Preserve exact source on reads and patches.
Placeholder content can escape brackets and backslashes with a backslash.

References grant no access and never change sharing. Missing/inaccessible resources
remain unavailable. Code, escapes and Markdown links stay literal. Imported ChatGPT
citation forms stay unresolved and retain their original source; never invent a
Memo or artifact to replace them. Existing `[ owner name ]` placeholders remain supported.

Click an artifact tag in a Memo or a project's Memo pane to open the reusable
artifact panel to the right of that memo. The memo stays open. Clicking another
reference to the same artifact reuses its panel, including references to a different
slide. Panels retain the artifact viewer's preview, version, zoom and authorized
sharing controls, and use the common draggable tabs and close controls.
Control/Command-click keeps the ordinary artifact link behavior. The current
implementation is a development preview until the companion UI is deployed.

The browser resolves titles through authorized artifact metadata. API HTML
previews map each full token atomically and leave it unresolved, without fetching
private metadata or embedding capability URLs. Artifact tags are implemented in
the local development UI/API; production deployment is not yet verified. There
is no artifact insertion picker yet: type/paste the complete token.

### Fragment reference syntax (development preview)

Use `:memo[id#overview]` or `:memo[id]{fragment="overview"}` to retain a section target.
Existing Markdown links with URL fragments also remain supported.
Artifact directives can also retain a slide target:

```markdown
:memo[0123456789abcdef01231018#overview]
:artifact[bob/pitch-deck#slide-3]
:artifact[bob/pitch-deck#/3]
```

Existing `:note[id#overview]` and `:note[id]{fragment="overview"}` remain
readable. Preserve those saved forms; use `:memo` for new references.
Specify the fragment only once. The parser separates it from the resource ID and
preserves the exact raw token, including percent encoding. Malformed fragments
remain literal. Static API HTML maps the complete reference atomically without
fetching metadata or creating capabilities.

Artifact references pass their fragment to the panel's local `dreamlake.route`.
For example, `:artifact[bob/landing-pages#slide-3]` opens the landing-page copy
at stage 3. Selecting another slide updates the existing iframe without reloading
it or changing the surrounding Memo/project URL. Memo-section scrolling remains
separate from this artifact behavior. An existing artifact ID or an author-defined hash route must supply
the target; do not infer slide numbering or invent a section.

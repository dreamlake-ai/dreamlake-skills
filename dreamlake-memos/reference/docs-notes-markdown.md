<!-- generated from https://docs.dreamlake.ai/notes/markdown.md at 0.1.461 c5da7f6bc; do not edit -->

# Markdown authoring

Write Markdown directly in a Memo. Live preview renders formatting while retaining
the source for editing and collaboration. Use headings for structure, lists for
steps, and color sparingly to emphasize a status or phrase.

## Everyday formatting

```markdown
# Project update

**Decision:** proceed with the pilot.

- Owner: Ada
- [ ] Confirm the schedule
- [x] Review the proposal

Read the [project brief](https://example.com/brief).
Use `status` for inline code.
```

## Template variables

Write named placeholders directly in the memo:

```markdown
Write for {{audience}} about {{topic}}.
Use {{project.name}} as the heading.
```

The editor highlights these placeholders and preserves their Markdown source.
Open the right sidebar, then choose **Variables** from **Sidebar options** to
see each variable once, in order of first appearance. The list follows edits
and the memo revision being displayed. It is read-only: the panel does not
assign values or substitute text.

Names start with a letter or underscore and may contain letters, digits,
underscores, periods and hyphens. Spaces around the name inside the braces are
allowed. Code, escaped placeholders, links and images remain literal and do not
add entries to the Variables panel.

## Footnotes and reference entries

Use a named citation in the prose and a matching definition on its own line:

```markdown
This claim has a source[^robotics]. Another claim uses the same source[^robotics].

[^robotics]: Reference text with a [source link](https://example.com/research).

[^background]: Background reading that is not cited yet.
```

The app renders citations in prose as linked superscripts. Reference entries
use `[1]: ` labels at the same size and baseline as their text, including
a colon and a space before the entry content. They are not superscripts. The
`^` belongs to the Markdown syntax and does not appear in rendered entry
labels. The editor reveals the original syntax when editing it, and source mode always retains it.

Numbers follow first citation order, rather than the spelling of the source key.
Uncited definitions receive numbers after cited definitions and remain visible
in both the editor and read-only view, including any suggested edits inside them.
An entry without a citation has no return link. A cited entry links back from its
editor label; the reader shows separate return links. Inline citations navigate
to their matching definition within the current memo preview.

A defined `[^name]` takes priority over placeholder syntax. A citation without a
matching definition remains literal, as do escaped references and references
inside code. Keep keys and canonical source unchanged when making a display-only
correction; do not replace `[^name]` with its rendered number in saved Markdown.

## LaTeX math

Use `\(` and `\)` for inline math, and `\[` and `\]` for display math:

```markdown
Inline \(x^2 + \frac{1}{2}\) stays in the paragraph.

\[
E = mc^2
\]
```

`\{` is not a display-math delimiter. Math renders in the rich editor and
read-only view while preserving its LaTeX source. Move into the expression to
edit its source. Code spans and fenced code keep these delimiters literal.

## Nested ordered lists

Write ordered lists with numeric Markdown markers (`1.` or `1)`) and indent
children beneath their parent:

```markdown
1. First step
   1. First substep
      1. First detail
      2. Second detail
   2. Second substep
2. Next step
```

The editor and rendered Memos number each list from its first item: an item
shows the list's start number plus its position, as CommonMark renders it, and
later source numbers are not shown. Both `.` and `)` delimiters display as `.`.
Nesting does not change the marker style. Each nested list is indented, with
wrapped lines aligned beneath the item text. Agent conversations number Markdown
lists the same way.

Editing never rewrites a list's numbers wholesale: the editor renumbers only the
items an edit moves, such as an item you indent with Tab, so collaborators'
concurrent edits stay small. The source can therefore hold a list written
`1.`, `3.`, which still displays as 1, 2.

Inside an ordered list, a child list may start at `2.`, `10)`, or another
number; the editor and rendered Memos keep the same nesting and show that start
number. For example, this shows `1.`, `2.` and `10.`:

```markdown
1. Parent
    2) Child
        10. Grandchild
```

Press Tab on an item to nest it under the preceding sibling, or Shift+Tab to
move it back out. Tab leaves the first item at its current level when there is
no preceding sibling; repeated Tab presses do not turn it into a code block.
The shortcuts also work with the caret at the start of the item line.

Four spaces also work for a child beneath `1. Parent`; the indentation must
belong to a parent list item. At the top level, four leading spaces create an
indented code block. In the editor, continuation lines keep their structural
indentation when the cursor moves away; extra spaces within prose still collapse
in live preview without changing the saved source.

Typed `a.`, `a)`, `(a)`, `i.`, `ii.`, `一、`, and `（一）` are plain text,
not Markdown list markers. Chinese text is supported inside ordinary numeric
or bullet lists. A numeric `1)` marker displays as `1.` in the editor and in
rendered Memos.

## Color a phrase

Brackets hold the text; braces follow the brackets and hold named attributes:

```markdown
:color[Needs review]{color="#b45309"}
:color[Ready]{color="green"}
:color[Blocked]{color="#ef4444"}
```

These are DreamLake color directives using the Markdown directive convention
`:name[content]{attribute="value"}`. Standard Markdown has no text-color syntax.
The `:color` directive changes the foreground text color. Use `:highlight` for a
background tint; arbitrary CSS is not supported.

Use a visible word such as “Blocked” as well as color, and check readability in
both light and dark themes. A fixed color stays the same when the theme changes.

### Preview in light and dark themes

The same memo renders an inline phrase and a colored table status in both themes:

![Light theme: red Important text above a table with a green Ready status.](https://docs.dreamlake.ai/images/notes/inline-color-light.png)

![Dark theme: the same red phrase and green table status on a dark background.](https://docs.dreamlake.ai/images/notes/inline-color-dark.png)

Captured from the deployed app using a sample read-only memo. Fixed colors do not
adapt to the theme; choose a color with enough contrast in the theme you use.
The sample uses `:color[Important]{color="#ef4444"}` and
`:color[Ready]{color="green"}`.

### Supported values and text

Color values must be double-quoted. Use 3, 4, 6 or 8 hexadecimal digits after `#`
(the 4 and 8-digit forms include alpha), or one of these case-insensitive names:
`black`, `silver`, `gray`, `white`, `maroon`, `red`, `purple`, `fuchsia`, `green`,
`lime`, `olive`, `yellow`, `navy`, `blue`, `teal`, `aqua`, `orange`, `rebeccapurple`.

Content is plain text: nested Markdown, HTML and nested directives are not rendered.
Escape brackets and backslashes with a backslash. Attribute-only syntax is also accepted:

```markdown
:color[Review \[draft\]]{color="orange"}
:color{text="Ready" color="green"}
```

Place a directive at the beginning of a line or after whitespace or an opening
parenthesis. Select the directive in the editor to reveal and edit its source.
Invalid colors, missing text, duplicate attributes and unknown attributes remain
literal. A backslash before the colon or a code span keeps the syntax visible.
Directives inside Markdown links remain literal.

## Highlight a phrase

```markdown
:highlight[Review needed]
:highlight[Key finding]{color="#60a5fa"}
:highlight{text="Decision" color="orange"}
```

Highlights use a translucent background tint and inherit the surrounding text
color in light and dark themes. They accept the same quoted color values,
plain-text content and escaping rules as `:color`. Select the highlighted phrase
to edit its original source. Omit `color` for yellow; an explicitly empty or
invalid color remains literal.
`==text==` and raw HTML `<mark>` are not supported highlight syntax.

Add `user="bob" comment="Check the source"` alongside `color` to attach plain-text
metadata: `:highlight[Key finding]{user="bob" comment="Check the source"}`.
Use the inline/sidebar comments toggle: inline shows no annotation cards or hover
popups. Sidebar mode shows compact metadata cards in the table-of-contents column,
following passages visible in the current viewport. Click highlighted text in the
editor or use the sidebar edit action to reveal its original source.
Use canonical public handles, not display names or internal user IDs. Attribution
is self-declared; legacy names remain unresolved. See
[Highlight metadata](https://docs.dreamlake.ai/memos/writing#highlight-metadata) for escaping and revision-safe agent edits.

### Highlight preview in both themes

![Light theme: yellow, blue and orange highlights in the live editor and rendered Markdown.](https://docs.dreamlake.ai/images/notes/highlight-light.png)

![Dark theme: the same highlights inherit readable light text.](https://docs.dreamlake.ai/images/notes/highlight-dark.png)

Captured from the app's actual editor and Markdown renderer using
`scripts/highlight-preview.html` (serve with
`pnpm exec vite --config scripts/highlight-preview.config.ts`; add `?dark` for dark mode).

## Use color in tables

```markdown
| Item | Status |
| --- | --- |
| Proposal | :color[Ready]{color="green"} |
| Schedule | :highlight[Needs review]{color="yellow"} |
```

Color and highlights render in Memos live preview, table cells and the app’s read-only Markdown
views. Saved text, revision handling and collaborative edits retain the exact source.
CLI/API HTML snapshots and external Markdown readers may show the directive literally;
they do not automatically gain the app’s color renderer.

## Link resources

Use `:memo[id]` to reference another Memo. Existing Markdown links remain supported:

```markdown
:memo[0123456789abcdef01231018]
:artifact[namespace/artifact-id]
:bundle[namespace/bundle@4#entry]
:viewer[namespace/bundle@4#entry]
```

Both `:memo` and legacy `:note` forms remain readable, including named attributes
and fragments. Prefer `:memo[id]` for new references; never rewrite saved content.

See [Memos](https://docs.dreamlake.ai/memos) for resource attributes and API editing, and
[Linked memo items](https://docs.dreamlake.ai/memos/linked-items) for extracting a list item into a Memo.

## Chat directives

Regular Chat and the built-in agent share Memo's directive validators. Message
source is stored unchanged. Typing `:` opens the insertion menu; typing more
filters it. Arrow keys choose, Enter or click inserts, and Escape dismisses.
Menu selection never sends a message. Complete the selected content slot before
sending. `::` offers standalone leaves and `:::` offers row/column templates.
Code spans, fenced code and URLs do not open this menu.

The inline references below accept the existing inline form and a standalone
block-leaf form with exactly two leading colons. Leaves must occupy their own
line. Triple or longer fences belong only to `row`/`col`; other combinations
remain literal. Invalid or incomplete directives do not activate resources.

| Name | Content and attributes | Context and interaction |
| --- | --- | --- |
| `color` | Text; `color` | Validated CSS color, plain text content |
| `highlight` | Text; `color`, `user`, `comment` | Styled text and review metadata |
| `placeholder` | Prompt text | Display placeholder; no input mutation |
| `insert`, `delete` | Text; `user`, `reason`, `comment` | Display a suggested change only |
| `replace` | Old text; `with`, `user`, `reason`, `comment` | Display old/new text only |
| `comment` | Comment text; `user` | Display comment; no implicit Memo write |
| `memo` / `note` | Memo ID; `fragment` | New authoring uses `:memo[id]`; `:note` remains compatible. A search hit `fragment` (`lines=…&check=…&find=…`) opens the memo at the match |
| `session` | `namespace/24-character-session-id`; `find` | Open session; permissions checked by destination. `find` opens it with those search words found |
| `artifact` | `namespace/id`; `fragment`, `embed`, `inline`, `width`, `height`, `zoom`, `border` | Permission-checked metadata; open or inline frame |
| `preview` | HTTPS URL; `title` and the same embed options | Safe external preview; does not carry application credentials |
| `asset-reference` | Asset ID; `caption` | Permission-checked asset metadata and download |
| `bindr` | Bindr ID | Resolve accessible Bindr and open its location |
| `file` | `files/path` | Needs explicit owning Memo and file-opening callback; context-free Chat disables it |
| `dashboard` | `namespace/project/folder` | Open the dashboard for that path |
| `experiment` | `namespace/project/run` | Open the specified experiment |
| `project` | `namespace/project` | Open project |
| `folder` | `namespace/project/folder` | Open folder |
| `task` | `namespace/project-slug/task-id` | Opens the exact Project Task |
| `agent` | `namespace/agent-id` | Opens a custom agent definition |
| `benchmark` | `namespace/bundle@v1.2.0#entry` | Opens the released benchmark at its pinned snapshot |
| `eval` / `evaluation` | `namespace/run-id` | Opens a Harbor trial or a GitHub-backed evaluation run |
| `bundle` | `namespace/bundle[@version][#entry]` | Permission-checked card (thumbnail, kind, title, displayed version); opens the bundle or entry page. See [Bundles](https://docs.dreamlake.ai/memos/linked-items#bundles) |
| `viewer` | `namespace/bundle[@version]#entry`, `library:namespace/library#asset` or `scene:namespace/scene[@version]`; `embed` (`true`/`false`), `height` (120–2000 px) | 3D Preview card; a click opens the Preview panel beside the memo. `embed="true"` shows the live 3D preview inline. See [3D previews](https://docs.dreamlake.ai/memos/linked-items#3d-previews) |
| `chatgpt-content-reference` | Imported citation index | Unresolved marker; does not invent a citation target |
| `video` | HTTPS URL or Memo `files/path`; required nonempty `title`, optional paired `width`/`height` | Standalone `:video` or `::video`; attachment media needs its explicit owner |
| `grid` | `:::grid{columns=2}`; 1–6 columns, default 2 | Equal-width cells wrap into rows; stack below 480px |
| `row`, `col` | Balanced fences of three or more colons | Row container; grouped columns require a shorter fence than their row |

See [Chat and Memo references](https://docs.dreamlake.ai/memos/linked-items#chat-and-memo-references)
for copyable examples and the two evaluation ID formats.

Legacy brace-attribute rich tokens, `#artifact:namespace/id`, imported ChatGPT
private-use citation markers and `:contentReference[oaicite:…]{index=…}` remain
readable. Existing Memo `#note:…` references, placeholders, `<Lead>`, template
variables and `<Columns>` are compatibility features, not new colon directives.
Ordinary Markdown, math and footnotes retain their existing surface-specific
behavior. New Chat menus generate `:memo[id]`; legacy `:note` remains readable.

```markdown
::highlight[Needs review]{color="yellow"}
::artifact[namespace/artifact-id]{embed="4:3"}

::::row
:::col
First column heading

First column detail
:::
:::col
Second column
:::
::::
```

A Chat embedded next to a Memo does not borrow that Memo's attachments or editing
authority. Resource menus search the explicit Chat/agent namespace; assets also
need project context. Missing context and inaccessible resources remain explicit.
Rendering a reference neither grants access nor executes a command. Review markup
in a message never accepts or rejects edits in a document.

The built-in agent receives a compact capability hint and can retrieve this
reference through `dreamlake_web_read` when available. It should use only known
resource IDs, look up exact syntax when needed, and keep ordinary answers plain.

## Lists, numbered checklists and grids

Use `- item` for bullets, `1. item` for numbered steps, `- [ ] item` for
checks, and `1. [ ] item` for a numbered checklist. Use `[x]` for a completed
check. **Numbered checklist** in the `/` menu inserts the combined form, and
**Ordered checklist** in a block's **Turn into** menu converts existing items.
The number stays visible when you check the item.

To show the checkbox before the number, write the number after the checkbox:
`- [ ] 1. item`. Type `[ ] ` on an empty line, then `1. `, or choose **Check
list with numbers** in the `/` menu or in **Turn into**. The checkbox lines up
with other checklists, and the number follows it, right-aligned in a column
the list's items share. As in an ordered list, the shown number is the list's
first number plus the item's position, so adding, removing or moving items
never rewrites the others; **Enter** continues with the next number. Both forms
can appear in one memo.

The ordinal after the checkbox can be a number (`1.`, `1)` or `1、`), a letter
(`a.`, `A)`), a Roman numeral (`i.`, `IV.`), a Chinese numeral (`一、`, `十二.`)
or a circled number (`①`). Each list shows its first item's style and
delimiter, and **Enter** writes the next ordinal in that style. A space must
follow `.` or `)`; after `、` it is optional, and a circled number needs no
delimiter. A single letter counts as a letter (`c.` is the third item), except
`i`/`I`, which starts a Roman list.

```markdown
- [ ] 1. Freeze the evaluation set.
- [x] 2. Review failures.

* [ ] a) Collect logs.
* [ ] b) Write the summary.

- [ ] i. Baseline
- [ ] ii. Candidate

* [ ] 一、准备数据
* [ ] 二、跑评测

- [ ] ① Draft
- [ ] ② Review
```

In CommonMark, two lists with the same marker separated only by a blank line
merge into one list. When an edit would leave two adjacent lists that should
stay separate, the editor gives the new one the other marker of its family
(`-` and `*` for bullets, `.` and `)` for numbers), so they remain distinct
lists. Both still display the same bullet or `.` delimiter.

A list has one item spacing. A blank line between items (a "loose" list in
CommonMark) does not add space between them; paragraphs within one item keep
paragraph spacing. Indent continuation paragraphs and child lists to the
parent's text column (three spaces for `1. `; two for `- `). Every kind of
marker (bullet, number, checkbox) takes the same width, so every list's
content starts at the same column and each nested level indents by the same
step. A checkbox takes the marker's place; a numbered checklist keeps its
number in the marker column and its checkbox starts the content, with the text
after it. Numbers of three or more digits extend to the left. The last block
has no extra trailing margin.

Collapse an item with its chevron to keep its first line. Expand it to recover
its paragraphs and nested lists; sibling items and nested fold states are
independent. Folding is a local view state and does not rewrite Markdown.

```markdown
1. [x] Freeze the evaluation set.

   Keep the scene manifest and random seed with the report.
2. [ ] Review failures before approving the release.

   Separate collisions, timeouts and slow responses.
3. [ ] Record the rollout owner and rollback trigger.
```

A grid distributes cells into equal-width columns across as many rows as needed.
Use **Grid** in `/`, or type `:::grid`. Omit the attribute for two columns;
`columns=1` through `columns=6` are supported, including quoted values such as
`columns="3"`. The grid stacks into one column when its memo is narrower than
480px. Each top-level block is a cell; `:::col` groups several blocks into one
cell, inside an outer fence with more colons. Rows, grids and grouped columns
cannot be nested inside one another. As with rows, grids are top-level only;
unsupported attributes or malformed/unclosed fences remain visible source.

[Download the complete example memo](https://docs.dreamlake.ai/examples/evaluation-release-brief)
and paste it into a disposable Memo to try folding and checkbox changes.

This fictional evaluation brief keeps the result, remaining work and rollback
plan together; the numbers illustrate the format rather than a real benchmark.

```markdown
::::grid{columns=2}
:::col
### Baseline

92% success over 500 held-out episodes; 84 ms median response.
:::
:::col
### Candidate

95% success on the same episodes; 89 ms median response.
:::
:::col
### Go criteria

1. [x] No training-scene overlap
2. [ ] Review collision clips
3. [ ] Meet the response budget
:::
:::col
### Rollback

Owner: release engineer. Restore the baseline if collisions increase or
latency exceeds the response budget in two consecutive windows.
:::
::::
```

Click the space around a grid's cells or move the caret onto it to edit its
source. Images keep their captions and open in the memo image viewer. Markdown
exports preserve the fences; other Markdown viewers may show them as text.
The built-in agents can author these forms in Memos and Chat using the same
syntax. Checkboxes in read-only output display status; they do not update a memo.

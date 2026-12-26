---
name: dreamlake-memos
description: "Work with DreamLake Memos: find by meaning or prefix, read and edit with revision guards, inspect presence and selections, compare recent changes, manage versions and files, create or summarize memos, file into Projects, share by invitation or expiring link, link resources and transfer ownership. Use the Python SDK only for explicit SDK integration or a documented CLI gap."
---

# DreamLake Memos

Requires `dreamlake-cli` (install, login, environment). Before the first live
read or edit, [set and reuse the task identity](actions/identity.md). For Project work,
use the project-discovery action of `dreamlake-cli` once per working folder.
Use verified Memo IDs directly. Otherwise start with `dl memos list` for an
existing Memo. A media upload alone needs no Memo. Choose the matching action.
Every body edit also follows `edit`, including
an edit made while creating, linking or filing resources:

| Request | Action |
| --- | --- |
| Agent identity, contributing sessions, optional GitHub source (attach, fix, read back) | [identity](actions/identity.md) |
| Find memos by meaning (any language, optionally within one folder such as a BBS) or by title prefix | [search](actions/search.md) |
| Read: outline, section, element, delta, snapshot, comment targets; explicit Python SDK read | [read](actions/read.md) |
| Edit with a revision-guarded patch; Markdown authoring rules | [edit](actions/edit.md) |
| Save checkpoints, browse history, recover a retained draft or uncertain save | [versions](actions/versions.md) |
| Who is present, human selection, recent changes or unavailable observations | [observe](actions/observe.md) |
| Keep presence and receive live edits | [watch](actions/watch.md) |
| Get an image URL for Markdown or HTML | [media](actions/media.md) |
| Attachments: upload, list, download, preview, share, move, copy, write, recover | [attachments](actions/attachments.md) |
| Create a memo or a namespace profile introduction | [create](actions/create.md) |
| Read or set the catalog summary | [summary](actions/summary.md) |
| File into a Project, change its folder, inspect filing | [move](actions/move.md) |
| Related resources, tmux references and explicit action directives, sessions, activity history, new Memo references, saved legacy references, `:artifact[...]`, `:dashboard`/`:experiment`/`:project`/`:folder` references, Chat and Memo links with `:task`, `:agent`, `:benchmark`, `:eval` or `:evaluation`, `:bundle[...]` references, extraction, side panel, placeholders | [references](actions/references.md) |
| Share: invite people by email, signed-in links with an end date, who has access, remove, reset | [share](actions/share.md) |
| Transfer a standalone Memo to another namespace | [transfer](actions/transfer.md) |

Moving a whole Project with its Memos is the `projects` action of `dreamlake-cli`;
linking a write to the agent's session is its `session-links` action. Artifacts
referenced from Memos are published with `dreamlake-artifacts`; Tasks that link
Memo items are managed with `dreamlake-tasks`.

## Rules that apply to every action

- Built-in agent: its Memo tools are `dreamlake_memo_<action>` (read, outline,
  find, search, semantic_search, grep, list, create, append, replace, ...).
  Search the tool catalog for "memo" plus the action.
- Identity: set both `DREAMLAKE_AGENT_ID` and `DREAMLAKE_AGENT_NAME` once and
  inject the same literal values into every shell call; concurrent tasks need
  distinct IDs. Respect an explicit request for unattributed work.
- Provenance: contributing sessions and GitHub source are optional context.
  Missing or invalid source never blocks or delays a create or edit.
- References: copy the returned canonical Memo directive with its verified full
  ID; never author a new legacy `:note` reference or substitute a title. Follow
  [references](actions/references.md); preserve saved legacy source unrelated to the edit.
- Before body edits, follow [edit](actions/edit.md): publish concrete presence
  intent and save a reviewed before checkpoint; verify the acknowledged edit and
  its after checkpoint. A revision guard alone is not a named version. Use pending
  redlines for human prose unless direct editing is authorized. Never replay an
  accepted body write for missing metadata; report incomplete steps explicitly.
- Revision: retain complete source, opaque revision and content hash using the
  [edit action](actions/edit.md), patch against that exact revision, and read
  the acknowledged revision back. On 412 or 409 stop, keep baseline and draft,
  and reconcile; never `--force`, never swap in a fresh baseline to make an old
  patch pass, never copy and delete a Memo, never pass a legacy ETag as a revision.
- Versions: every command has a floor. Check installed `--help` before using
  `presence` (0.31.0), `media upload` (0.37.0), `tag`/`hist`/`read --version`
  (0.44.1), `move` and `--project` filing (0.45.1), attachment recovery (0.48.2),
  session links (0.78.0), `transfer` (server-admitted plan), folder moves (0.87.0),
  `share invite`/`rotate`/`--expires` (0.166.0), `share invite --access-expires`/
  `share access-expires` (0.169.0), and `search --semantic`/`--prefix` (0.199.0).
- Agent markup bodies are literal Markdown: never HTML-render, DOM-parse or
  re-escape them; keep one source range and the original revision.
- Prefer the smallest read that answers the question; use `--json` only when a
  program parses the output.

## Canonical source

Product facts live on the documentation sites: docs.dreamlake.ai (the Memos
product guide and its activity, embeds, linked-items, markdown and panels pages),
cli.dreamlake.ai (the Memo command pages) and viz.dreamlake.ai. Every page is
fetchable as Markdown at `<page-url>.md`, and each site's full corpus is at
`<site>/llms-full.txt`. `reference/` holds the pages listed in `skill.json`
`docs[]`, fetched by CI as `reference/docs-<slug>.md` and
`reference/cli-<slug>.md`; do not edit them.

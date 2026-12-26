<!-- generated from https://docs.dreamlake.ai/notes.md at 0.1.417 5dfd5f5a6; do not edit -->

# Memos

Memos were previously called Notes. Existing `/notes` URLs redirect to `/memos`; API fields, saved references, and document IDs remain compatible.

Read [Markdown authoring](https://docs.dreamlake.ai/memos/markdown), [Embeds and query arguments](https://docs.dreamlake.ai/memos/embeds),
[Panels](https://docs.dreamlake.ai/memos/panels), and [Linked memo items](https://docs.dreamlake.ai/memos/linked-items) for focused guides.
The [Memos API design](https://docs.dreamlake.ai/memos/api) specifies the unreleased shared-interface
target with tabbed CLI, TypeScript, Python and model-tool examples. Its proposed
methods and guarantees are not a claim of installed-client or server support.
The detailed guides and CLI/API reference are on the pages below.
[Whole Project and owned resources transfer](https://docs.dreamlake.ai/memos/sharing#whole-project-and-owned-resources-transfer)
includes Artifact/Env with CLI 0.64.0+ or SDK 0.31.0+ and the matching backend;
CLI 0.63.0 / SDK 0.30.0 support the Memo-only manifest. Standalone Memo transfer
across namespaces remains unsupported. Dated release notes below describe their
original verification scope.

**Release status — October 9, 2026:** the serving API includes the verified
saved-version catalog readers, attachment compatibility readers, transactional
attachment sharing, atomic attachment move/trash, and enabled immutable attachment
uploads. The verified API release now also includes atomic attachment copy and
named-version catalog publication by default. Durable attachment purge remains
disabled. Strict runtime verification and read-only metadata/header checks do not
establish production attachment-copy, saved-version-write or user acceptance.
That October 9 verification did not enable a transfer adapter or establish
continuous Memo-read availability.

**Attachment journal release — October 10, 2026:** the known-byte text/copy
publication journal and admitted-only cancellation are enabled in the strictly
verified API release `5d64f024`. Its running image and digest were verified;
selected status checks returned anonymous 401 and authorized 404 with `no-store`.
Those two read-only checks performed no attachment write, body read, RTC call or
provider-failure recovery. CLI 0.48.2 public npm/native distribution and isolated
Linux installations are verified; the other seven OS targets were byte-verified,
not runtime-tested. Raw upload journaling, durable
purge and transfer adapters were disabled in that release. Current whole-Project
transfer support is documented separately below.

  A memo is a collaborative Markdown document. This is how a script — or a
  coding agent working through bash — edits one while people have it open.

See [Panels and agent control](https://docs.dreamlake.ai/memos/panels) for artifact previews, pinned tabs,
and programmable native layouts. The session-library button in the chat tab
row opens an available terminal beside the memo, keeping the editor in place.
Session permissions remain separate from memo permissions.

In live preview, an opening H1 with content below it is positioned
above the viewport once, before interaction. Scrolling back to the title keeps it
visible; typing, blur, and idle time do not automatically hide it again. Raw
Markdown, title-only memos, and explicit search or section navigation retain
their existing behavior. Formatting remains enabled while editing. Vim visual
selections remain visible in both rich and raw views. Each connected browser session shares its cursor and selection, including other sessions of the same account. Clearing a selection updates it immediately; leaving editor focus removes its shared cursor and selection. Hidden tabs leave visible presence. Visible sessions renew presence every 30 seconds; peers expire after 90 seconds without renewal. Cursor labels size to their names, capped at 20 characters of display width with ellipsis. Remote text updates preserve the
visible text position in the memo pane; a new scroll gesture, keystroke, or
selection takes precedence over a pending viewport correction.

Use a collaborator avatar to navigate to its current cursor when the location is
available. A cursor at the beginning of the memo shows a popup saying
**Cursor is at the start of the memo** and leaves your view in place. An avatar
without a current cursor shows a popup saying **No location available**. Other
available cursor locations support the existing jump action.

History timeline previews return to the current working draft when the pointer
leaves the timeline. An explicitly placed edit marker or selected change range
keeps its historical view open; clicking a version label alone does not pin it.

## Catalog search filters

Open **Memos** and select one namespace.
In your personal catalog, select a sharing owner's namespace to see Memos
they shared with you. Personal namespaces show matching Memos regardless of
who created or edited them.

In an organization you belong to, you can filter by visibility and by person.
The person filter starts at **all**. Choose **created by me** for Memos
you originally created. **my contributions** includes those Memos and any
with a recorded edit by you. Click the active filter
to change it. The browser remembers your choice for Memos under your account.

DreamBot can list or search a namespace’s Memos by creator, creation time
and visibility. In an organization you belong to, DreamBot can use `creatorName` to resolve a unique member. For an ambiguous name, give it the creator’s personal namespace handle or user ID.
For “today,” specify a time zone if the conversation has not established one.
The tools `dreamlake_notes_list` and `dreamlake_notes_search` pass
`createdBy`, `createdSince` (inclusive) and `createdBefore` (exclusive)
to `GET /namespaces/:slug/notes` (listing) and `GET /memos/search` (search).
Both timestamps require a UTC offset.
The API applies the filters before counting and paginating visible Memos.
Rows include the creator’s user ID and creation timestamp. Cross-namespace search (`GET /memos/search?scope=all`) also accepts creator IDs, handles and creation-time bounds. Name lookup requires one organization namespace. Check the returned coverage and follow the cursor to continue a federated search.

## In this section

- [Writing and formatting](https://docs.dreamlake.ai/memos/writing): the editor, placeholders, color, highlights and references.
- [Markdown authoring](https://docs.dreamlake.ai/memos/markdown) and [Embeds and query arguments](https://docs.dreamlake.ai/memos/embeds).
- [Images, rows and video](https://docs.dreamlake.ai/memos/rows): `:::row` blocks, the image viewer and video.
- [Linked memo items](https://docs.dreamlake.ai/memos/linked-items).
- [Browse, create and organize](https://docs.dreamlake.ai/memos/browsing): the catalog, archive, projects and Bindrs, create, duplicate, summaries and links.
- [Collaboration and review](https://docs.dreamlake.ai/memos/collaboration): sync, suggested edits and comments.
- [History and saved versions](https://docs.dreamlake.ai/memos/history).
- [Sharing, access and transfer](https://docs.dreamlake.ai/memos/sharing).
- [Files and attachments](https://docs.dreamlake.ai/memos/files).
- [Session and resource activity](https://docs.dreamlake.ai/memos/activity).

The **Memos API** section covers programmatic access: the [Memos API design](https://docs.dreamlake.ai/memos/api),
[reading, editing and search from the CLI](https://docs.dreamlake.ai/memos/cli-editing),
[Memos v2 merge and exact patches](https://docs.dreamlake.ai/memos/v2), [agent presence](https://docs.dreamlake.ai/memos/agent-presence)
and [HTML reads](https://docs.dreamlake.ai/memos/html-reads).

## Install

**CLI**

```bash
curl -fsSL https://dl.dreamlake.ai/install.sh | bash
dl login
```

**Python**

```bash
pip install dreamlake
dl login
```

Both read the same saved login. `pip install dreamlake` installs the Python
SDK; install the standalone CLI using the CLI tab before running
`dl login`. The Python package is not the supported CLI installer.

## For coding agents

```bash
dl init                          # once: pick your agent and scope
dl skill install dreamlake-memos
```

`dl skill update` then updates it. `dl init` chooses between
your user directory and one project, and the `dreamlake-cli` skill that the
Memos skill requires is installed with it. Without the CLI, download
`skills.tar.gz` from the latest
[dreamlake-skills release](https://github.com/dreamlake-ai/dreamlake-skills/releases/latest)
and copy `dreamlake-memos/` and `dreamlake-cli/` into your agent's skills
directory.

The skill's reference pages are fetched from this guide's published
Markdown; its procedures are written in the
[dreamlake-skills](https://github.com/dreamlake-ai/dreamlake-skills) repository.
Correct a fact here first and a step there; see [Skills](https://docs.dreamlake.ai/dev/skills).

## Source

A memo can carry an optional GitHub source (repository, directory and commit).
The CLI attaches it automatically from your checkout; you can add, change or
clear it by hand. It is never required. See [Memo source](https://docs.dreamlake.ai/memos/activity#memo-source).

## Saved URLs

Save web and DreamLake addresses as [link files](https://docs.dreamlake.ai/links) in Project, Source,
and Bindr file lists. They use the ordinary file preview and actions.

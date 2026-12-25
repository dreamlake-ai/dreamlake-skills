# Create a memo

Use this when asked to make a new memo. Titles can repeat; retain the returned
memo ID for future commands and browser links.

```bash
dl memos create "Design Doc" --text "# Design Doc"
dl memos create "Design Doc" --file draft.md --project my-project   # file at creation (CLI 0.45.1+)
```

Add `--public` only when the request explicitly asks for a public memo
(visibility default: [quick start](../reference/cli-notes-getting-started.md#quick-start)).
For larger body content, use `--file draft.md`. If the request includes a catalog summary, use the
[summary action](summary.md) with the returned Memo ID.
`--project SLUG` is repeatable and absent in CLI 0.44.3
and earlier; see [move](move.md) for filing rules. See
[create and list](../reference/docs-notes-browsing.md#create-and-list).

Inside a GitHub checkout, the CLI release that ships source detection attaches
the repository, project-relative directory and `HEAD` commit automatically. To
record a different source, add `--repo-url` and `--repo-path`; omit both when
none applies. Source is optional; never delay creation for it. See
[optional GitHub source](identity.md#optional-github-source).

To give a namespace a profile introduction, title the memo with the namespace
slug and add `--public` only when the user asked for it to be shown publicly.
Confirm the returned slug equals the namespace slug; an existing memo with that
slug makes the new one receive a suffix, so make that memo public instead. See
[profile introduction](../reference/docs-notes-browsing.md#profile-introduction).

When linking the result into a Memo or Chat, retain the returned ID and use the
[reference action](references.md). Do not substitute the title or retry an
uncertain creation to obtain a link. Read back both identity and inserted source.

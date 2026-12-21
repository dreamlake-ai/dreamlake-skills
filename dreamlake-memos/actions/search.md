# Find memos by meaning or by title prefix

Choose the search by what the user knows:

- The exact words or a pattern: literal search, `dl memos search "<words>"`.
- A question or topic whose wording is unknown, in any language: `--semantic`.
  When the request names a folder (a BBS or discussion folder, a project area),
  pass it as `--folder`; results never come from outside that subtree.
- The start of a title, such as `R0 / 1 /`: `--prefix`.

```bash
dl memos search --help   # --semantic and --prefix need CLI 0.199.0+
dl memos search "who decided Codex runs inside the one chat?" --semantic \
  --folder dreamlake/product-design/unified-agent-sessions/bbs --namespace acme
dl memos search "部署失败怎么回滚" --semantic --namespace acme --limit 5
dl memos search "R0 / " --prefix --namespace acme
```

Then:

1. Open each result you rely on with the [read action](read.md), at the section
   and lines the result names. A snippet is a pointer, not the memo.
2. Weigh `relevance`: `high` and `medium` usually answer the question; treat
   `low` as a lead to check. No result means nothing in that scope answers it:
   say so and offer a wider folder or a literal search; never present an
   unrelated memo as the answer.
3. Memos listed as still being indexed matched the query literally; open them
   as well.

Exceptions:

- `semantic search is unavailable`: the service is starting; retry in a
  minute, or search literally meanwhile.
- `folder_not_found`: the path is wrong or not readable to you; list folders
  with `dl folders list` rather than guessing a nearby folder.
- Archived memos are not searched by meaning; use literal search with
  `--include-archived` for them.

For flags, limits and output fields see
[Search by meaning or by title prefix](../reference/cli-notes-getting-started.md#search-by-meaning-or-by-title-prefix-01990).

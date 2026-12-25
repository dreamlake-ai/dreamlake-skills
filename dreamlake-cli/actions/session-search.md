# Find past sessions by meaning, exact words or title start

Choose the search by what the user knows:

- A question or topic whose wording is unknown, in any language ("the session
  where we fixed the gripper calibration"): `--semantic`.
- Exact words, an ID, a path, a repository or a machine: keyword search,
  `dl sessions search "<words>"`.
- The start of a title: `dl sessions --prefix "<text>"`.

```bash
dl sessions search --help   # --semantic needs CLI 0.203.0+
dl sessions search "how did we fix the gripper calibration?" --semantic --namespace acme-robotics
dl sessions search "为什么 staging 部署失败" --semantic --page-size 5 --json
dl sessions search "grasp failures" --semantic --scope available
```

Then:

1. Give the user each result's link as printed. It opens the session in the web
   app scrolled to the matching passage and highlighted; never rebuild it from
   the ID or drop its `message`, `range` or `check` parameters.
2. A passage is a pointer: quote it only with its link. Text output prints each
   session's best passage on one line; `--json` returns up to three full
   passages per session, each with its own `url`.
3. Weigh `relevance`: `high` usually answers the question, `medium` is a lead to
   check. No result means nothing in that scope matched by meaning: say so and
   offer keyword search or a wider scope; never present an unrelated session as
   the answer.
4. Search your own sessions unless the user names a person or team (`--owner`,
   `--team`) or asks for everything readable (`--scope available`). The scope
   never widens by itself.
5. When the output says sessions are not indexed yet (new ones are indexed
   within minutes) or could not be searched, also run the keyword search it
   prints.

Exceptions:

- `semantic search is unavailable`: the search service is starting or busy;
  retry in a minute, or use keyword search meanwhile.
- `this server does not offer semantic session search`: use keyword search.
- Only sessions with uploaded conversation text are searched; a Codex or Claude
  session synced as metadata only is found by keyword search on its title,
  path or repository, not by meaning.

For flags, limits and output fields see
[Search by meaning](../reference/cli-sessions.md#search-by-meaning-02030).

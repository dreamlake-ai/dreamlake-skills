# Read or update a memo summary

Use the authenticated Memo metadata API for catalog summaries. Before your
first live Memo read or edit, set the [task identity](identity.md).

1. Read `GET /notes/:noteId` using the stable Memo ID. Inspect the nullable
   `summary` and confirm the namespace before making a change.
2. To set the summary, send the requested text as the `summary` field of
   `PATCH /namespaces/:slug/notes/:noteId`. To clear it, send JSON
   `{"summary": null}`.
3. Read the metadata again and compare the returned summary with the request.
   Keep the collaborative body and version history out of this operation.

See [Memo summaries](../reference/docs-notes-browsing.md#memo-summaries)
for permissions and length limits.

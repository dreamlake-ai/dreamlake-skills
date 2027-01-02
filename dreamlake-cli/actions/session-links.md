# Link resources and agent sessions

## Find sessions and agents in a folder or Bindr

```bash
dl associations --help
dl associations list folder FOLDER_ID --namespace lab
dl associations list bindr BINDR_ID --namespace lab
```

Use the selected project's namespace. Continue through the visible pages.
To work backwards, list the saved session or agent under its own namespace.

1. Confirm the requested pair using the IDs from `dl sessions list` or
   `dl agents list` and `dl folders list` or `dl list bindr`. Do not infer
   an ID from a title, a local directory or a provider UUID.
2. When asked to change a link, use `dl associations add --help` or
   `dl associations remove --help`. Put the session or agent first.
   Give the destination namespace explicitly when it differs.
3. Read both sides back. After a timeout, inspect them before retrying.
   Report a denied or unavailable lookup separately from an empty page.

For example, attach a saved session from a personal namespace to a team folder.
The second example removes one agent reference while keeping the agent.

```bash
dl associations add session SESSION_ID folder FOLDER_ID --namespace alex --target-namespace lab
dl associations list session SESSION_ID --namespace alex
dl associations remove agent AGENT_ID bindr BINDR_ID --namespace lab
dl associations list agent AGENT_ID --namespace lab
```

Never share a session, open a terminal, publish an agent or change a grant
to make a link work. For an explicit SDK request use the documented
[Projects API and examples](../reference/cli-projects.md). If the installed
client, service or requested SDK lacks the operation, explain that gap.

## Link a contributing session

Confirm which session contributed and verify the exact resource and version.
Keep the original access scope. Read back the relationship from both ends
where supported. Never enable a collector or upload a conversation to
repair a link. Check [conversation export](../reference/cli-sessions.md#optional-conversation-upload-0790)
before using an older CLI in a shell with `DREAMLAKE_CONVERSATION_FILE`.
Keep that setting out of metadata-only commands.

The CLI uses a saved terminal session ID and namespace when supplied. Otherwise
it resolves a native UUID from `CODEX_THREAD_ID`, from `CLAUDE_SESSION_ID`
(falling back to `CLAUDE_CODE_SESSION_ID`) or, from CLI 0.216.0, from the
`ANTIGRAVITY_CONVERSATION_ID` of Antigravity (AGY). IDs of two agents at once
are ambiguous. `DREAMLAKE_AGENT_ID` alone does not establish session identity.
For Memo edits the server records confirmed changes using presence/session
headers. After an Artifact push the CLI attempts a separate session link.
A failed metadata request leaves the successful content write in place.

Retry only the link, never the content write:

```bash
dl sessions link SESSION_ID --namespace SESSION_NAMESPACE --resource-namespace NOTE_NAMESPACE --note NOTE_ID --json
dl sessions link SESSION_ID --namespace SESSION_NAMESPACE --resource-namespace ARTIFACT_NAMESPACE --artifact ARTIFACT_ID --json
dl sessions link SESSION_ID --namespace SESSION_NAMESPACE --resource-namespace ANNOTATION_NAMESPACE --annotation ANNOTATION_NAME --json
dl sessions resources SESSION_ID --namespace SESSION_NAMESPACE --json   # readable linked Memos, Artifacts and Annotations
```

Do not repush an artifact or replay a successful edit to produce a link, and do
not infer historical authorship or contributors from titles. Read-only work adds
no affiliation; resource sharing and linking never grant terminal access. See
[link memos and artifacts](../reference/cli-sessions.md#link-memos-and-artifacts-0780).

## Sessions and GitHub source as optional provenance

Contributing sessions and GitHub source (repository, project-relative
directory, commit) are two optional links that help recover where a Memo or
Artifact version came from. Session links keep the automatic mechanism above.
From the CLI release that ships it, a write run inside a GitHub checkout also
attaches the source automatically (`DREAMLAKE_SOURCE_DETECTION=0` turns it off).
Neither is a write permission: a missing link or source never fails or delays
the content write, and neither is proof of authorship.

To recover context, read both back: `dl sessions resources` or
`dl resources sessions` for the sessions, `dl memos source MEMO_ID` or the
artifact version's source for the code, then open the session and the
repository at the saved commit. Add or fix the source manually through the
`identity` action of `dreamlake-memos` or the `publish` action of
`dreamlake-artifacts`.

## Register a missing native session (CLI 0.82.0+)

With the matching API, a missing native session is registered as metadata only
after a successful content write; no host discovery, enrollment repair or
terminal start is needed. New organization sessions are private. New personal sessions default to public; set
`DREAMLAKE_SESSION_VISIBILITY=private` before the write for a private new record;
existing privacy is preserved. If that metadata step fails, never replay the
write: run `dl sessions register --provider codex --session <native-uuid>
--cwd /original/directory`, then link the returned saved ID as above. From CLI
0.216.0, `--provider agy` does the same for an AGY session; it is private by
default, and DreamLake cannot store its transcript or send to it. See
[registration and visibility](../reference/cli-sessions.md#registration-and-visibility-0820).

## Upload a conversation export (CLI 0.79.0+, opt-in)

Only after the owner requests a specific export, verify the saved session,
native identity, file and audience. Use a separate command.

```bash
dl sessions upload-conversation SESSION_ID --namespace SESSION_NAMESPACE --file EXPORT --json
```

Leave the export out of future writes. Never turn this decision into
a directory-wide grant. A missing, mismatched or unavailable
archive never fails the content write; retry only the upload. The archive is
readable history under the saved session's permissions, not a portable native
resume state: the original host keeps its native conversation state and an
archive cannot migrate it. Uploads never open a terminal. Review custom secrets
before selecting an export; client and server redact recognised credentials but
not exhaustively, and unrelated conversations must never be collected. A Memo's
contributing-session row opens the saved terminal in the panel to the right
without requiring an archive; when the descriptor has no verified host binding
the panel explains it and **Check connection again** reloads the descriptor
without selecting a host. Identity, size and access limits:
[optional conversation upload](../reference/cli-sessions.md#optional-conversation-upload-0790).

## Record relationships and inspect related work

```bash
dl resources --help
dl resources link note MEMO_ID annotation ANNOTATION_CATALOG_ID --json
dl resources relationships note MEMO_ID --json
dl resources history annotation ANNOTATION_CATALOG_ID --json
dl resources sessions annotation ANNOTATION_NAME --namespace ANNOTATION_NAMESPACE --json
```

1. Check the installed command surface and the matching API release. If either
   lacks the operation, report that limitation; do not invent an endpoint or
   create a replacement resource.
2. Resolve both exact resources from current metadata. Follow the
   [identity and permission contract](../reference/cli-sessions.md#resource-relationships-and-history)
   before selecting identifiers. Keep catalog identities separate from
   publication IDs or URL slugs, and distinguish a saved terminal session from
   an attribution context. Never infer identity or authorship from similar titles.
3. Record only the requested relationship or session association. A Memo body
   reference is a separate content edit owned by `dreamlake-memos`; do not
   rewrite content just to populate the relationship panel.
4. Read the relationship or session list back and retain its returned identity.
   Follow returned cursors when more context is needed, including after an empty
   filtered page. Preserve access boundaries when reporting the result.
5. To undo a confirmed association, use `dl resources unlink RELATIONSHIP_ID`
   or `dl sessions unlink` with the original resource options, then read back.
   Never delete content or change sharing as a shortcut.

After an uncertain response, read back before retrying. Repair metadata without
replaying successful content writes. Do not present a manual association or a
partial activity feed as proof of authorship or a complete audit trail. Never
append invented events or import terminal output into activity. For an explicit
TypeScript integration, follow the [SDK operations](../reference/cli-sessions.md#typescript-resource-relationships)
using the same confirmed identities and readback.

## Inspect native parent and agent relationships

For a native ancestry question, first read the [native relationship contract](../reference/docs-lakeshore-hosts-native-session-lineage.md). Resolve the authorized Source and exact native address before reading relationships. Keep resource affiliations separate from native ancestry; an associated Memo does not identify a spawning agent.

Use the documented read interface when HTTP is allowed. For an explicitly SDK-only request, report a missing documented SDK operation instead of inventing one or silently switching transports. Report unresolved parents and unsupported evidence as such; do not turn a read-only question into collection, transcript upload or terminal execution. For authorized metadata reconciliation, follow the [native collection prerequisites](../reference/docs-lakeshore-hosts-native-session-lineage.md#native-collection), preserve the exact applied Source and archive policy, and verify the returned evidence through a readback. Report local inspection, recorded metadata and automatic activation separately.

For cloud Threads, inspect `dl threads --help`. Use the list and read
commands for personal backups. Read the latest revision before saving a full
workspace or removing its backup. Publishing a snapshot exposes the public
panel arrangement to anyone with the link. Verify that sharing was requested
and use the share UUID for recipient views.

For a request to reorder saved Threads, check `dl threads --help` and use the
Thread-order workflow in the Sessions command reference. Read the current
order and revision, submit the complete reordered list, then read it back.
On conflict, re-read the current list before retrying. Thread order and saved
terminal session identity are separate.

For requests to remove a row from the user's own lists, look up the personal
list revision in [Sessions](../reference/cli-sessions.md). Use an exact registry
ID or source-bound native identity. If the revision changed, reread the record.

## Set up a runner or deliver input to an existing session

1. Resolve the user-configured launch server and exact saved session or intended
   repository. Inspect `dl sessions --help`, the installed release, and the
   [runner contract](../reference/cli-sessions-control.md#runner). Keep a host,
   runner, saved session and provider-native session as separate identities.
   Do not start a default runner against retained state just to make it online.
2. For a separate runner, follow [separate runner state](../reference/cli-sessions-control.md#separate-runner-state)
   and verify its own returned identity before work. Select the documented
   [Codex launch option](../reference/cli-sessions-control.md#codex-outside-the-shared-app-server)
   only when required by the intended operation. Preserve the user's provider
   profile and permissions; do not change another session to pass a readiness check.
3. Choose between [native chat](../reference/cli-sessions-control.md#native-chat-adapter)
   and [saved-session control](../reference/cli-sessions-control.md#commands-and-receipts)
   from the user's task. Follow the [Codex inbox prerequisites](../reference/cli-sessions-control.md#codex-native-inbox)
   before attempting that route. Report a missing capability; do not substitute
   terminal keystrokes, a new session or a different provider as proof of delivery.
4. Persist the returned command identity and inspect its receipt. Distinguish
   admission, native acceptance, observed reply and completion using the
   documented receipt fields. After an uncertain submission, inspect the same
   command and session before taking further action; do not resend to manufacture
   a successful receipt. Apply [recovery and cancellation](../reference/cli-sessions-control.md#cancellation-children-and-recovery)
   only to the exact owned work.
5. For an explicitly SDK-only request, use only documented SDK operations for
   this surface; if none is documented, report the gap without inventing a method
   or silently switching to CLI/HTTP. Keep unsupported providers and broader
   inter-session features distinct from the supported route.

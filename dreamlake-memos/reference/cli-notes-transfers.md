<!-- generated from https://cli.dreamlake.ai/notes/transfers.md at 0.225.1 8dcdc2ad; do not edit -->

# Ownership transfers

## Copy a Memo

```bash cli-help="memos copy"
dl memos copy MEMO_ID --namespace alice --to acme --name "Review copy"
```

The server copies the saved text, attached files and cover to a new private,
unfiled Memo. Its history starts with the copy. Embedded media URLs are kept.
The original keeps its own history, shares, filings and attachments. You need
membership in both workspaces and read access to the original. If the response
is lost, check the destination before retrying.

## Transfer a Memo

`memos transfer` uses a recipient-accepted metadata transfer. It requires a
matching server that advertises a metadata-only Memo transfer plan; updating the
CLI alone does not enable it. The command keeps the Memo ID, content and RTC
history in place: a 700 MB history is not downloaded or copied for the transfer.
Preview the access inventory and blockers before submitting.

```bash cli-help="memos transfer"
dl memos transfer MEMO_ID --namespace alice --to acme \
  --dry-run --out note-transfer.json
# Submit the exact reviewed file; the authorized destination member accepts separately.
dl memos transfer MEMO_ID --namespace alice --to acme \
  --confirm --request-file note-transfer.json
# If you also have destination acceptance authority:
dl memos transfer MEMO_ID --namespace alice --to acme \
  --confirm --request-file note-transfer.json --accept-if-authorized --wait
```

On servers advertising visibility preservation with a Memo access inventory,
private, unlisted and public Memos retain their visibility, links, attachments
and project filings. Existing project access follows each project member’s
role, capped at WRITE for a newly retained filing. An existing external grant
keeps its terms. Review the destination and these grants before submission.
A destination Owner must accept requests that issue project grants. If you are
a member, submit those without `--accept-if-authorized` or `--wait`.
A public URL collision or an unsupported audience blocks the transfer.
This does not add support for every other resource type. For whole Projects use
[`project move`](https://cli.dreamlake.ai/projects#move-a-whole-project-and-its-supported-resources).

The review file is private and created without overwriting another file. Keep
its request key after an uncertain response; do not rebuild a request or retry a
mutation automatically. Inspect the exact operation with `ownership status`.
An authorized destination member accepts through `ownership accept OPERATION_ID --namespace
acme` or the transfer inbox. `--accept-if-authorized` verifies that authority before
submission. `--accept-if-owner` remains a compatibility alias. Personal namespaces
require their own actor; active organization members can request or accept for
their organization, according to the current server capabilities. A bounded
`--wait` ending does not cancel the transfer.

## Diagnosing a refused transfer

`memos move` and `memos transfer` currently use different server workflows.
`NOTE_TRANSFER_UNAVAILABLE` from a cross-workspace move does not establish that
metadata ownership transfers are disabled. Preview `memos transfer` separately.
A `NOTE_METADATA_PRINCIPAL_UNSUPPORTED` refusal means the server cannot prove
preservation of an existing project grant, such as a team grant or an invalid
service account. Supported built-in agent grants stay on the original project. Do not remove access
or copy/delete the Memo to work around this boundary.

Starting with CLI 0.104.5, metadata-transfer commands with `--json` emit
`{ok:false,error:{code,message,status,requestId,retryable,submissionAttempted,nextAction}}`
on caught failures; fields absent from the server response are omitted. A
recognized transfer-grant reason is included as `reason`. Exit status remains 1
for command/HTTP failure and 3 for a non-executable preview.
`submissionAttempted:true` means a mutation was dispatched; it does not say
whether the server committed it. Preserve the review file and inspect the
operation before resubmitting. No mutation is automatically retried.

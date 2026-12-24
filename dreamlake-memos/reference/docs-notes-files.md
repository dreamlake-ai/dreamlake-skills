<!-- generated from https://docs.dreamlake.ai/notes/files.md at 0.1.385 ac4a1d5a3; do not edit -->

# Files and attachments

## Cover image

Use **Add cover** above a memo's title to upload a PNG, JPEG, GIF, WebP, AVIF or
SVG image. **Replace cover** uploads another image; **Remove cover** clears the
header image while keeping the attachment available in Files. These controls
are available to people who can edit the memo's title and metadata. Readers see
the image without editing controls, including on public and unlisted articles.

A cover uses the memo's attachment permissions and persists separately from the
collaborative body. The REST metadata update accepts `coverFileId`, an image
attachment ID belonging to the same memo, or `null` to remove the cover.
An omitted field preserves the existing cover. No body write or RTC operation
is needed. Duplicating a memo maps the cover to the copied attachment. Trashing a
cover attachment makes its image unavailable; removing the cover never trashes it.

The header uses text width and a graded frost behind the title and filing controls.
Replace/remove are icon buttons with hover labels; touch labels dismiss after one second.

```bash
dl memos cover "$MEMO_ID" --file ./cover.png
dl memos cover "$MEMO_ID" --file-id "$FILE_ID"
dl memos cover "$MEMO_ID" --remove
```

`title-image` is an alias for `cover`. CLI and TypeScript support starts in 0.113.0;
Python support starts in 0.44.0. Inspect with `dl memos cover "$MEMO_ID" --json`.
TypeScript exposes `memo.metadata()` and `memo.setCover({fileId})`; Python exposes
`memo.metadata().cover_file_id` and `memo.set_cover(file_id=...)`. Upload through
the existing Memo files API before selecting a cover in either SDK.

GraphQL `Note.coverFileId`, the built-in `dreamlake_note_update` tool's
`coverFileId`, and MCP `memo_cover_set` use the same attachment-ID/null contract.
MCP is a source adapter, not a separately published package. All writes enforce
existing metadata permission and retain the body and live collaboration.

## Files

### Reference a project file

Project media can stay in the project's file tree. Use a qualified path to
keep an image, video, or download pointing at the same project when the Memo is
opened elsewhere:

```markdown
![Storyboard frame](project://acme/jan-demos/frames/shot-01.png)

:video[project://acme/jan-demos/clips/launch.mp4]{title="Launch film"}

[Evaluation results](project://acme/jan-demos/results/evaluation.pdf)
```

When reading the Memo under a selected project, `./` starts at that project's
root, not at the Memo's folder or the web page URL:

```markdown
![Frame](./frames/shot-01.png)

:video[./clips/launch.mp4]{title="Launch film"}

[Results](./results/evaluation.pdf)
```

An unscoped Memo does not guess which project to use, even if it is filed in
multiple projects. Use `project://namespace/project/path` for portable content,
including a public or shared Memo that readers may open outside its project.
`files/…` continues to mean the Memo's own attachments. Encode spaces as `%20`;
parent traversal (`..`), empty path segments and URL query strings are rejected.

SVG and raster images can be embedded this way. File links download the original
with its filename; supported image, video and audio files retain their media type.

The app resolves these paths using the reader's existing project/file access
and obtains temporary storage URLs. Making a Memo public does not expose a
private project file. Missing or unreadable files remain unavailable. Video
links renew after expiration while retaining playback position; ordinary file
links recheck access when clicked. Saved Markdown never contains signed URLs.
This addresses files in the project tree; it does not treat arbitrary mounted
source paths as project files.

### Memo attachments

Attachments inherit the memo's permissions.

#### Rename and reference attachments

Unreleased: Files-panel rename and the root-path fallback below require the
accompanying web app and server update.

In a memo's **Files** panel, choose **Rename file** beside an attachment, enter
its new filename and select **Rename**. The folder stays the same. Renaming
preserves the attachment ID, original bytes and content type. It does not
convert an image or video to another format when you change its extension.

A conflicting filename is rejected without replacing either file. Previous
paths remain aliases of the same attachment, so existing inline references keep
working after reload without rewriting the collaborative memo body. Aliases
cannot be reused by another attachment, including while their owner is in the
trash; permanent deletion releases them. Rename history is limited to 128
aliases per attachment.

Use image syntax for images and a video directive for videos:

```markdown
![Profile screenshot](files/profile.png)

:video[files/walkthrough.mov]{title="Walkthrough"}
```

An exact attachment path takes precedence. If no exact path matches,
`files/profile.png` also resolves an attachment stored at `profile.png`, as
CLI uploads commonly are. Previous paths use the same lookup. Older deployments
require the literal stored path; bare root image filenames are supported, but
bare root video filenames are not video-directive destinations.

Put the video directive in its own paragraph with a nonempty, double-quoted
`title`. Keep the `files/` prefix for memo videos; `./` refers to a project file.
Encode spaces as `%20` and a literal percent sign as `%25`; empty, `.` and `..`
path segments are invalid. Markdown image syntax does not create a video player.
MOV files use native playback first. If decoding fails, the app can prepare a
temporary local MP4 preview for MOV files up to 50 MiB, with a two-minute timeout;
the original attachment stays unchanged. Preview failure leaves the original
available to download.

The default attachment limit is **200 MiB per file (209,715,200 bytes)**.
Operators can override the limit with `NOTE_FILES_MAX_BYTES`. The API checks bytes received
while streaming and returns HTTP 413 (`payload_too_large`) above the limit.
This is the Memo files limit; project/source uploads use separate limits.

**CLI**

```bash
dl memos files upload ./report.html --note "$MEMO_ID"
dl memos files list --note "$MEMO_ID"
dl memos files list 'assets/*.png' --note "$MEMO_ID"
dl memos files cat config.json --note "$MEMO_ID"
dl memos files write config.json --text '{}' --note "$MEMO_ID"
dl memos files download report.html --note "$MEMO_ID" -o ./report.html
dl memos files mv old.txt new.txt --note "$MEMO_ID"
dl memos files cp a.txt b.txt --note "$MEMO_ID"
dl memos files rm old.txt --note "$MEMO_ID"       # trash
dl memos files list --trashed --note "$MEMO_ID"   # ids of trashed files
dl memos files restore <file-id> --note "$MEMO_ID"
```

**Python**

```python
note.files.upload("diagram.png", path="assets/diagram.png")
note.files.create("config.json", text='{"enabled": true}\n')
note.files.list("assets/*.png")
f = note.files.find("assets/diagram.png")
f.download("./local.png")
f.move("assets/new.png")
f.copy("assets/copy.png")
f = f.trash()                    # each returns the updated file
f = f.restore()
```

Bytes are **streamed** both ways and never decoded, so a file larger than
memory still round-trips intact. `cat` refuses a binary rather than printing
mojibake.

`rm` moves a file to the trash. Restoring takes the file **id**, not its path —
two trashed files can share a path, so the path alone would be ambiguous.
`files list --trashed` prints the ids.

**Compatible metadata and immutable upload releases verified.**
The atomic move/trash implementation is included in the verified compatible API
release of October 9, 2026. It rechecks current
edit authority, ownership lease and any supplied `If-Match` inside one metadata
transaction. Its overwrite move trashes the previous destination and renames
the source together, rolling back both on failure while preserving the source ID,
stored bytes and preview link. The race behavior is covered by isolated tests;
production verification does not perform destructive attachment tests.
The existing `rm` without `--purge` remains recoverable trash. The implementation also
refuses moves or trash after permanent purge has started; durable purge itself
remains disabled.

For an existing text attachment in a disposable Memo, use its content ETag when
you want a conditional move. The same option is available on `rm`:

```bash
set -euo pipefail
: "${MEMO_ID:?set a disposable note ID}"
: "${NAMESPACE:?set its namespace}"
ETAG=$(dl memos files cat config.json --note "$MEMO_ID" \
  --namespace "$NAMESPACE" --json | jq -er '.etag')
: "${ETAG:?the read must return a nonempty ETag}"
dl memos files mv config.json config-renamed.json --note "$MEMO_ID" \
  --namespace "$NAMESPACE" --if-match "$ETAG"
```

A stale content ETag returns 412; a destination conflict returns 409 unless you
explicitly choose `--overwrite`. Inspect the current file/path and permissions
before retrying. An ETag is a content check, not a promise that the path or sharing
metadata has remained unchanged. This workflow moves a path within one Memo; it
does not change Memo/project ownership or perform a FortyFive transfer.

### Copy an attachment within a Memo

The existing `files cp <file> <to>` command copies to another path in the same
Memo; `--overwrite` explicitly replaces an occupied destination. The API remains
`POST /namespaces/:slug/notes/:noteId/files/:fileId/copy` with `path` and optional
`overwrite`, returning the new file with HTTP 201. The copy has its own file ID
and stored bytes; it does not inherit a public preview link.

**Atomic copy publication is included in the verified API release.** It rechecks current edit authority, ownership lease, Memo binding, source
and destination before publishing. With `--overwrite`, moving the old destination
to trash and creating the new copy commit together; a refused publication leaves
the destination unchanged. The source remains unchanged unless the destination
is its own path: explicitly overwriting that path trashes the original and
creates a new file ID there. This update adds no new CLI flags or API endpoint.

Copy publication requires the existing immutable writer to be enabled. A
`409 file_writer_upgrade_required` means the selected server cannot perform this
copy yet. On `409 file_changed` or a path conflict, inspect both files before
retrying. Lost permission, an ownership conflict or a started purge must be
resolved through the existing access/lifecycle workflow. Never drop access checks
or purge/recreate a file to force a copy.

After a lost response or uncertain outcome, inspect the retained operation first
when using CLI 0.48.2 with a caller-supplied key, as described below. CLI 0.48.1 has
no copy idempotency key: list the destination and inspect its ID and content before
deciding whether another copy is needed. Never automatically resend an uncertain
copy, especially with `--overwrite`.
Copying an attachment does not move a Memo between namespaces or enable ownership
transfer, named-version publication or durable purge.

### Recover a text or copy publication

The known-byte journal is enabled in verified API release `5d64f024`.
CLI 0.48.2 adds `--idempotency-key` to `files write` and `files cp`, plus selected
`files status`, `files reconcile` and `files cancel` commands. Its public npm/native
release, latest/stable pointers and real isolated Linux installations are verified;
the other seven OS targets were byte-verified, not runtime-tested. Check
`dl --version` and use these commands only with that version or later and
the verified journal-enabled API. Older CLI 0.48.1 does not expose these controls.
The API examples below remain available for explicit API integrations.

Do not run a write as a readiness probe: older servers may ignore an
`Idempotency-Key`. A journal-aware server with the writer disabled refuses keyed
text/copy requests and these operation routes with
`503 file_publication_unavailable`; that refusal does not enable recovery.

The journal covers JSON text creation/replacement at
`POST /namespaces/:slug/notes/:noteId/files` and same-Memo copy at
`POST /namespaces/:slug/notes/:noteId/files/:fileId/copy`. It does not cover the
raw binary/streaming upload route, inline media, Memo bodies or saved versions.
The existing File response and HTTP 200/201 remain unchanged. Raw-upload inventory
is a separate disabled source candidate, not a deployed recovery capability.

An optional `Idempotency-Key` identifies one request for the original account and
Memo. It is 1–256 UTF-8 bytes without control characters or lone surrogates;
a simple ASCII identifier works. Preserve it with the original server, namespace,
Memo, action, destination, overwrite choice and text/content type or source file ID.
Preserve the original `If-Match` for a conditional text replacement too. The same
key and normalized request reconcile the original operation **before** reading
new copy-source bytes or attempting another storage write. Changed input returns
`409 idempotency_conflict`. Different keys, or repeated requests without a key,
are distinct operations. The attachment key format differs from the saved-version
key format; do not interchange their contracts.

After admission, retain the `Note-File-Operation-Id` response header, including
on error responses. A sanitized `503 file_publication_unconfirmed` may also carry
`operationId` in its JSON body. A lost response is not permission to retry the
upload, replace the key or delete the destination. Preserve the original request
and inspect its operation when the ID is known. If no ID was received, do not
automatically resend: on the verified journal writer, a deliberate identical
request with the **original key and account** can reconcile the retained admission;
an unkeyed retry cannot identify that original operation.

#### Use the CLI with a retained key

Use a disposable Memo you can edit, the original signed-in account and its exact
namespace. Each write below is an independent example, not a recovery retry.
CLI keys are printable ASCII, 1–256 bytes without surrounding spaces. Preserve
the key and exact request; the CLI never automatically retries.

```bash
: "${MEMO_ID:?set a disposable Memo ID}"
: "${NAMESPACE:?set its namespace}"
dl --version
# Choose only the intended write or copy.
dl memos files write journal-example.txt --text 'reviewed text' \
  --note "$MEMO_ID" --namespace "$NAMESPACE" \
  --idempotency-key example-text-001 --json
dl memos files cp journal-example.txt journal-copy.txt \
  --note "$MEMO_ID" --namespace "$NAMESPACE" \
  --idempotency-key example-copy-001 --json
```

Retain `operationId` from JSON output or the operation ID printed on stderr,
including a failure receipt. Inspect before choosing any further action:

```bash
: "${OPERATION_ID:?set the retained operation ID}"
dl memos files status "$OPERATION_ID" \
  --note "$MEMO_ID" --namespace "$NAMESPACE" --json
# Choose reconcile only to finish the original retained publication.
dl memos files reconcile "$OPERATION_ID" \
  --note "$MEMO_ID" --namespace "$NAMESPACE" --json
# Choose cancel only when admitted work is no longer wanted.
dl memos files cancel "$OPERATION_ID" \
  --note "$MEMO_ID" --namespace "$NAMESPACE" --json
```

Status is read-only. Reconcile may publish the original database result but
never uploads bytes again. Cancel is limited to `admitted`; it cannot cancel
`write-started` or `published`. These CLI commands expose the API contract below,
not a new ownership permission or proof of production-write acceptance.

#### Create text or copy with a retained key

Prerequisites: an explicitly verified journal-enabled API, a disposable Memo you
can edit, the same signed-in account for submission and recovery, and `curl`.
Replace every placeholder with the verified API and your explicitly intended
disposable Memo. Choose one write, keep its key and request, and do not add
automatic retry options. The release checks did not execute these mutations.

```bash
API_URL='https://your-reviewed-journal-api.example'
DREAMLAKE_TOKEN='<your-api-bearer-token>'
NAMESPACE='your-namespace'
MEMO_ID='<your-disposable-memo-id>'
IDEMPOTENCY_KEY='example-text-001'

curl --fail-with-body --silent --show-error \
  --dump-header ./text-operation.headers --output ./text-operation.json \
  -H "Authorization: Bearer $DREAMLAKE_TOKEN" \
  -H 'Content-Type: application/json' \
  -H "Idempotency-Key: $IDEMPOTENCY_KEY" \
  --data '{"path":"journal-example.txt","text":"reviewed text\n","overwrite":false}' \
  "$API_URL/namespaces/$NAMESPACE/notes/$MEMO_ID/files"
```

For an independently intended copy, use a different retained key and the source
file's ID. Copy stays within the same Memo. `overwrite:false` preserves an
occupied destination; set it to true only when that replacement is intended.

```bash
FILE_ID='<source-file-id-in-the-same-memo>'
COPY_KEY='example-copy-001'
curl --fail-with-body --silent --show-error \
  --dump-header ./copy-operation.headers --output ./copy-operation.json \
  -H "Authorization: Bearer $DREAMLAKE_TOKEN" \
  -H 'Content-Type: application/json' \
  -H "Idempotency-Key: $COPY_KEY" \
  --data '{"path":"journal-copy.txt","overwrite":false}' \
  "$API_URL/namespaces/$NAMESPACE/notes/$MEMO_ID/files/$FILE_ID/copy"
```

For text replacement, add the existing content `If-Match` header and explicitly
choose `overwrite:true`; a stale ETag still returns 412. The journal does not
remove content preconditions or make changing them on a retry safe.

#### Inspect, reconcile or cancel the selected operation

All three routes require the **original actor and current Memo `updateContent`
permission**. Knowing an operation ID, being another editor, or owning the
namespace does not replace that original-actor check. Revoked/read-only callers
cannot recover through another account. Responses are `no-store` and contain
only the selected state and, when published, a historical File receipt; no
storage keys, provider configuration, ownership epochs or sharing tokens are
returned.

Set `OPERATION_ID` from the retained response header or JSON receipt. First inspect:

```bash
OPERATION_ID='<retained-24-character-operation-id>'
OPERATION_URL="$API_URL/namespaces/$NAMESPACE/notes/$MEMO_ID/file-publications/$OPERATION_ID"
curl --fail-with-body --silent --show-error \
  -H "Authorization: Bearer $DREAMLAKE_TOKEN" "$OPERATION_URL"
```

| State | Meaning and next action |
| --- | --- |
| `admitted` | The operation exists but has not authorized its storage write. Preserve it; deliberately cancel if that work is no longer wanted. |
| `write-started` | A storage write has been authorized and may still finish. Reconciliation can verify the original bytes; cancellation is refused. |
| `published` | The response includes `historicalResult:true`, the original File receipt and HTTP status. Read current file metadata separately; this does not prove the file is still live. |
| `aborted-before-write` | Cancellation won before write authorization. The retained key and operation cannot be replayed. |

For `write-started`, an explicit reconciliation reads the original staged object
and attempts its original fenced database publication. It performs **no storage
PUT**, fetches no new copy source and cannot reconstruct missing bytes:

```bash
curl --fail-with-body --silent --show-error -X POST \
  -H "Authorization: Bearer $DREAMLAKE_TOKEN" "$OPERATION_URL/reconcile"
```

Missing/unreadable bytes retain an unconfirmed outcome. A checksum/size mismatch
returns `503 file_publication_object_mismatch`; preserve the operation instead
of reuploading. Current authority, ownership binding and source/destination
preconditions still apply. A published receipt is never replayed after trash or
purge and cannot resurrect a file.

To deliberately cancel an `admitted` operation before write authorization:

```bash
curl --fail-with-body --silent --show-error -X POST \
  -H "Authorization: Bearer $DREAMLAKE_TOKEN" "$OPERATION_URL/abort"
```

Cancellation and write authorization compete atomically. If cancellation wins,
status becomes `aborted-before-write` and the original executor cannot begin PUT.
If write authorization has already won, cancellation returns
`409 file_publication_abort_not_allowed`, even if an object currently reads 404.
A published operation cannot be cancelled. Cancellation does not delete bytes,
enqueue cleanup, restore a file, release the key or create another operation.
After an uncertain cancellation response, inspect status; a deliberate repeated
cancellation can confirm its terminal result under current authority and the
original binding. Same-key writes and reconciliation of a cancelled operation
return `409 file_publication_aborted`. A genuinely new write is a separate user
decision, not an automatic recovery step.

Expiry, a timeout, object absence or a lost acknowledgement does not prove a
late write has stopped. Started operations may remain unresolved; no automatic
reupload, timeout cleanup or general cancellation is promised. Local transaction,
route and storage-failure fixtures test these boundaries; they are not production
provider-failure, writer-drain or user-acceptance evidence. These operations do
not enable durable purge or standalone Memo transfer. Whole-Project transfer
is a separate workflow documented below.

### Replace an attachment safely

Use a disposable Memo you can edit, a signed-in CLI and `jq`. Set `MEMO_ID` and
`NAMESPACE` explicitly. These commands create and replace only `access-check.txt`;
they do not change Memo ownership or project filing.

```bash
set -euo pipefail
: "${MEMO_ID:?Set MEMO_ID to your disposable Memo ID}"
: "${NAMESPACE:?Set NAMESPACE to that Memo namespace}"
dl memos files write access-check.txt --text before \
  --note "$MEMO_ID" --namespace "$NAMESPACE"
ETAG=$(dl memos files cat access-check.txt --json \
  --note "$MEMO_ID" --namespace "$NAMESPACE" | jq -er '.etag')
: "${ETAG:?Expected a nonempty file ETag before replacement}"
dl memos files write access-check.txt --text after --overwrite --if-match "$ETAG" \
  --note "$MEMO_ID" --namespace "$NAMESPACE"
dl memos files cat access-check.txt --note "$MEMO_ID" --namespace "$NAMESPACE"
```

The readback should be `after`, and the file ID remains unchanged. Reusing the old
`ETAG` for another replacement must return 412 without changing the file. Read the
current content and decide whether to reconcile; do not silently drop `--if-match`.
The raw binary `upload` command supports `--overwrite` but does not currently expose
`--if-match`; do not claim the text command's conditional-write protection for it.

The immutable attachment writer is enabled. It stages new private bytes and
publishes the pointer only after a fresh
permission, ownership-epoch and file-revision check. Upload failure or a refused
publication leaves the previously visible object unchanged. File names, IDs and
preview links retain their existing behavior; this is not a file-version browser.

During the storage rollout, `409 file_writer_upgrade_required` means the serving
instance cannot write this file format yet. `409 file_purge_not_ready` means permanent
cleanup is not enabled for that file yet; ordinary trash and later restore remain
available. Preserve the local file and retry only after the rollout completes.
`409 file_storage_recovery_required` means the bounded retained-key inventory is
full. It requires authorized storage recovery; repeated writes will not clear it.
Do not purge or recreate a user's attachment automatically to evade the bound.
An ownership conflict requires checking current access/status; it is not a reason
to change the namespace or copy/delete the Memo. After an uncertain network outcome,
read the file metadata/content before deciding whether to submit another write.

When durable purge is separately enabled, a failed object deletion retains its
cleanup intent and returns `503 storage_unavailable`. An authorized retry of the
same file purge resumes it. A started purge cannot be restored, even if cleanup
is incomplete. These storage changes do not enable cross-workspace Memo transfers.

### Attach an image and get its path

With the CLI installed and signed in, set `MEMO_ID` to your memo's full ID and
upload a local PNG. No JSON flag or parsing is needed for interactive use:

```bash
dl memos files upload ./diagram.png --note "$MEMO_ID" --path assets/diagram.png
```

The output shows `assets/diagram.png`, the size, content type and file ID.
You chose that logical path with `--path`; without it, the path defaults to
`diagram.png`. To get just the authenticated **preview page URL** on stdout:

```bash
dl memos files preview assets/diagram.png --note "$MEMO_ID"
```

For scripts that need to capture the returned attachment path, use the
structured response below (`jq` required):

```bash
set -e
MEMO_ID="<full-memo-id>"
dl memos files upload ./diagram.png --note "$MEMO_ID" \
  --path assets/diagram.png --json > attachment.json
IMAGE_PATH=$(jq -er '.path' attachment.json)
printf '%s\n' "$IMAGE_PATH"  # assets/diagram.png
```

The Python equivalent returns a file object with the same logical path:

```python
import dreamlake as dl

note = dl.memo("<full-memo-id>")
image = note.files.upload("./diagram.png", path="assets/diagram.png")
print(image.path)  # assets/diagram.png
```

`path` is relative to the memo's attachment collection, not a browser image
URL. Uploading an attachment does not insert it into the memo body. The file
preview link is a viewer page, not a URL to use in an image's `src`.

### Get an image URL for Markdown or HTML

For an inline image, upload the bytes to the media endpoint and keep the
returned `url`. This is a separate upload from the permission-inheriting
attachment above; you can skip the attachment step if you only need an inline
image. Media is not listed by `memos files list`.

The web app's Attachments panel also collects media referenced in the memo body.
Uploaded videos referenced by valid `:video[...]` directives, including inside
valid column layouts, appear once per URL and support a video preview,
individual download and inclusion in the all-assets ZIP. External video URLs
remain playable in the body but are not collected as uploaded attachments;
directives inside code are not collected. This discovery does not create a
`memos files` entry or change the uploaded media URL's access.

SVG figures are accepted by byte detection, including a UTF-8 BOM, XML
declaration, comments and an SVG doctype before the root element. The SVG root
must appear within the first 4096 bytes. Uploads preserve the original bytes and
return `image/svg+xml`; they do not sanitize or validate the SVG document.
The returned URL renders in Markdown images and HTML `img` elements. SVG media
reads are streamed with a sandbox policy that disables scripts and external
resources, including when the URL is opened directly. Embedded data images and
inline styles are allowed; self-contained SVG figures are recommended. SVG attachments remain readable as XML source for their sandboxed
file preview.

CLI 0.37.0 and later return that URL directly using your saved login:

```bash
dl memos media upload ./diagram.png
```

Or capture it for insertion into a document:

```bash
IMAGE_URL=$(dl memos media upload ./diagram.png)
printf '\n![Architecture diagram](%s)\n' "${IMAGE_URL:?Upload the image first}" > image.md
printf '<img src="%s" alt="Architecture diagram">\n' "${IMAGE_URL:?Upload the image first}" > image.html
```

Choose either the direct upload or the capture command; each call uploads a
new media object. No memo ID or namespace is needed, and upload alone does not
edit a memo. Optional `--json` returns the full receipt. This command requires
CLI 0.37.0 or later; check `dl memos media upload --help` for availability.
For installed versions without it, use the HTTP example below.

Set `DREAMLAKE_TOKEN` to a valid bearer token for the API environment you are
using. The following uses `curl`, `jq` and an existing `./diagram.png`; set
`API_URL` for another environment before running it:

```bash
set -e
: "${DREAMLAKE_TOKEN:?Set a valid DreamLake API bearer token}"
API_URL="${API_URL:-https://api.dreamlake.ai}"
curl --fail-with-body --silent --show-error \
  -H "Authorization: Bearer $DREAMLAKE_TOKEN" \
  -F 'file=@./diagram.png;type=image/png' \
  "${API_URL%/}/notes/media" > media.json
IMAGE_URL=$(jq -er '.url' media.json)
printf '%s\n' "$IMAGE_URL"

# Save snippets to local files, ready to paste or insert.
printf '\n![Architecture diagram](%s)\n' "$IMAGE_URL" > image.md
printf '<img src="%s" alt="Architecture diagram">\n' "$IMAGE_URL" > image.html
```

For one-liners without `--json` or an intermediate JSON file, use the same
token and local image setup above. The upload response is still JSON;
`jq` extracts its URL. This is the fallback for CLI versions without
`memos media upload`.

```bash
IMAGE_URL=$(set -o pipefail; curl --fail-with-body --silent --show-error -H "Authorization: Bearer ${DREAMLAKE_TOKEN:?Set a valid DreamLake API bearer token}" -F 'file=@./diagram.png;type=image/png' "${API_URL:-https://api.dreamlake.ai}/notes/media" | jq -er '.url')
```

After that upload succeeds, choose either one-liner to write the image markup:

```bash
printf '\n![Architecture diagram](%s)\n' "${IMAGE_URL:?Upload the image first}" > image.md
printf '<img src="%s" alt="Architecture diagram">\n' "${IMAGE_URL:?Upload the image first}" > image.html
```

The response contains `url`, `contentType` and `sizeBytes`. The URL has the form
`https://api.dreamlake.ai/notes/media/<media-id>`. Keep that returned URL rather
than the temporary storage URL it redirects to. Do not construct it from the
attachment path or ID.

A plain `<img>` or `<video>` load is redirected to temporary storage. A
cross-origin request that carries an `Origin` header, such as `fetch()` or an
element with `crossorigin="anonymous"`, receives the bytes directly from the
media URL with CORS headers, so canvas reads and image processing work.
Single byte ranges (`Range: bytes=…`) return `206`. Use the media URL itself
for these reads; the temporary storage URL does not allow every origin.

Insert the Markdown snippet into your existing memo with the append helper:

```bash
dl memos append "$MEMO_ID" --file image.md
```

Use `image.html` in an HTML document; for the Memos Markdown body, use
`image.md`. Raw HTML is not enabled in the Memos Markdown renderer. Attaching
an HTML file with `memos files upload` is also separate from editing the memo
body. The static `memos read --view html` preview excludes network-loaded
media, so verify the image in the interactive app.

Anyone holding a media URL can load it without signing in. Making a memo
private does not revoke that URL. For an image that must inherit the memo's
permissions, keep it as a file attachment and use the authenticated file
preview instead of publishing an inline media URL.

### SVG figures in light and dark themes

An SVG loaded through Markdown image syntax or an HTML `img` is its own
document: it cannot inherit the Memo's CSS variables or text `currentColor`.
Define a complete semantic palette inside the SVG, then override it with
`@media (prefers-color-scheme: dark)`. For an embedded SVG, that query follows
the embedding element's resolved `color-scheme`; DreamLake sets it from the
app's selected theme, including an explicit theme different from the operating
system. Keep the SVG free of a forced `color-scheme: light`, which would
interfere with its adaptive palette. Opening the SVG URL directly instead follows
the browser's preference.
See [embedded color-scheme behavior](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-color-scheme#embedded_elements).

Pair text and background colors in each theme, including node fills, borders,
connectors and accents. Keep connectors opaque so their contrast does not depend
on content underneath. This self-contained example needs no script or external
stylesheet:

```svg
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 160"
     role="img" aria-labelledby="title description">
  <title id="title">Memo source and rendered view</title>
  <desc id="description">Source Markdown flows into the rendered Memo.</desc>
  <style>
    :root {
      --bg: #ffffff; --ink: #172033; --node: #f1f5f9;
      --line: #64748b; --accent: #2563eb;
    }
    @media (prefers-color-scheme: dark) {
      :root {
        --bg: #111827; --ink: #e5e7eb; --node: #1f2937;
        --line: #94a3b8; --accent: #93c5fd;
      }
    }
    .canvas { fill: var(--bg); }
    .node { fill: var(--node); stroke: var(--accent); stroke-width: 2; }
    .line { fill: none; stroke: var(--line); stroke-width: 3; opacity: 1; }
    text { fill: var(--ink); font: 18px sans-serif; text-anchor: middle; }
  </style>
  <rect class="canvas" width="560" height="160" rx="12" />
  <path class="line" d="M210 80H350m-10-8 10 8-10 8" />
  <rect class="node" x="30" y="40" width="180" height="80" rx="8" />
  <rect class="node" x="350" y="40" width="180" height="80" rx="8" />
  <text x="120" y="86">Markdown</text>
  <text x="440" y="86">Rendered Memo</text>
</svg>
```

Keep the SVG's `title` and `desc`, and supply meaningful Markdown alt text when
inserting its uploaded URL. Check the rendered figure in explicit app Light and
Dark modes, with the operating-system theme opposite in each case. Verify text,
node fills, background, connectors and accent borders together; checking only
the SVG source or only System mode does not cover those combinations.

Inline SVG in an authored HTML page shares that page's DOM and may use its host
CSS variables or `currentColor`. This differs from an uploaded SVG image; raw
inline SVG/HTML is not enabled in the Memo Markdown renderer.

### Look at one

**CLI**

```bash
dl memos files preview report.html --note "$MEMO_ID" --open
dl memos files preview report.html --note "$MEMO_ID" --share
dl memos files preview report.html --note "$MEMO_ID" --revoke
```

**Python**

```python
print(note.files.find("report.html").preview_url())
print(note.files.find("report.html").preview_url(share=True))
note.files.find("report.html").unshare()
```

The default link needs a signed-in reader. `--share` opens without signing in
and does not expire; `--revoke` kills every copy at once. Creating a public link
requires the memo's sharing permission; withdrawing an existing attachment link
requires permission to edit the memo. Reading a file alone does not grant either
operation. Asking for the same public link again preserves its current token.

**Transactional sharing implementation included in the verified API release.**
It checks current membership, Memo permissions, ownership lease and file lifecycle
in the same transaction as minting or withdrawing the link, refusing a transfer
lease or started purge. These race and refusal cases passed isolated tests;
production acceptance did not mint or revoke real public links. Existing sharing
commands and permission requirements remain unchanged. If access changes, reload
the Memo and use an authorized account; repeated requests do not restore
permission. Sharing an attachment does not publish the Memo body or other files.

Uploaded HTML renders in a separate origin, never the dashboard's. Markdown,
SVG, code and images render too; anything else offers a download. A file with
no rendered form is refused rather than linked.

## Attachment thumbnails

HTML attachment publication records a durable, version-bound generation
task for the shared preview worker; the uploaded file remains readable while that task is pending or failed.
The file list exposes `thumbnailUrl` and `thumbnailStatus` (`pending`, `ready`,
`failed`, or `unsupported`). A ready image inherits the Memo's read authorization;
listing it never creates a public share link. Signed image URLs retain their
bounded expiry and are not an immediate revocation mechanism.

New publications take priority over historical recovery work; an active render
keeps its lease. Queueing and retries still mean there is no fixed completion
time guarantee.

The initial renderer covers HTML attachments. It uses the existing isolated
preview frame and produces a compressed static image for the attachment list.
The compact attachment panel shows generated HTML thumbnails under Documents,
with a placeholder while generation is pending. SVG and common raster images
appear as pictures under Images. Markdown, code, logs, data files and other
attachments without a visual preview appear one per row under Files. Selecting
a row opens the original attachment.
Historical HTML attachments are included in background recovery, so a ready
thumbnail is not limited to files uploaded after this feature was introduced.
Markdown, CSV, JSON, PDF and archives do not currently receive generated
attachment thumbnails; an `unsupported` status is not a pending generation job.
HTML attachments use the same [readiness and compression contract](https://docs.dreamlake.ai/artifacts#shared-preview-generation)
as Artifacts. Visible loading states must clear before capture; asynchronous
applications without a marked loading state should provide the explicit
readiness signal. A thumbnail still showing a loading screen is not a verified
preview, even when an image URL exists.
PDF, video and Scene adapters are future extensions, not newly supported formats.

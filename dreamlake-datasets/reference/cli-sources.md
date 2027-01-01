<!-- generated from https://cli.dreamlake.ai/sources.md at 0.226.0 b15fc661; do not edit -->

# Sources

A **Source** is a named file tree in a namespace. It has up to two layers,
merged into one **resolved view**:

- an optional **external layer** — a connected store, such as an S3 bucket or Hugging Face repository.
  It is read-only for everyone, the owner included; DreamLake never writes to
  the provider.
- a **managed layer** — DreamLake-hosted storage that you upload into and
  delete from.

Reads never copy anything into DreamLake. `source upload` writes only to the
managed layer. The commands on this page need CLI 0.45.3 or later.

```bash file="terminal"
dl source list
dl source browse --source my-bucket datasets/
dl source fetch  --source my-bucket datasets/frames.tar
dl source download --source my-bucket datasets/ -r -o ./local
dl source upload ./run-01 -r --source my-bucket --to uploads/run-01
```

Use `dl source create <name>` for an empty managed Source. For an external
store, check `dl source connectors` and use `dl source import` with the
connector and target.

## Visibility

Private Sources are available to existing members and collaborators. Unlisted
Sources can be read by anyone with the link, but stay out of public profiles
and source listings. Public Sources appear in those listings. Visibility never
grants uploads, editing, or settings access, and does not change signed-in
sharing links or Project grants. Sharing covers the whole Source, including its
external layer; connection credentials remain restricted.

```bash cli-help="source visibility"
dl source visibility unlisted --source research-data
dl source visibility private --source research-data
```

```bash cli-help="source create"
dl source create research-data --visibility unlisted
```

```bash cli-help="source list"
dl source list --visibility unlisted --json
```

`source import` and `source metadata` also accept `--visibility`.
A visibility update reads the current settings revision and sends one guarded
PATCH. If acknowledgment is lost, read the Source before retrying.

TypeScript callers can use `client.sources(namespace).get(id)` followed by
`client.sources(namespace).setVisibility(id, "unlisted", settingsRevision)`.
The metadata and create inputs also accept `visibility`.

### How a path resolves

The managed path wins: `resolved(path) = managed(path) ?? external(path)`. A
managed file hides the external file at the same path, and a managed **file**
also hides an external **directory** of the same name and everything under it.
`stat` shows which layer a path resolves from (origin `dreamlake-storage` or
the external store).

> **Note:** DreamDB sources — structured collections and records, with video sliced into
> fragments — are created and pushed with the DreamLake Python SDK, not with this
> CLI; see [DreamDB](https://docs.dreamlake.ai/lakeshore/dreamdb/). To render a
> Source's files with a `.dashrc`, see
> [docs.dreamlake.ai/sources](https://docs.dreamlake.ai/sources/).

## Who can do what

This reflects the current server code, and applies only to a DreamLake service
that has Source v1 enabled — the server must serve the Source v1 routes; a
recent CLI alone is not enough. For an authenticated request on such a
service, a caller with no access gets 404; a caller with some access but not
enough gets 403.

| Action | Who |
| --- | --- |
| `list`, `browse`, `stat`, `fetch`, `download` | any namespace member, a read share-link holder, or a Project READ grant on a project the source is bound to |
| `upload`, `delete-object`, `delete-prefix` | EDIT on an **active** source: the namespace owner (personal owner or org OWNER), a per-source Editor (a user, team or service account added with `editor-add`), a redeemed write share link, or a Project WRITE/ADMIN grant on a project the source is bound to |
| `metadata`, `enable`/`disable` | the namespace owner; also every member, on a source that all members can open. `enable` and `disable` stay with the owner while people outside can reach the source by its visibility or a share link |
| `create`, `import`, `external-set`/`external-remove`, `delete-source` (+ `-status`/`-retry`), `editors`/`editor-add`/`editor-remove`, `references`, `share`/`share-off`/`shares`/`shares-remove` | namespace owner only |

For its files, plain organization members are read-only unless made an Editor. Help text says
"Owner/Admin only"; organizations currently have only OWNER and MEMBER roles,
so in practice that means the owner. On a **disabled** source only the owner
keeps settings access; uploads and reads are refused.

## `list`

```bash file="terminal"
dl source list [--limit <n>] [--cursor <c>] [--name-contains <t>] [--provider <id>] \
  [--external | --no-external] [--lifecycle active|disabled] [--namespace <slug>] [--json]
```

Lists one page of sources in a namespace. The name it prints is what every
other command's `--source` wants.

## `create`

```bash file="terminal"
dl source create <name> [--description <text>] [--namespace <slug>] [--idempotency-key <key>] [--json]
```

Creates an empty, managed-only source. Owner only. To attach an external store,
use `dl source import` (see `dl source import --help`) with a
[Connection](https://cli.dreamlake.ai/connections) that holds the credential.

## `browse`

```bash file="terminal"
dl source browse [path] --source <name> [--namespace <slug>] [--dirs] [--files] [-r] [-0] [--json]
```

Lists paths in the resolved view, **one level at a time** by default. Omit
`path` to start at the root.

| Flag | Meaning |
| --- | --- |
| `--dirs` | list only directories |
| `--files` | list only files (for piping into `fetch`/`download`) |
| `-r, --recursive` | descend into subdirectories |
| `-0, --print0` | NUL-separate the paths |
| `--json` | emit JSON |

`-0` exists for exactly one reason: object keys contain spaces, and a
newline-separated list piped into `xargs` splits them in the wrong place.

```bash file="terminal"
dl source browse datasets/ --source my-bucket -r --files -0 \
  | xargs -0 -n1 dl source fetch --source my-bucket
```

## `stat`

```bash file="terminal"
dl source stat <path> --source <name> [--namespace <slug>] [--json]
```

Shows one exact path in the resolved view, with its metadata and the layer it
resolves from.

## `fetch` — one short-lived URL

```bash file="terminal"
dl source fetch <path> --source <name> [--json]
```

Mints a **public, short-lived download URL** for one file and prints it.
Nothing is downloaded.

> **Warning:** `fetch` returns a pre-signed URL: anyone holding the string can read that
> object until it expires. It is meant for handing one file to a process that
> speaks HTTP and nothing else. Do not paste it into a ticket, a commit message,
> or a chat channel.

## `download` — bytes on disk

```bash file="terminal"
dl source download <path> --source <name> [-o <dir>] [-r]
```

Writes the file to local disk. With `-r` it takes a folder path and downloads
every file underneath it, preserving the tree. `-o` sets the output directory
(default: the current one).

`download` and `fetch` ask the server for each file's URL. When the server
answers that the request may be retried, for example a `409
SOURCE_OPERATION_IN_PROGRESS` while other downloads or an upload are working on
the same Source, the CLI retries for up to about five seconds. A file that still
fails is listed on stderr, the others are kept, and the exit code is non-zero.

Quote any path containing spaces — the argument is a path *inside the source*,
not a shell glob, and the shell will get there first if you leave it bare.

## Upload files into a Source

```bash file="terminal"
dl source upload <path> --source <name> [--to <prefix>] [-r] [--verbose] \
  [--namespace <slug>] [--idempotency-key <key>] [--json]
```

The destination line shows the effective namespace, Source, prefix, file count and size. One live line covers preparation and transfer in an interactive terminal. During a slow preparation step it shows what is pending and the elapsed time. While checking existing files it reports the checked file count. During transfer the bar counts bytes and completed files among the files being uploaded. Redirected progress uses periodic plain-text lines on stderr.

Recursive uploads can rule out missing directories with a listing on managed-only Sources. Same-size candidates are verified by hashing their contents. The success summary counts identical files skipped. Use `--verbose` to list their paths or `--json` for a machine-readable result. If all files match, the CLI prints `Up to date` and the destination URL. After a transfer error or Ctrl-C during transfer, the CLI prints the confirmed count, the first unfinished path and a command to retry. Incomplete files restart from byte zero.

Writes into the source's **managed layer**. `--source` is required; `--to`
defaults to the source root. Uploading to an episode is a different command —
see [Uploading](https://cli.dreamlake.ai/uploading).

- A single file lands at `<to>/<basename>`.
- A directory needs `-r`, and its **contents** land under `<to>/` — the
  directory's own name is not added. `upload ./run-01 -r --to datasets/run-01`
  writes `datasets/run-01/<relative path>`.
- At most **1,000 files and 10 GiB** per command, checked before anything is
  sent. Split a bigger tree into several commands with different `--to`.
- An empty directory is refused. Recursive uploads skip symlinks and special files, report their count, and never follow their targets. Passing one directly is an error.
- Paths follow server rules: no leading or trailing `/`, no backslash, no
  control characters, no empty, `.` or `..` segments, at most 1024 bytes in
  total and 255 bytes per segment. Nothing is normalized — a non-canonical
  path is rejected. Paths under `.dreamfs` are reserved.
- Bytes go straight from your machine to storage through short-lived
  (60-minute) presigned URLs, up to eight files at a time. There is no finalize
  step: a completed file is visible on the next `browse` or `stat`.

> **Warning:** If the path already exists in the managed layer, the upload **replaces** it.
> The CLI sends no "only if absent" condition and asks nothing, and whether the
> previous bytes can be recovered depends on storage configuration — it is not
> guaranteed. If the path exists only in the external layer, the external store
> is not changed, but the new managed file now **shadows** it in the resolved
> view. Upload into a fresh prefix, and `browse` the target before you upload.

If a transfer fails partway through, files that already completed stay
written — there is no rollback — and in-progress multipart parts are abandoned.
A recursive retry compares each destination and uploads the missing or changed files. Prefer
a fresh prefix, and `browse` before re-running into a shared one.

If the authorization request never answers (timeout, network), the CLI prints
the idempotency key it used and suggests retrying with
`--idempotency-key <same key>`. The key only guards against duplicate
concurrent submissions: it does not protect content and does not guarantee the
same upload plan. A rerun can replace files with different contents. An empty key is refused; the maximum is 255 characters.

A successful upload prints the transfer total and a Source URL that opens the file browser at the destination folder. An entirely deduplicated batch also prints the URL. Single-file uploads include the canonical file path.

With `--json`, progress is suppressed. The result contains `sourceUrl`, `uploaded`, `totalBytes` and `files` (each with `path` and `bytes`). Recursive uploads also include `destination`, the byte-identical paths in `skipped`, and symlinks or special files in `excluded`.

### Step by step

Namespace `my-team`, source `robot-data` — add `--namespace my-team` to each
command if that is not your active login.

1. Find the source, or create an empty managed-only one (owner only):

   ```bash file="terminal"
   dl source list
   dl source create robot-data --description "Robot recordings"
   ```

2. Check that the target prefix is fresh — expect nothing, or not found:

   ```bash file="terminal"
   dl source browse uploads/2026-10-15 --source robot-data
   ```

3. Upload a file. It lands at `uploads/2026-10-15/calib.yaml`:

   ```bash file="terminal"
   dl source upload ./calib.yaml --source robot-data --to uploads/2026-10-15
   ```

4. Upload a folder:

   ```bash file="terminal"
   dl source upload ./run-01 -r --source robot-data --to uploads/2026-10-15/run-01
   ```

5. Validate — list what landed, check the layer and metadata, and compare a
   round trip:

   ```bash file="terminal"
   dl source browse uploads/2026-10-15 --source robot-data -r --files
   dl source stat uploads/2026-10-15/calib.yaml --source robot-data
   dl source download uploads/2026-10-15/calib.yaml --source robot-data -o ./check
   cmp ./calib.yaml ./check/calib.yaml
   ```

## Managing a source

Who may run each one is listed in [Who can do what](#who-can-do-what):
`delete-object` and `delete-prefix` need EDIT; `check-access` needs USE and
namespace membership; the settings, editor and deletion-operation routes are
owner-only. The permission for `connectors` is not covered there. Run any of
them with `--help` for its flags.

| Command | What it does |
| --- | --- |
| `source connectors` | Which connection kinds each source connector accepts |
| `source import` | Import an external source (S3, Hugging Face) |
| `source metadata` | Rename a source, or change its description |
| `source delete-object` | Delete one managed object (immediate, physical) |
| `source delete-prefix` | Queue a recursive delete of one managed directory |
| `source delete-status` / `delete-retry` | Read or retry a directory deletion |
| `source external-set` | Attach or replace a source's external layer |
| `source external-remove` | Detach a source's external layer (the provider is untouched) |
| `source enable` | Enable a source (its configuration is validated first) |
| `source disable` | Disable a source |
| `source check-access` | Probe a source's upstream (changes nothing) |
| `source delete-source` (+ `-status` / `-retry`) | Queue deletion of a whole source |
| `source editors` / `editor-add` / `editor-remove` | List, grant or remove per-source Editors |
| `source references` | Which projects and bindrs organize this source |

> **Warning:** `delete-object` removes one managed object physically and immediately;
> `delete-prefix` queues a recursive delete of a managed directory. Neither
> touches the external layer. The CLI has no undo, and recovery is not
> guaranteed — it depends on storage configuration that is not documented here.

## Sharing a source by link

A **share link** lets a signed-in person who is *not* a member of the owning
namespace open the source. Owner/Admin only, all four commands — in practice
the namespace owner, since organizations currently have only OWNER and MEMBER
roles.

```bash file="terminal"
dl source share --source my-bucket --role read   # turn it on, print the link
dl source shares --source my-bucket              # who the link admitted
dl source shares-remove --source my-bucket --user u_123
dl source share-off --source my-bucket [--forget]
```

`--role read` grants the whole resolved tree, read-only. `--role write` adds
upload, overwrite and delete **in the managed layer only** — the external layer
is read-only for everyone, the owner included. A share covers the whole source
or none of it; there is no way to share one directory.

> **Warning:** The token in the link is a bearer credential with **no expiry** — it lives
> until you turn the link off. The CLI keeps no copy: not in your config, not in
> a cache, not in any log, and no other response carries the token. If you lose
> the link, re-run `share` — on an already-shared source the token is **reused**,
> so you get the **same** link back, with no rotation and no effect on anyone
> already holding it.

That reuse is why changing `--role` from read to write does not invalidate the
links you already handed out.

`shares` lists whoever redeemed the link. Redeeming records an admission for
whoever presented the token without checking membership first, so a member or an
Editor who clicks a link appears there too — and the row grants them nothing
they did not already have, since membership and the link are independent and the
stronger one wins. An empty list does not mean nobody can read the source.

`shares-remove` is **not a block.** It returns one person to "has not been
admitted"; the link they still hold re-admits them the next time they open it.
Keeping the link open while durably excluding one person is not supported — the
link's three states (off, read, write) are the whole model. To exclude someone,
turn the link off. Removal is idempotent, so retrying it is always safe.

`share-off` clears the token either way, so the URL people hold stops working in
both spellings. What `--forget` changes is whether anyone needs a URL at all to
come back. Without it the admission records are kept, and turning sharing back
on lets everyone already admitted straight back in **with no link** — the
admission is what authorizes them, so nothing has to be redistributed. With
`--forget` the records are deleted, so everyone must redeem a link again; since
re-enabling mints a **fresh** token, that means the link the next `share`
prints, not the one they kept.

> **Warning:** Turning the link off stops **new** access immediately, but reads and writes are
> served by short-lived URLs the client uses directly against storage, and one
> already issued cannot be recalled: 5 minutes for a managed-layer or S3 read,
> 1 hour for any write, and a documented 4 hours for a Dropbox read. A Hugging
> Face read has no bound and needs none — this version serves only public,
> ungated files and hands back the Hub's own unsigned URL. Storage does not
> re-check expiry mid-transfer either, so a download that started inside the
> window runs to completion.

## Every flag, everywhere

Source commands use the [effective CLI namespace](https://cli.dreamlake.ai/auth#remote-managed-namespace-defaults).
For example, `source browse` takes `--source <name>` and accepts `--namespace <slug>` to override the default.
Everything except `download` takes `--json`. `create`, `import`,
`upload`, the delete commands, `enable`/`disable`,
`external-set`/`external-remove` and `editor-add`/`editor-remove` take
`--idempotency-key`; `metadata` does not. The four sharing commands take `--source <name>`,
`--namespace <slug>` and `--json`, like the rest of the group. None of them
takes `--idempotency-key`: sharing records no revision to retry against, and
both `share-off` and `shares-remove` are idempotent on their own.

## Project ownership-transfer boundary

A Source binding or reference still blocks the entire
[`project move`](https://cli.dreamlake.ai/projects#move-a-whole-project-and-its-supported-resources)
request. The expanded workflow supports owned Memos, Artifacts and Envs, not
Sources, Workflows or Annotations. `ProjectSourceBinding` stays unchanged; there
is no Source migration or implicit Connection/credential transfer. Do not skip
its manifest entry, silently detach it or simulate an ownership move with
copy/delete. Standalone Source transfer remains execution-gated.

## Managed text workspaces

`dl source files` provides bounded UTF-8 text operations for manifests, MJCF and
reports. These commands address only DreamLake-managed objects, not external
fallbacks. Large meshes and archives still use `source upload` and `download`.
Choose the Source explicitly. Project edits and Project–Source attachments use
their own APIs; an attachment never selects a default writable Source or redirects
Project edits into Source storage. Source operations retain canonical permission
checks, including legitimate Project-derived access. The explicit prefix confines
relative paths but does not add or narrow your Source permission grant. Files are at most 256 KiB; NUL and invalid UTF-8 are
rejected.

```bash cli-help="source files write"
dl source files write --source my-workspace --prefix workspaces/v1/demo --path scene/manifest.json --file ./manifest.json --create --json
```

```bash cli-help="source files read"
dl source files read --source my-workspace --prefix workspaces/v1/demo --path scene/manifest.json --json
```

```bash cli-help="source files list"
dl source files list --source my-workspace --prefix workspaces/v1/demo --path '' --json
```

```bash cli-help="source files replace"
dl source files replace --source my-workspace --prefix workspaces/v1/demo --path scene/manifest.json --old-file ./old.txt --new-file ./new.txt --revision '"etag-from-read"' --json
```

All four commands emit JSON. Read returns `{path, content, revision}`. To replace
an entire file, pass `write --revision` with the exact opaque revision returned
by read, instead of `--create`. Never remove a revision check to work around a
conflict. `replace` requires exactly one literal match; a missing or ambiguous
match is refused. Writes use conditional storage requests and read back the
managed object. An unconfirmed result requires inspection before retrying.
Lists return `nextCursor`; follow it even if the filtered managed page is empty.

The TypeScript API uses the same adapter contract:

```typescript
import { createClient } from '@dreamlake/dreamlake-cli/api';
const dl = createClient({ remote: 'https://api.dreamlake.ai', token });
const files = dl.files({ kind: 'source', namespace, sourceId,
  prefix: 'workspaces/v1/demo' });
const created = await files.write('scene/manifest.json', '{"assets":[]}', null);
const readBack = await files.read('scene/manifest.json');
await files.replace('scene/manifest.json', '[]', '["box"]', readBack.revision);
```

`FileWorkspace` and `FileAdapter` are exported for hosts that supply a different
authorized endpoint. The packaged adapter is for managed Sources. It does not
claim a remote browser filesystem or a Project Node filesystem. Project
operations retain their own canonical APIs. The built-in browser adapter is
provided by an active browser client and stores only temporary conversation data. Model-facing reads use
explicit ranges, whereas SDK and CLI reads return the complete bounded text.

## Custom visualization

Publish a static application into a Source with `source visualization push`:

```bash cli-help="source visualization push"
dl source visualization push ./dist --source my-data --namespace my-team
```

Use `--entry` to select an HTML entry relative to the build directory (default:
`index.html`). Build with relative asset URLs, for example Vite `base: './'`.
`--json` returns `{namespace, sourceId, entry, files, url}`; no signed URLs are
printed. The returned URL opens this Source's Visualize tab.

The command uploads a new generation under `.dreamlake/visualization/<digest>/`
and then updates `visualize` in the Source's managed root `.dreamrc` or `.dashrc`
using its current revision. Other configuration keys and old generations are
preserved. A Source with neither file gets a `.dashrc`; the command creates one
only when no resolved external configuration exists;
materialize an existing external configuration first. Upload failures leave the
pointer unchanged; concurrent config edits fail the conditional write.

The server must support `visualization-session` and isolated code hosting. The
caller needs Source USE and managed-file edit permissions. No Artifact record,
ACL or share link is created. Limits are 1,000 files, 32 MiB per asset and 128 MiB
per build. Symlinks and special files are rejected. The TypeScript API exports
`publishSourceVisualization(client.transport, namespace, sourceId, files,
{entry})`; `files` contains `{path, bytes: Uint8Array}` entries. The SDK does not
read local directories or CLI login state.

See [Custom Source visualization](https://docs.dreamlake.ai/sources/custom-visualization)
for the configuration, the browser's read-only data bridge, isolation and Python examples.

## Saved URLs

Use [Links](https://cli.dreamlake.ai/links) to save web and DreamLake URLs as ordinary files in Projects, Sources, and Bindrs. The guide
covers list, add, read, update and remove commands, immutable resource IDs,
creation recovery, version conflicts, and the TypeScript API.

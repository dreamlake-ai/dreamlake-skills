# Publish

```bash
dl artifact push <file> --id <artifact-id> --namespace <namespace>
# Built client output; check installed help and target hosting first.
dl artifact push ./dist/client --site --id <artifact-id> --namespace <namespace>
```

Read [command help and options](../reference/cli-artifacts.md#pushing).
Use the required `dreamlake-cli` skill for installation/authentication; check
`dl --version` and `dl artifact push --help` before writing. Preserve the
intended namespace, existing ID, metadata and access policy. Use a new ID only
for a separate artifact. Apply [author](author.md) before publishing new content.

## Tag a guide or update existing tags

Check `dl artifact push --help` and `dl artifact meta set --help` for tag support.
When asked to add a tag, inspect the current list first and include any labels
the user wants to retain. Leave tag options out of unrelated content updates.

```bash
# Publish a documentation artifact with the requested label.
dl artifact push ./guide.html --id guide --tags docs
# Add docs to an existing artifact that already carries guide.
dl artifact meta show guide
dl artifact meta set guide --tags guide,docs
dl artifact meta show guide
```

For tag-only edits, verify the saved labels and unchanged content version.
Only clear tags on explicit request. If the server does not confirm the change,
check the saved metadata before retrying and report any missing support.

## Associate a repository when requested

This workflow depends on the repository-association CLI/server release. Before
using it, check installed `dl artifact push --help` and `dl artifact meta set --help`.
If the needed option or server support is unavailable, report that limitation;
do not invent a fallback command or claim the association succeeded.

For “publish this Artifact and associate its repository”, first resolve the
repository: prefer the URL explicitly supplied by the user, otherwise inspect
the project's existing Git remotes without exposing embedded credentials. If
there is one unambiguous GitHub repository, use it. If multiple distinct remotes
could be intended, or none is available, ask for the intended repository rather
than guessing, creating a repository, or uploading source code as a substitute.
Use the HTTPS repository root when a Git remote uses SSH syntax. Consult the
installed help for accepted inputs and option semantics.

```bash
# New publication or a content update, with the resolved repository:
dl artifact push ./dist/client --site --id <artifact-id> --namespace <namespace> --repo-url <github-repository-url>
# Already published, and the request only adds/replaces the association:
dl artifact meta set <artifact-id> --namespace <namespace> --repo-url <github-repository-url>
dl artifact meta show <artifact-id> --namespace <namespace>
# Only when the user requests removal:
dl artifact meta set <artifact-id> --namespace <namespace> --clear-repo-url
```

Choose the command from the user's intended change: publish changed content and
associate the repository together, or edit metadata alone when only the link is
requested. Reuse the existing Artifact ID and namespace; do not republish
unchanged content, fork an Artifact, or restore Trash just to add a link. Preserve
an existing association unless the user requests changing/removing it. A request
to publish without repository association does not require a GitHub repository.

Read metadata back to confirm the saved URL. For a metadata-only edit, compare
the version before and after and confirm it stayed unchanged. Open the Artifact's
repository entry when UI access is available; otherwise report that visual check
as unverified. Do not treat a successful content upload as proof the repository
was saved if the server did not acknowledge it. Report content publication and
association separately after partial failures. Linking is not evidence that code
was pushed to GitHub or that a particular commit produced the Artifact.

## Static builds

Build/prerender the application and publish its client output, not the source
or server tree. Follow the [CLI site guide](../reference/cli-artifacts.md#static-sites-with-on-demand-files)
and [hosting prerequisites](../reference/docs-artifacts.md#static-build-directories).
If hosting is unavailable, report it; do not silently flatten the requested site.

Keep chunks and lazy imports intact. Keep startup small; defer large media,
fonts, datasets and inactive content. Check all asset paths against the output,
including paths built dynamically. Use [UIKit](uikit.md) for internal team UI.
For a slow build, follow [performance](performance.md) rather than adding a
new loader or retry mechanism without evidence.

For self-contained HTML directories, use the separate
[pages workflow](../reference/cli-artifacts.md#multiple-html-pages) and apply the
single-file authoring rules to each page. An available directory option is not
itself a reason to repackage an existing file.

## Verify the published content

Open the returned viewer link with the intended access and selected version.
Check the entry page, nested/deep link, reload, and an interaction that loads
optional code or media. For decks, visit every slide for missing assets and
exercise Present, Next and Back. Check browser errors, failed asset requests,
and document reloads during same-page navigation; use [routing](routing.md)
when state or initialization changes. Verify the affected media interaction,
not just slide navigation. Inspect both the actual embedded panel and standalone
viewer when the change affects them.

A build or upload receipt is not live verification. Fix discovered failures
within scope; report any unverified interaction explicitly. Keep these checks
in the publishing workflow, not as per-artifact runtime validation machinery.

## Thumbnail check on every update

```bash
dl artifact meta show <artifact-id> --namespace <namespace>
# Replace only when the existing cover is absent or no longer representative.
dl artifact meta set <artifact-id> --namespace <namespace> --cover ./cover.png
dl artifact meta show <artifact-id> --namespace <namespace>
```

Before updating, inspect the current cover and content. Retain an accurate custom
cover; otherwise generate and inspect a representative local image and supply
`--cover` on the push or metadata update. Prefer an explicit inspected cover for
new artifacts unless the user asks to omit it. Give new content a useful title
and description; preserve unrelated metadata on updates. Options and persistence:
[link previews](../reference/cli-artifacts.md#link-previews).

After publication, read metadata back and visually compare the gallery/list
thumbnail with the latest rendered content. Reject loading-state images. For
asynchronous scenes or automatic-generation fallback, follow
[shared preview generation](../reference/docs-artifacts.md#shared-preview-generation),
including readiness, access-triggered recovery and cooldown. Do not clear a valid
custom cover or repeatedly repush unchanged content to force generation. Separate
content failures, generation delays and third-party card caching. Report whether
the cover was retained, replaced or remains unverified.

## Conditional follow-ups

- Sharing or customer access to only the latest version: use [share](share.md)
  and read the saved policy back. Publication alone does not authorize public access.
- Older-viewer compatibility or upload retries: consult
  [incremental uploads](../reference/cli-artifacts.md#incremental-uploads).
- A client upload/registration conflict after a server upgrade or Project transfer:
  follow [ownership transfer](../reference/cli-artifacts.md#whole-project-ownership-transfer);
  obtain fresh credentials and re-upload before registration rather than retrying
  registration against a guessed storage key.
- Session affiliation: use the `session-links` action of `dreamlake-cli`.
  Retry a failed link without republishing successful content.

Return the viewer link and verified version, relevant interaction/thumbnail
results and remaining limitations. Do not include private traces or credentials.

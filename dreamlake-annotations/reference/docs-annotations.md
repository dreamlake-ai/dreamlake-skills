<!-- generated from https://docs.dreamlake.ai/annotations.md at 0.1.422 969639ed4; do not edit -->

{/* The Fig tags come from the site-wide mdxComponents map in
    site.config.ts — no import needed. Beyond the install commands,
    this page carries no code: every SDK call it describes is written
    out in /annotations/reference. */}

# Annotations

  An annotation is where your **labeled data** lives — your workflow does the labeling, the
  annotation stores its output. One episode is one raw video plus any number of annotation layers:
  anything you can pin to that video's clock. Layers are independent and open-ended — send what you
  have, add the rest later.

## Titles and share links

Open an annotation and click its title to edit it. Press Enter or leave the
field to save. Titles can contain spaces and are limited to 200 characters;
the annotation name, URL, SDK address, and stored data stay the same.
Namespace members can also edit the title from the annotation list's Edit menu.

The Share control uses the same menu as Memos. Choose **can view** or **can edit**,
then copy the link. Recipients must sign in to DreamLake. A view link allows
opening the annotation and playing its videos. An edit link also allows saving
title changes and using the existing annotation labeling preview. Timeline,
caption, and review edits in that preview are still in memory and are not saved.

Only namespace members can manage annotation links, change visibility, or delete
the annotation. Changing a link from edit to view affects existing holders;
**no access** revokes the link. Re-enabling sharing creates a new token. Revoking
a link removes that access path for new reads and video signatures; already issued video URLs remain
usable until their short expiry. Sharing an annotation does not grant access to
its namespace or other resources.

## Rename an annotation URL

Namespace members can choose **Rename URL** in the annotation header. The new
slug uses 1–64 lowercase letters, digits, dots, underscores or hyphens, starting
with a letter or digit. Existing links keep working, and data, history, sharing
and the storage name stay unchanged. Copying a share link uses the current slug.
If another rename wins while the dialog is open, the save reports a conflict;
refresh the annotation before trying again. Title editing remains independent.
See [the API and SDK reference](docs-annotations-reference.md#update-a-title-or-url-slug).

## Public catalog reads

`GET /namespaces/:slug/annotations` accepts requests without an Authorization
header. Anonymous callers see live public annotations. Signed-in nonmembers can
also see annotations for which they have an accepted, active share. Namespace
members see the namespace's live annotations. An invalid or expired token returns 401.

Public and unlisted annotations allow anonymous detail and presigned content
reads by direct link. A private annotation requires namespace membership,
a qualifying share, or read access through a Project. Inaccessible, missing and
deleted annotations return 404. A signed-in share editor can change the title.
Share editors and Project writers can request scoped content uploads under the
[Project attachment access rules](#project-attachment-access). Creation,
visibility changes and deletion require namespace authority.

## Browsing in the app

`/<namespace>/profile?tab=annotations` and `/<namespace>/annotations` share the
same catalog. Personal owners and organization members see the resources and
operations permitted to them; anonymous visitors see public annotations. Signed-in visitors may also see
annotations shared with them. Profile has an identity rail, while the
application sidebar follows the selected account.

Public details open without signing in. Standalone annotations show resource
breadcrumbs. Embedded annotations stay in their containing project. The raw
track viewer is available for custom schemas and for inspecting the tracks
behind a video annotation. See [Profiles and workspaces](docs-workspaces.md).

## Prerequisites

```bash
curl -fsSL https://dl.dreamlake.ai/install.sh | bash   # the dreamlake CLI
pip install dreamlake dreamdb   # SDK + storage engine
brew install ffmpeg             # transcoding (any install method works)
dl login                 # browser sign-in
```

In CI, set `DREAMLAKE_API_KEY` to an [API token](https://docs.dreamlake.ai/api-tokens). Uploading an
annotation needs full access.

Windows, what the installer puts where, release channels, and auto-update:
[Install](https://docs.dreamlake.ai/#install).

## Upload it

One call. The video is transcoded for the browser, each layer is stored
against its clock, and adding a layer later just means passing one more
argument. Give the episode an id you'll recognise — that's the handle for
coming back.

## Keep adding

Open an annotation by name on any day and add to it. Revisions never overwrite —
newest wins, history stays.

| Later, you can                    | Effect                                         |
| --------------------------------- | ---------------------------------------------- |
| add another episode               | the annotation grows                           |
| revise a layer                    | newest wins, old versions kept                 |
| add a layer you skipped           | it shows up on an episode you already uploaded |
| add a layer type that ships later | same thing — just another revision             |
| add a camera angle                | views share one clock; video is add-only       |
| make it public                    | anyone can open it, no login                   |

Nothing you upload today has to be re-uploaded to benefit from what ships
tomorrow.

## Watch it

Open the web app → **Annotations** → your annotation → your episode.

How a layer is drawn follows from how it's pinned — which is why the list can
grow without the picture changing:

| A layer pinned to | Is drawn                                       | Shipping today                     |
| ----------------- | ---------------------------------------------- | ---------------------------------- |
| a frame           | on the picture, tracking playback              | joint skeletons, 3D reconstruction |
| an interval       | as labeled bars on the timeline; click to seek | action segments                    |
| the whole episode | as episode metadata                            | task labels                        |

Each is optional. The player shows what you have and skips what you don't —
a bare video simply streams.

## Search it

An annotation is searchable once its episodes have search vectors. With
`pip install "dreamlake[search]"`:

```python
ann.embed_episodes()                  # frame vectors (CLIP ViT-B/32) + segment-label vectors (BGE-small)
ann.search("picking up thread snips") # -> [{"episode_id", "time_sec", "score", "source", ...}]
```

Frame vectors come from each camera's source video. Run `embed_episodes()`
where those files are, or pass `video_path=` per episode.

In the web app, an annotation shown through an [Output Source](https://docs.dreamlake.ai/sources#show-an-annotation-as-an-output-source)
has **Enable semantic search** above the viewer:

- **Model download:** enabling it downloads the two query models (about 100 MB)
  into the browser once.
- **What to search:** **Segments** (the default) ranks the labelled segments,
  **Frames** ranks the sampled frames, and **Both** fuses the two rankings the
  way `ann.search(..., kind="both")` does. Segments and Frames show each
  result's similarity score. Clicking a result seeks the player to that time.
- **Complete for small annotations:** the browser scores every stored vector,
  up to 20,000 vectors or 64 MiB per field. Above that, or when the exact scan
  is unavailable, it falls back to the approximate index and the panel says so,
  because some matches may be missing.
- **Ranking, not judgement:** results are the closest stored matches, best
  first. A close match is not necessarily the moment you meant.
- **Private reads:** the search reads the annotation's stored vectors privately,
  like the viewer. Nothing is sent to a search service.
- **No vectors yet:** if the annotation has none, it says which are missing
  instead of returning no matches.

## When there's no overlay yet

Every annotation page has two views, and the second one always works.

**Preset view** is what the last section showed: the annotation's type label
matches a preset, and you get the player with its overlays.

**Raw tracks view** ignores presets and lists every track straight off the
manifest — name, kind, values along the timeline. Label, JSON, embedding,
video; it doesn't matter.

| If your data        | You get                                           |
| ------------------- | ------------------------------------------------- |
| matches a preset    | the rendered view, overlays and all               |
| doesn't, or not yet | the raw track view — nothing hidden, nothing lost |
| gets a preset later | the rendered view, with no re-upload              |

So a new kind of data is **useful the day you upload it**.

## Bring your own schema

The same machinery with the lid off: declare any columns you like — sensor
readings, JSON, images, embeddings — anchored to timestamps, or to row
numbers when your data has no clock. It's also the escape hatch when the
layer you need doesn't exist yet.

| Rule                    | What it means for you                                 |
| ----------------------- | ----------------------------------------------------- |
| append-only, write-once | a value at a given time and column is never rewritten |
| one commit per write    | send batches, not one point at a time                 |
| one writer at a time    | parallel writers to the same annotation will clash    |

Custom annotations appear in the catalog under their own type label; today
you read them back through the SDK.

## Share it

Annotations are **private** by default.

|                        | Who can view                      |
| ---------------------- | --------------------------------- |
| 🔒 private _(default)_ | namespace members and users with applicable project or resource access |
| unlisted | anyone with the direct link |
| 🌐 public              | anyone, no login                  |

An unqualified name uses the Python SDK’s effective namespace. Use
`namespace/name` to address an annotation in a specific organization.

## Let Claude do it

Install the [annotations skill](https://github.com/dreamlake-ai/dreamlake-skills)
(`dl init` once, then `dl skill install dreamlake-annotations`;
or copy `dreamlake-annotations/` from the latest
[release](https://github.com/dreamlake-ai/dreamlake-skills/releases/latest) tarball
into your agent's skills directory) and skip the SDK — describe what you
want, it makes the calls:

| You say                                                          | It does                                     |
| ---------------------------------------------------------------- | ------------------------------------------- |
| _"upload this clip with its hand skeletons and action segments"_ | creates the annotation, uploads the episode |
| _"add the 3D reconstruction to ep-001"_                          | fills in the missing layer                  |
| _"add a wrist camera to ep-001"_                                 | attaches the second view                    |
| _"make this annotation public"_                                  | flips visibility                            |

## Next steps

    The manual — every method, argument and data shape, with the code this page leaves out.

    Every layer's exact fields, including 3D reconstruction.

## Project attachment access

Explicit user/team Project READ grants content reads for its live Annotation
attachments; WRITE/ADMIN permit supported content uploads. Public Project
visibility does not open a private Annotation. Independent resource policy
remains valid, and detaching or revoking removes only inherited access.

Attaching requires Project content creation and independent sharing-management
authority. Project grants do not grant catalog/schema management, resource
deletion, ownership transfer or infrastructure credentials. Delegated uploads
require resource-scoped temporary credentials; static custom-S3 credentials and
unscoped STS fallback are refused with `DELEGATED_UPLOAD_UNSUPPORTED` (403).
An annotation owned by another namespace attaches only through its owner's
[cross-namespace mount grant](https://docs.dreamlake.ai/api/external-mounts).

The Project-sharing backend and Web update are released. CLI Project commands
require 0.62.0 or later; Python Project support requires SDK 0.29.0 or later. See the
[Project resource access contract](docs-dev-notes-project-resource-sharing.md).

For a whole-Project transfer, check the streaming version in the server's review.
Version 2 can carry eligible private, source-owned Annotation attachments and
preserves their IDs and stored content. Version 1 accepts Memo and Artifact
attachments. A blocker in the preview applies to the whole move.
See [streaming catalog closure v2](https://docs.dreamlake.ai/dev/notes/project-note-transfer#streaming-catalog-closure-v2).

## Related resources and activity

Open the collapsed context panel for **Related** resources and **History**.
Explicit links, accessible saved sessions, and recent recorded activity remain
separate. Links can also be recorded from the Memo editor and through the API or
CLI. See [relationships, permissions and API identities](https://docs.dreamlake.ai/memos/activity).

## Saved URLs

Save web and DreamLake addresses as [link files](https://docs.dreamlake.ai/links) in Project, Source,
and Bindr file lists. They use the ordinary file preview and actions.

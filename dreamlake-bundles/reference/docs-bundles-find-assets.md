<!-- generated from https://docs.dreamlake.ai/bundles/find-assets.md at 0.1.309 eb3f3179f; do not edit -->

# Find and share bundle assets

Use the [Use a bundle guide](docs-bundles-use.md) to pin and pull an entry once you find it.

## Browse in the app

| Page | Route |
|---|---|
| Bundle, latest version | `/:ns/bundles/:name` |
| Bundle version | `/:ns/bundles/:name/v/:v` |
| Entry, latest version | `/:ns/bundles/:name/entries/:entry` |
| Entry at a bundle version | `/:ns/bundles/:name/v/:v/entries/:entry` |

### Identify a bundle or an entry

Use the displayed bundle address `namespace/bundle-slug` as its identifier.
For an exact entry link or command, include the immutable version and entry
slug, as in `namespace/bundle-slug@version#entry-slug`. Titles describe the
content and can change. Copy the qualified ref when recording a release or
sharing a pinned entry.

### Read documentation for a snapshot

On workspace versions with bundle README support, use the **README** tab
on a bundle or entry page when the author has provided one. Set the version
first. Entry links, downloadable files, images, and videos in the README
stay with the selected snapshot and use your current access. See
[Bundle READMEs](docs-bundles-reference.md#bundle-readmes) for supported content.

## Find an entry from the terminal

```bash
dl bundle info dreamlake/bundle-example
dl bundle search --robots arm
dl bundle search --scenes workcell
dl bundle browse --robots arm
```

The kind shortcuts and picker require CLI 0.159.0 or later. In the picker,
each line shows a ref, entry kind, and short summary. Select a result to
print its exact ref, then [add it to your project](docs-bundles-use.md).
Semantic search across bundles is under construction.

## Search in one bundle

**Availability:** The server must support indexed search, and the Bundle must
have a published search index. On a self-hosted instance, an operator can
enable the feature with `BUNDLE_SEARCH_ENABLED=1`. The global keyword catalog
is also available for discovery across Bundles.

Search in one bundle finds the 3D entries of that bundle: robots, parts,
objects and scenes that have a model file. You can search by entry ID or in
plain language. An index is built for one bundle at a time, and only after an
administrator enables it.

### Enable search (Owner or Admin)

Only the owner of a personal namespace, or an Owner or Admin of an
organization namespace, can manage the index. Other members do not see the
tab.

1. Open the bundle page and select the **Search index** tab.
2. Click **Enable search**. DreamLake indexes the pinned native entry metadata
   and computes multilingual semantic vectors in process for the latest version
   in the background. The tab shows the progress; you do not have to reload the
   page.
3. When the build is verified and published atomically, the tab shows
   **@N is searchable**, with the number of indexed entries, vectors, entries
   without a preview and failed entries.

The index is pinned to one bundle version. Turn on **Follow new releases** to
queue a build when a new version publishes. If several versions publish while
the index is busy, the next build targets the newest queued version. The tab
shows the serving version and any queued update. Use **Rebuild at @M** to
refresh manually. The published index stays searchable until a replacement
publishes. A failed build can be retried from the tab.

In v1 there is no LLM labeling service: **Generated labels** and **Show
previews to the labeling model** are off by default (`labels: false`,
`previewsToLabeler: false`) and LLM labeling is deferred to a future release.
The policy switches on the same tab control semantic vectors (`embeddings:
true` by default) and, when a labeling model is configured in a later release,
generated labels. The switches under **Models outside the domain** are off by
default, also for a public bundle. Each one permits one type of input (entry
text, previews, reader queries) to go to a model that the operator configured
as external.

### Find the source repository

When the bundle author provides a **Source repository** link, use it to find
the checkout that built the release. Compare the source manifest and the
release revision with the entry you want to use before making edits.

### Search and open an entry (readers)

Everyone who can read the bundle can search it: members, readers of a public
bundle, and holders of a valid share link. The search field is on the
**Entries** tab. It appears only when an index is published.

- Type an entry name or a source ID to get that entry first. Only an exact
  name or an ID that belongs to one entry counts as exact.
- Type a description, for example `something to wrap a wound`, to search by
  keywords and by meaning.
- Click a result to see its summary. **From the bundle** shows the metadata
  that the bundle holds, including labels written in its USD files.
  **Generated for search** appears only when generated labels were enabled on a
  server with a labeling model (not used in v1). Size, material and license
  come only from the bundle.
- **Open entry at @N** opens the authenticated entry page at the indexed
  version (`/:ns/bundles/:name/v/:N/entries/:entry`), not at the latest
  version. On that page, self-contained model entries include a browser
  **Download asset (.zip)** action that verifies each file by BLAKE3 and
  preserves relative asset paths (alongside `dl bundle pull`). When the index
  is older than the latest version, a line below the field shows the two
  versions.

An entry without a preview is still found by its text. Its card shows
`no preview`.

### Search and pull from the terminal

Pass a Bundle to `dl bundle search --bundle`. Append a numeric snapshot to
require that version. Use an indexed Bundle you can read in these examples.

```bash
dl bundle search "red mug" --bundle 'your-team/kitchen@4' --objects
dl bundle search "red mug" --bundle 'your-team/kitchen@4' --objects --json
dl bundle pull 'your-team/kitchen@4#mug-red' -o ./mug
```

Replace the example pull ref with the ref printed by search or the
`hits[].indexedRef` field in JSON. Use the same ref with
[`dl bundle add`](docs-bundles-use.md) to save the dependency in a workspace.
Compare `indexed.version` and `latestVersion` before choosing a release.
If the requested snapshot and the serving snapshot differ, ask an Owner or
Admin to rebuild at the desired version. See the
[CLI search reference](https://cli.dreamlake.ai/bundles/reference#read) for
pagination and ranking modes.

### Failures

- If a build fails, the index that was searchable stays searchable. The tab
  shows the reason and a **Retry** button. Entries that were already
  processed are not processed again.
- If only some entries fail, the build is published. The tab lists each
  failed entry with the reason and the number of attempts. The next build
  tries them again.
- If the semantic model does not answer during a search, the search uses
  keywords only and shows this above the results.
- Until the first build is published, readers see no search field.

### When access or the policy changes

- DreamLake checks read access on each search. A member who is removed, or a
  share link that is revoked, cannot search from the next request. A bundle
  that the reader cannot open shows as not found, the same as without search.
- When you make the policy stricter, readers stop getting the labels or the
  semantic results that the policy no longer permits from the next request,
  before the rebuild finishes. A rebuild starts automatically.
- A deleted bundle is not searchable. A purge removes its index.

## Built-in agent

The built-in agent can read bundles. It cannot change them.

| Tool | Use |
|---|---|
| `dreamlake_bundles_list` | List the bundles of a namespace. |
| `dreamlake_bundle_search` | Search entries across bundles, by keyword. |
| `dreamlake_bundle_search_assets` | Find simulation assets in one bundle that has a search index. Refer to [Find simulation assets](#find-simulation-assets). |
| `dreamlake_bundle_get` | Read a bundle or a bundle version. |
| `dreamlake_bundle_get_entry` | Read one entry. |
| `dreamlake_bundle_tree` | List the files of a bundle version. |
| `dreamlake_bundle_view_images` | View the preview images of a bundle or an entry. |

To make a new version, use `dl bundle push`.

### Find simulation assets

The tool needs a published [index for the Bundle](#search-in-one-bundle) and
runs with the signed-in caller's read access.

`dreamlake_bundle_search_assets` searches the 3D entries of one bundle and
returns, for each result, what a task needs to select an asset and to pin it.
It reads with the access of the signed-in user, the same as the other bundle
tools: a bundle that the user cannot read answers as not found. It never
falls back to the search across bundles.

| Argument | Meaning |
|---|---|
| `namespace`, `bundle` | The bundle to search. Required. |
| `q` | An entry name, a source ID, or plain language. Empty lists the indexed entries. |
| `kind` | `robot`, `part`, `object` or `scene`. Use it only when the task names a catalog kind. A role such as "cup" or "table" is not a kind: those assets are usually stored as `object`. |
| `limit`, `cursor` | Assets per call: default 2, at most 3. A larger `limit` (up to 10, as in earlier inputs) is reduced to 3 before the search, so `nextCursor` continues with the next distinct assets. Send `nextCursor` back with the same arguments. |
| `version` | The bundle version that the index must be pinned to. |

A call returns a short list, not the catalog, so that several role queries
fit in the context of a model. The text of each result is shortened: long
descriptions, USD documentation that repeats the description, and long lists
of tags and labels are cut. The source IDs, `locked`, `physicalEvidence` and
the unknown fields are kept. Search once for each role, and use `nextCursor`
when the first assets do not fit the task. The REST API and the SDKs are not
limited by this.

The result states the outcome of `kind` in `kindFilter`: `requested`, the
`matched` count, `noHitsInKind`, and `suggestions`. `hits`, `total` and
`nextCursor` always describe the filter that you asked for. When the first
page of a search with a `kind` and a `q` has no hits, the tool reads the same
index once more, for the same user, at the exact `indexed.version` that
answered, without the `kind`, and returns up to 2 results in
`kindSuggestions`. They are not matches of the filter. Use them as candidates
for the role, and compare `dimensionsM` to choose a size variant. A filter
with 0 hits never shows that the asset does not exist. If the second read is
refused, differs in version or fails, there are no suggestions
(`suggestions` is `unavailable`); nothing else is searched.

The tool is for semantic discovery and has no ranking-mode argument. It
always searches by meaning and keywords together, in any language of the
query. When the semantic model or the policy of the bundle does not allow
vectors, the search uses keywords by itself, and `ranking.notes` and
`ranking.semanticFallback` say so. `ranking.requestedMode` is always
`hybrid`. An older recorded input that names a `mode` is refused by the
current schema. The `mode` of the REST API, the SDKs and `dl bundle search` is
not changed.

Each result has four parts. Keep them apart when you report a selection.

| Part | Source | Use |
|---|---|---|
| `locked` | The index | `ref` is `namespace/bundle@indexedVersion#entry`. With `effectiveHash`, it identifies the asset. Also carries `directive` (`:bundle[...]`), `entryUrl` (the authenticated pinned entry page with browser `.zip` download for self-contained model entries), and `cli` (`dl bundle pull '<ref>'`). |
| `native` | The bundle | Tags, license, attribution, format, model path, source IDs and the labels in its USD files, as authored. |
| `generated` | A model | `null` in v1 (no LLM labeling service). When labeling is configured in a future release, a summary and search terms — never evidence of a physical property. |
| `physicalEvidence` | The bundle | `dimensionsM`, `massKg`, `upAxis`, `rigidBodyCount` and `source`. |

`dreamlake_bundle_get_entry` returns the directive, `entryUrl`, and the CLI
command for the snapshot you specify. For a download request, the agent
provides the pinned entry page and the exact pull command. The page offers
a ZIP for self-contained model entries. Use the CLI for an entry with
referenced dependencies.

`physicalEvidence` holds only values that the bundle states with a unit:

- The `physical` object of the entry manifest: `dimensions_m`, or `extents`
  with `meters_per_unit`; `mass_kg`, or `mass` with `kilograms_per_unit`;
  `up_axis`; `rigid_body_count`; and `source`, a text that says where the
  values come from.
- The metadata of the root USD file of the entry (`model`), as the file
  authors it: `metersPerUnit`, `kilogramsPerUnit`, `upAxis`, and
  `asset_extents`, `mass` and `rigid_body_count` in
  `customLayerData.SimReady_Metadata`. This works for a text file (`#usda`)
  and for a binary file (`PXR-USDC`, up to 4 MiB). The server opens a binary
  file with a pinned OpenUSD in a short-lived child process, reads only the
  metadata of that one file, and opens no sublayer, payload or reference.
  When the reader is not installed or the file cannot be read, the facts are
  unknown.

You do not have to write `physical` for assets whose root USD file authors
these values, like NVIDIA SimReady assets. Add it for the other assets, or
to state a value that the file does not author.

The manifest has priority for each field. `source` names the origin of the
values; when the fields have different origins, it names the origin of each
field. DreamLake does not measure a mesh and does not assume a unit. A
length needs an authored length unit, and a mass needs an authored mass
unit: many SimReady files author `metersPerUnit` but not
`kilogramsPerUnit`, and their `massKg` is then `null`.

Text from the bundle or from a model can contain a URL. The tool removes the
credentials, the query and the fragment of every URL in it, so a signed link
never reaches the model. `native.importedFrom` shows where an entry was
imported from, only when nothing had to be removed from it.

Rules for a selection:

1. Check access first. Read the robot bundle and the asset bundle with the
   bundle tools. If one of them is not found, stop and ask the user for
   access. Do not select from a different bundle.
2. Pin the version. Send `version` when the task names one. A requested
   version is a pin: do not drop it, and do not use another version to
   fulfil the request. `indexed_version_mismatch` means that the index is at
   a different version. Report it, and ask an Owner or Admin to rebuild the
   index at the requested version. Use another version only if the user
   names it. `search_not_available` means that the bundle has no published
   index.
3. Use `physicalEvidence` to compare a candidate with the task. `dimensionsM`
   is the outer size along X, Y and Z. A `null` field is unknown. It is not
   zero. A `null` object means that the index was built before the evidence
   was recorded. `missingPhysicalFields` lists the unknown fields of each
   result; report a constraint on one of them as unknown.
   When a task needs several roles (a table, a cup, a bin), search once for
   each role with the same `version`. Do not join the words of several roles
   in one query, and say which role has no result.
4. Report the gaps. The tool does not tell if a gripper can hold the asset,
   the inner size of a container, the joints, the controllers, or if the
   license is acceptable for a use. `notAssessed` lists these items. Read the
   entry with `dreamlake_bundle_get_entry`, or ask the user. Do not estimate.
5. When `ranking.semanticFallback` is not `null`, the search used keywords
   only. Tell the user, and try the entry name or the source ID.

To state facts that the root USD file does not author, add `physical` to the
entry manifest, push, and rebuild the index:

```jsonc
{
  "kind": "object",
  "model": "mug-b01/simready_usd/sm_mug_b01.usd",
  "physical": {
    "extents": [0.0876, 0.1276, 0.1004],
    "meters_per_unit": 1.0,
    "mass": 1.6088,
    "kilograms_per_unit": 1.0,
    "up_axis": "Z",
    "rigid_body_count": 1,
    "source": "vendor data sheet, 2026-11-20"
  }
}
```

A local check of the tool runs without a model and without credentials. It
uses a local test database and an in-memory object store. The inputs are 26
public NVIDIA SimReady entries (`entries.jsonl` and the unmodified upstream
USD files, 23 of them binary). The manifests have no `physical` object, so
every value comes from the root files. Set `DREAMLAKE_USD_PYTHON` to a
Python that has the `usd-core` version of
`src/bundles/search/usdc_requirements.txt`:

```bash
cd dreamlake-server
DREAMLAKE_USD_PYTHON=<python with usd-core> \
pnpm exec dotenv -e .env.test -- tsx scripts/bundle-search-agent-smoke.ts \
  --inputs <dir with entries.jsonl> --downloads <dir with <id>/upstream/>
```

## Refer to a bundle in Memos and Chats

Write the `:bundle` directive in a Memo or a Chat message. It uses the same
address as `refs` and the lock file:

```markdown
The robot is :bundle[fortyfive/astribot-s1@7#s1-dual-wuji].
The mugs are in :bundle[fortyfive/kitchen@4].
```

The directive shows an inline card with the thumbnail (or an icon for the
kind), the kind, the title and the displayed version. Click the card to open
the bundle or entry page. Type `:bundle[` in the editor to search bundles and
entries, or use **⌘K** → `/bundle`. Refer to
[Linked memo items](https://docs.dreamlake.ai/notes/linked-items#bundles) for the full syntax.

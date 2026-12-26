<!-- generated from https://docs.dreamlake.ai/bundles/find-assets.md at 0.1.422 969639ed4; do not edit -->

# Search API

Search returns a reference you can use to load an entry. Use the
**catalog** to find out which Bundle has an asset. Search **within a
Bundle** when you need results from a particular indexed snapshot.

| Scope | Request | Ref to save |
| --- | --- | --- |
| Catalog | `GET /bundle-search` | `hits[].ref` |
| One indexed Bundle | `GET` or `POST /namespaces/:ns/bundles/:name/search` | `hits[].indexedRef` |

## Search the catalog

This public request finds a part by its entry name. No local project
is required.

```bash
curl -fsS 'https://api.dreamlake.ai/bundle-search?q=docking-docking-usd-5c4dfa1&ns=fortyfive&kind=part&limit=1'
```

Here are the fields you need to fetch that result.

```json
{
  "hits": [
    {"ref": "fortyfive/wuji@1#docking-docking-usd-5c4dfa1", "kind": "part"}
  ],
  "nextCursor": null
}
```

Use `q` for keywords (up to 200 characters), `ns` for the namespace and
`kind` for the entry type. The response includes counts in `facets.kind`.
The default page has 20 results. Set `limit` up to 100. To read the next
page, pass `nextCursor` as `cursor` with the same filters. Stop when it is
`null`.

## Find an entry from the terminal

```bash
dl bundle search docking-docking-usd-5c4dfa1 --namespace fortyfive --parts --json
dl bundle entry 'fortyfive/wuji@1#docking-docking-usd-5c4dfa1' --json
```

The entry’s `kind` describes its role. A `part` might be USD or MJCF.
Check `manifest.model` before choosing a loader. For interactive selection,
use `dl bundle browse --robots arm` and copy the ref it prints.
[Use a published part](docs-bundles-cookbook.md#try-a-published-part)

## Search in one bundle

A published index covers the robots, parts, entities and scenes with
models in one snapshot. It can lag behind a new release. Compare
`indexed.version` with `latestVersion` before you choose an entry.

| Parameter | Meaning |
| --- | --- |
| `q` | An entry name, a source ID or a description |
| `kind` | `robot`, `part`, `entity` or `scene` |
| `version` | Require the index to match this snapshot number |
| `mode` | `hybrid`, `keyword` or `keyword-native` |
| `limit`, `cursor` | 20 results by default, up to 50. Use the returned `nextCursor` for the next page. |

### Search and pull from the terminal

Substitute an indexed Bundle you can read. Here the search requires
snapshot 4. Replace `mug-red` with the entry returned in `hits[].indexedRef`.

```bash
dl bundle search "red mug" --bundle 'your-team/kitchen@4' --entities --json
dl bundle pull 'your-team/kitchen@4#mug-red' -o mug
```

To save the dependency in a project, pass the same ref to
[`dl bundle add`](docs-bundles-use.md#add-a-published-model).

### Failures

| Result | What to check |
| --- | --- |
| `404` | Verify the name, read access and whether the server supports indexed search. |
| `409 search_not_available` | The Bundle has no published index. Use the catalog or ask an owner to enable search. |
| `409 indexed_version_mismatch` | Inspect the serving version. Request a rebuild if you need a different snapshot. |
| `ranking.semanticFallback` | The service used keywords. Read `ranking.notes` before interpreting the result. |

## Browse in the app

| Page | Route |
|---|---|
| Bundle, latest version | `/:ns/bundles/:name` |
| Bundle version | `/:ns/bundles/:name/v/:v` |
| Entry, latest version | `/:ns/bundles/:name/entries/:entry` |
| Entry at a bundle version | `/:ns/bundles/:name/v/:v/entries/:entry` |

### Identify a bundle or an entry

Copy the full ref when you share a result. Titles can change. A ref like
`fortyfive/usd-laundry-examples@1#pile-a` identifies one entry in a
specific snapshot.

### Read documentation for a snapshot

Select the version before opening the **README** tab. Its links, images
and downloadable files follow the selected snapshot.
[Bundle READMEs](docs-bundles-reference.md#bundle-readmes)

### Find the source repository

Follow **Source repository** when the author provides it. Check the
revision used to build the snapshot before editing the source.

### Search and open an entry (readers)

When an index is available, type a name, ID or description on the
**Entries** tab. Choose **Open entry at @N** to review the indexed
snapshot. An entry can appear in results without a thumbnail. Use
`dl bundle pull` when the model has dependencies.

### Enable search (Owner or Admin)

Open **Search index** and select **Enable search**. The tab reports
progress and shows **@N is searchable** when the index is ready. Select
**Follow new releases** for automatic updates or **Rebuild at @M** to
request a specific version. The previous index serves queries until the
replacement is ready. If a build fails, check the reason and select
**Retry**.

### When access or the policy changes

Each request checks read access. Revoking a share link or removing a
member takes effect on the next request. Stricter search policies take
effect while the index rebuilds.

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

`dreamlake_bundle_search_assets` searches an indexed snapshot with your
read access. Pass `namespace`, `bundle` and `q`. Include `version` to pin
the index. The tool returns two results by default and up to three at a
time. Continue with `nextCursor`. It requests hybrid ranking.

If a `kind` filter returns no matches, check `kindSuggestions`. These are
other candidates for the same role. For example, a cup generally has kind
`entity`. A suggestion falls outside your original filter.

| Part | Source | Use |
|---|---|---|
| `locked` | The index | `ref` is `namespace/bundle@indexedVersion#entry`. With `effectiveHash`, it identifies the asset. Also carries `directive` (`:bundle[...]`), `entryUrl` (the authenticated pinned entry page with browser `.zip` download for self-contained model entries), and `cli` (`dl bundle pull '<ref>'`). |
| `native` | The bundle | Tags, license, attribution, format, model path, source IDs and the labels in its USD files, as authored. |
| `generated` | A model | `null` in v1 (no LLM labeling service). When labeling is configured in a future release, a summary and search terms — never evidence of a physical property. |
| `physicalEvidence` | The bundle | `dimensionsM`, `massKg`, `upAxis`, `rigidBodyCount` and `source`. |

Use `physicalEvidence` to check size, mass and units. The entry
manifest has priority over root USD metadata for each field. A missing
unit can leave a value unknown. For example, `metersPerUnit` alone
cannot establish `massKg`. Report missing evidence before choosing
a model for a simulation. [Physical properties](docs-bundles-reference.md#physical-properties)

## Refer to a bundle in Memos and Chats

Write the `:bundle` directive in a Memo or a Chat message. It uses the same
address as `refs` and the lock file:

```markdown
The starting state is :bundle[fortyfive/usd-laundry-examples@1#pile-a].
The examples are in :bundle[fortyfive/usd-laundry-examples@1].
```

The directive shows an inline card with the thumbnail (or an icon for the
kind), the kind, the title and the displayed version. Click the card to open
the bundle or entry page. Type `:bundle[` in the editor to search bundles and
entries, or use **⌘K** → `/bundle`. Refer to
[Linked memo items](https://docs.dreamlake.ai/memos/linked-items#bundles) for the full syntax.

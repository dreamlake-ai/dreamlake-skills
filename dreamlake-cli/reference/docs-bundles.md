<!-- generated from https://docs.dreamlake.ai/bundles.md at 0.1.260 35bf62ab5; do not edit -->

# Bundles

  A **bundle** is a versioned set of files and named **entries**. An entry is
  a robot, a part, an object, a scene, an env or an env-set. Use bundles for
  all new simulation content. Bundles replace libraries and scenes for new
  work.

**Status:** Released. The `dl bundle` commands (CLI 0.143 and later), the
`/bundles` REST API and the bundle pages on dreamlake.ai are in production.
Libraries and scenes continue to operate until they are cut over to bundles.
Refer to [Migrate to bundles](https://docs.dreamlake.ai/bundles/migration).

## Bundle and entry

A **bundle** is the unit of storage and of versioning. It holds files and
entries. Each bundle version (`@1`, `@2`, ...) is immutable. DreamLake keeps
all versions.

An **entry** is a named member of a bundle. Each entry has one JSON manifest file,
`entries/<name>.json`. The address of an entry is:

```text
ns/bundle@N#entry
```

Example: `fortyfive/astribot-s1@7#s1-dual-wuji` is the entry `s1-dual-wuji`
in version 7 of the bundle `astribot-s1` in the namespace `fortyfive`.

One bundle can hold entries of one kind (for example, a set of objects) or of
many kinds (for example, a task with a scene, an env and an env-set).

```text
fortyfive/astribot-s1@7
├── bundle.json                title, description, tags, license, attribution
├── entries/
│   ├── s1-base.json           kind: robot
│   ├── s1-dual-wuji.json      kind: robot   (s1-base + 2 x wuji-right)
│   └── wuji-right.json        kind: part
└── shared/s1-meshes/ ...      large files, stored one time in the bundle
```

### A bundle is a unit of release

Put entries in one bundle when they must change together. Example: a robot
base and its variants, which share meshes. Put each product that has its own
releases in its own bundle. Example: each robot, each hand, each object set.

Use pinned refs between bundles. Then a new release of one product goes into
another product only when you change its pin.

Bundles for one physical unit (calibration) or for one task (scene and env)
refer to the product bundles. Example:

| Bundle | Holds |
|---|---|
| `fortyfive/astribot-s1` | The S1 base and its grippers. |
| `fortyfive/wuji` | The hands. |
| `fortyfive/flexiv` | The Rizon 4s arm and the claw. |
| `fortyfive/rizon4s-bench` | The calibrated units of the lab. It refers to `fortyfive/flexiv`. |

### Storage

Each bundle has its own storage. DreamLake stores each file one time in a
bundle, across all versions of that bundle. Files are not shared across
bundles or namespaces. Hashes are BLAKE3-256, written `blake3:<hex>`.

### Code

Bundles do not contain code. Register UDF and env code with `dl runnable`
(kind `udf`). An env entry refers to its code with a `code` field. Keep LLM
agent definitions in `dl agents`.

## Kinds

The `kind` field of the manifest gives the kind of the entry. Each entry has
one kind.

| Kind | Use |
|---|---|
| `robot` | A robot model. A robot can declare `slots` where parts attach. |
| `part` | A part that attaches to a robot slot, for example a hand or a gripper. A part declares a `mount`. |
| `object` | One object, for example a mug. |
| `scene` | A world. A scene can contain robots or not contain robots. |
| `env` | A scene plus a task contract: rate, modes, reset, limits and a reference to code. |
| `env-set` | A set of env variations, from a generator or from a list of envs. |

Robots and parts are separate entries. Composition occurs when an entry is
used: a manifest lists `ops` (`Merge`, `Attach`, `Update`, `Remove`,
`Replace`, `Vary`) that combine entries. The [manifest
reference](https://docs.dreamlake.ai/bundles/reference#entry-manifest) gives all fields.

## Manifests are JSON

`bundle.json` and each `entries/<name>.json` are JSON files. DreamLake does
not accept YAML manifests. In your source files you can write `//` line
comments and `/* */` block comments, like `tsconfig.json`. Trailing commas
are not permitted.

```jsonc
{
  // Robot with two hands. Hands come from the wuji-hands bundle.
  "kind": "robot",
  "title": "Astribot S1 with two Wuji hands",
  "uses": [
    "shared/s1-meshes/",
    "robots/s1-dual-wuji/"
  ],
  "refs": [
    "fortyfive/wuji-hands@3#wuji-right"
  ]
}
```

Comments are permitted only in your **source** manifests: the files in
your local directory or code repository. `dl bundle push` converts each
source manifest to the **stored form** before upload: plain JSON without
comments, object keys sorted, 2-space indent, UTF-8, LF line endings, one
final newline. Arrays keep their order. A bundle version stores only the stored form. Pulled
bundles and lock files are plain JSON.

To normalize the whitespace of your source manifests, run:

```bash
dl bundle fmt ./my-bundle
```

`fmt` changes only whitespace. It keeps comments and key order. It does not
change the stored form, thus it does not change entry versions.

`dl bundle cat` prints a manifest. For a local `dir#entry`, a bundle
directory or a manifest file, it prints the source as written. For a remote
reference, it prints the stored form. To give a local source manifest to a
tool that reads only plain JSON, such as `jq`, remove the comments:

```bash
dl bundle cat ./my-bundle#s1-dual-wuji --strip-comments | jq .uses
dl bundle cat fortyfive/astribot-s1@7#s1-dual-wuji | jq .uses
```

## Versions

Each push makes a new bundle version. A new version changes only the paths
that you changed, but each entry gets a new **effective hash** only when its
inputs change.

The **effective hash** of an entry is the hash of:

1. the bytes of its stored manifest,
2. the file content under each of its `uses` prefixes,
3. the effective hashes of its `refs`.

The server calculates the effective hash when it writes a version. The server
does not read MJCF, URDF or USD content. The [hashing
algorithm](https://docs.dreamlake.ai/bundles/reference#hashing) gives the exact bytes.

### Displayed version

The **displayed version** of an entry is the bundle version where its
effective hash last changed.

Example: the bundle `astribot-s1` has versions `@1` to `@9`. The entry
`s1-dual-wuji` changes at `@5`, `@7` and `@9`. Its displayed versions are
`@5`, `@7` and `@9`. A reference to `@8#s1-dual-wuji` resolves to
`@7#s1-dual-wuji`, because the entry did not change between `@7` and `@8`.

The effective hash uses the bytes of the stored manifest. Thus these changes
in a source manifest do not give the entry a new version: comments,
whitespace, key order and number spelling (`1.0` or `1`). Only a change of a
value gives a new version. The order of items in an array is part of the
value: for example, the order of `uses` and of `ops`. To see
the effective hashes before you push, use `dl bundle push --dry-run`.

Caches, evaluation results and lock files use the effective hash. Thus a new
bundle version that does not change an entry does not invalidate the caches
of that entry.

### Incompatible changes

Do not make an incompatible change to an entry contract (task, observation
and action spaces, reward) under the same name. Make a new entry with a new
name, for example `pick-mug-v1` and then `pick-mug-v2`.

## Uses prefixes

An entry declares the paths that it uses in the `uses` field:

```json
"uses": ["shared/s1-meshes/", "objects/mug-*"]
```

`shared/s1-meshes/` is a directory prefix. `objects/mug-*` is a name prefix
in one directory. Each item must be a JSON string.

Each item is one of these:

- A **directory prefix**: a path that ends in `/`. It includes all files
  under that directory.
- A **name prefix**: a path whose last segment ends in one `*`. It includes
  all children of that directory whose names start with the text before the
  `*`.
- `/`: the full bundle. This is the default.

An empty list, `"uses": []`, means no files: only the manifest and the refs.

These forms are not permitted: `**`, a `*` that is not at the end, `?`, `[`,
an absolute path and `..`. For recursive or suffix patterns, change the
directory layout instead.

A manifest refers to files by path in the bundle, not by hash. When you change
one file, all entries whose `uses` include that file get a new effective hash
in the next version.

## Refs and the lock file

Inside one bundle, an entry refers to another entry of the same bundle
version as `#entry`, for example `"refs": ["#table"]`. One push changes all
entries of the bundle together.

Across bundles, an entry refers to another entry with a pinned reference in
`refs`:

```json
"refs": ["fortyfive/wuji-hands@3#wuji-right"]
```

You can write `@latest` while you author a manifest. `dl bundle push` resolves
each `@latest` to a version number before it stores the version. A stored
manifest always has pinned references.

To pin the entries that a program uses, write a **lock file**:

```bash
dl bundle lock fortyfive/astribot-s1@latest#s1-dual-wuji fortyfive/kitchen@4#pick-mug-v1
```

The command writes `dreamlake.lock`, a JSON file. For each reference, the
lock file records the reference, the normalized (displayed) version, the
effective hash of the entry and the root hash of the bundle version. Refer to
[Lock file](https://docs.dreamlake.ai/bundles/reference#lock-file) for the format. Commit the lock file
with your code.

## Delivery by prefix

The client does the tree shaking. When you pull one entry, the client gets
only:

- the entry manifest,
- the files under its `uses` prefixes,
- the same closure for each entry in its `refs`.

The client does not read file content to find dependencies.

```bash
# Get one entry and its closure
dl bundle pull fortyfive/astribot-s1@7#s1-dual-wuji -o ./s1

# Get the full bundle version
dl bundle pull fortyfive/astribot-s1@7 -o ./astribot-s1

# Get the full bundle version plus the refs of the entry
dl bundle pull fortyfive/astribot-s1@7#s1-dual-wuji --full -o ./astribot-s1

# Write only the manifests and the file index; get files on first use
dl bundle pull fortyfive/astribot-s1@7#s1-dual-wuji --lazy -o ./s1
```

With `--lazy`, `pull` writes only `bundle.json`, `entries/*.json` and
`.dreamlake/bundle-index.json` (path, hash and size of each file). Files load
on first use.

The client verifies each file that it puts on disk by its BLAKE3 hash. This
includes files from the local cache. The client downloads a damaged cache
file again.

Python applications can pass the pinned reference and destination to the installed CLI
with `subprocess.run(["dl", "bundle", "pull", ref, "-o", dest], check=True)`.

Because the client gets only the declared prefixes, a missing declaration
causes a "file not found" error at the first load. A missing declaration
cannot cause the program to read a wrong file without an error.

## Env-set generators

Large variation sets do not store each variation. An `env-set` entry declares
a generator:

```json
{
  "generator": {
    "count": 10000,
    "distribution": { "...": "the pose distribution" },
    "env": "pick-mug-v1",
    "objects": { "prefix": "objects/mug-*", "ref": "fortyfive/objects@3" },
    "seed": 0
  },
  "kind": "env-set",
  "title": "Pick a mug, 10 000 variations"
}
```

`env` is the env entry. `objects` selects objects: a `prefix`, and a `ref` when
the objects are in another bundle. `distribution` is the pose distribution.
The lock file records the pinned object bundle, so the selection is
reproducible.

The client makes variation `i` from the generator, the index and the seed.
The server does not store the variations.

To fix an evaluation set, freeze the selected variations: write them as an
`env-set` with an `envs` list and push a new bundle version.

## Check declarations

The server and the client do not validate `uses` declarations. Use tools and
a process to make them correct.

### `dl bundle check`

`check` materializes only the declared prefixes of an entry in a temporary
directory. Then it does a smoke load: it compiles the MJCF or opens the USD
stage when the libraries are available. It reports each missing file.

```bash
dl bundle check ./my-bundle#s1-dual-wuji
dl bundle check fortyfive/astribot-s1@7#s1-dual-wuji
```

To run your own smoke test in the materialized directory, put the command
after `--`:

```bash
dl bundle check ./my-bundle#pick-mug-v1 -- python smoke.py
```

### `dl bundle deps --suggest`

`deps --suggest` runs a command, records the files that the process opens
(with `strace` when it is available), and prints suggested `uses` prefixes.
It needs no hook in the simulator.

```bash
dl bundle deps --suggest ./my-bundle#pick-mug-v1 -- python smoke.py
```

The result is only a suggestion. Read it, edit the manifest, then run `check`
again.

### Too wide or too narrow

- A declaration that is too wide makes the effective hash change too
  frequently. Caches then become invalid more frequently than necessary.
- A declaration that is too narrow fails at `check` or at the first run.

The server marks entries with `"uses": ["/"]` as coarse. This is only a hint.

## Layout guidelines

Use this layout for a new bundle:

```text
my-bundle/
├── bundle.json
├── entries/
│   ├── s1-base.json
│   └── mug-0001.json
├── shared/                   files that many entries use
│   └── s1-meshes/
├── robots/s1-base/           one directory per entry
└── objects/
    ├── mug-0001/             objects/<category>-<id>/
    └── mug-0002/
```

1. Put the files of each entry in one directory.
2. Put files that many entries use in `shared/`.
3. Put objects in `objects/<category>-<id>/`. Then `objects/mug-*` selects
   all mugs.
4. When you are not sure, start with `"uses": ["/"]`. Make it narrower after
   `check` passes.

## CI rule: declared prefixes only

Run CI with the declared prefixes only. Do not run CI on a full pull. A full
pull hides a missing declaration, because all files are present.

```bash
dl bundle check ./my-bundle#pick-mug-v1 -- python -m pytest tests/smoke
```

## Push and inspect

```bash
dl bundle fmt ./my-bundle
dl bundle push ./my-bundle --message "Add mug-0002"
dl bundle push ./my-bundle --dry-run          # show effective hashes, upload nothing
dl bundle versions fortyfive/my-bundle
dl bundle entries fortyfive/my-bundle@7
dl bundle info fortyfive/my-bundle@7#mug-0002
dl bundle entry fortyfive/my-bundle#mug-0002 --versions
dl bundle search "red mug" --kind object
```

A push whose tree is equal to the latest version makes no version. It prints
`unchanged @N`.

Visibility, sharing, delete and restore operate as for
[scenes](https://docs.dreamlake.ai/scenes). The [CLI reference](https://cli.dreamlake.ai/bundles) gives
all commands and flags.

## Previews

An entry can have a thumbnail, gallery images (PNG, JPEG or WebP) and a
turntable video (MP4). A bundle can have a preview too.

- DreamLake keys an entry preview by the effective hash of the entry, and a
  bundle preview by the root hash of the bundle version.
- Previews are not part of the version tree or of a hash. Thus a new or a
  changed preview never makes a new version. All displayed versions of an
  entry with the same effective hash show the same preview.
- After a new version, `dl bundle push` renders a thumbnail for each changed
  entry that has a `model`, when a renderer is available. If no renderer is
  available, the push shows a note and continues. Use `--no-previews` to skip
  this step.
- Imports copy the thumbnails of libraries and scenes.

Add or change a preview later:

```bash
dl bundle preview fortyfive/kitchen#mug-red --render          # render the model
dl bundle preview fortyfive/kitchen#mug-red --file mug.png    # use an image as the thumbnail
dl bundle preview fortyfive/kitchen#mug-red --file side.webp --gallery --video turntable.mp4
dl bundle preview fortyfive/kitchen --file cover.png          # the bundle preview
```

## Browse in the app

| Page | Route |
|---|---|
| Bundle, latest version | `/:ns/bundles/:name` |
| Bundle version | `/:ns/bundles/:name/v/:v` |
| Entry, latest version | `/:ns/bundles/:name/entries/:entry` |
| Entry at a bundle version | `/:ns/bundles/:name/v/:v/entries/:entry` |

## Search in one bundle

**Availability:** This feature is not released on dreamlake.ai. It applies
only to an instance whose operator turned it on with the server setting
`BUNDLE_SEARCH_ENABLED=1`. On other instances the bundle page has no search
field and no **Search index** tab. `dl bundle search` and the search across
bundles do not change.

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

The index is pinned to one bundle version. A push does not update it. After a
push, the tab shows the indexed version and the latest version. Click
**Rebuild at @M** to index the latest version. The published index stays
searchable until the new one is published, and is preserved if a rebuild fails.

In v1 there is no LLM labeling service: **Generated labels** and **Show
previews to the labeling model** are off by default (`labels: false`,
`previewsToLabeler: false`) and LLM labeling is deferred to a future release.
The policy switches on the same tab control semantic vectors (`embeddings:
true` by default) and, when a labeling model is configured in a later release,
generated labels. The switches under **Models outside the domain** are off by
default, also for a public bundle. Each one permits one type of input (entry
text, previews, reader queries) to go to a model that the operator configured
as external.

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

**Availability:** not released on dreamlake.ai. The tool needs
[search in one bundle](#search-in-one-bundle), which the operator turns on
and an Owner or Admin enables for each bundle. No bundle is indexed by
default.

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

`dreamlake_bundle_get_entry` also returns `entryUrl` and `delivery`
(`{entryUrl, cli}`) for the pinned entry. `dreamlake_bundle_search` (the
keyword search across bundles) is unchanged.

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

## Use an entry in a scene stack

`dl scene compose` accepts a bundle entry as a layer source:

```json
{ "tag": "Merge", "src": "bundle:fortyfive/kitchen@4#kitchen-base" }
```

Refer to [Scene layers](https://docs.dreamlake.ai/scenes/layers) for the stack format.

## Next steps

    Manifest fields, the hashing algorithm and the REST API.

    Import libraries and scenes into bundles. What stays the same.

## Saved URLs

Save web and DreamLake addresses as [link files](https://docs.dreamlake.ai/links) in Project, Source,
and Bindr file lists. They use the ordinary file preview and actions.

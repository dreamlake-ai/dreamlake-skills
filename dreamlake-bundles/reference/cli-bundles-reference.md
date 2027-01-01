<!-- generated from https://cli.dreamlake.ai/bundles/reference.md at 0.226.0 b15fc661; do not edit -->

# Bundle CLI reference

Use the [environment asset guide](https://cli.dreamlake.ai/bundles) for the release cycle.
This page lists the available commands and their options.
`dlb <command>` is shorthand for `dl bundle <command>`.

A **bundle** is a versioned set of files with named **entries**. Each bundle
version `@N` is immutable, and the history is kept. Identify the bundle by
`namespace/bundle-slug`. Identify a specific entry with the fully qualified
`namespace/bundle-slug@version#entry-slug`, using a snapshot number or an
immutable release tag. Display titles can change independently of those
identifiers. Append `:backend` to the entry ref to select a named backend.
A bundle can carry the code and lockfile for a task you install and run locally.

```
fortyfive/astribot-s1@7
├── bundle.json             stored release metadata
├── entries/
│   ├── s1-base.json        robot
│   ├── s1-dual-wuji.json   robot = #s1-base + 2 x wuji-right
│   └── wuji-right.json     part
└── shared/s1-meshes/ ...   large files, stored once by hash
```

## Manifests

Use `bundles.json` as the handwritten manifest in a project checkout. It can
contain publisher fields such as `name`, `namespace`, and `entries`, consumer
fields such as `refs`, `targets`, and `directory`, or both.
`bundles.lock.json` records the resolved versions and hashes of project pins.

The entry name is the slug key in the inline `entries` map or the name of an
`entries/<name>.json` file without the extension. A slug has one definition.
Source manifests can have `//` and `/* */` comments. Trailing commas are invalid.

Existing publisher checkouts with `bundle.json` remain valid, including
checkouts with a separate consumer `bundles.json`. The published tree uses
`bundle.json` for stored release metadata so existing release readers can
open it. Project dependency configuration stays in the checkout.
To unify older files, see [Migrate a legacy manifest](cli-bundles-lifecycle.md#migrate-a-legacy-manifest).

For example, a scene project can publish a scene and consume the same pinned
arm entry in its local tools:

```json
{
  "name": "workcell",
  "namespace": "your-team",
  "sourceRepo": "https://github.com/your-team/workcell",
  "entries": {
    "bench": {
      "kind": "scene",
      "model": "scenes/bench.xml",
      "uses": ["scenes/"],
      "deps": {"your-team/robot@1#arm": {}}
    }
  },
  "refs": ["your-team/robot@1#arm"],
  "targets": {
    "your-team/robot@1#arm": {"directory": "your-team/robot/v1/arm", "required": []}
  }
}
```

The entry's `deps` declares what a release consumer needs to pull. The root
`refs` and `targets` describe where local project commands materialize pins.
Optional `sourceRepo` is an HTTP(S) source repository URL for release readers.
Publish a URL whose visibility is appropriate for the release audience.

```jsonc
// entries/mug-red.json
{
  "kind": "entity",
  "title": "Red mug",
  "uses": ["objects/mug-red/", "shared/materials/"],
  "model": "objects/mug-red/model.xml",
  "deps": {"#table": {}, "fortyfive/astribot-s1@7#s1-base": {}}
}
```

- `uses` lists the path prefixes that the entry needs. An item is `/` (the
  whole bundle, the default), a directory that ends with `/`, or a name prefix
  with one `*` at the end (`objects/mug-*`). `**`, `?`, `[`, absolute paths and
  `..` are not allowed. `uses: []` means no files (only the manifest and refs).
- On CLI versions with bundle README support, optional `readme` points to an
  entry's Markdown file. Use a portable path relative to the bundle root,
  ending in `.md` (case-insensitive). The file must exist inside the entry's
  declared `uses`, such as `docs/bench/` or `docs/bench/README.md*`. Publish
  and check reject an invalid declaration, including a bare filename in
  `uses`.
- `physical` records [physical properties](https://docs.dreamlake.ai/bundles/reference#physical-properties)
  for an entry. Use SI units such as `mass_kg`, `dimensions_m`, `area_m2`,
  `basis_weight_kg_m2` and `thickness_m`. List estimates by field name in
  `estimated` and explain their basis in `source`. The CLI validates the
  object when it reads your checkout for a push. `dl bundle entry` displays
  units and labels estimates. With `--json`, read `manifest.physical` for
  the published values.
- `deps` lists dependencies as keys. Use `#entry` in the same bundle and `ns/bundle@N#entry` for an external entry. Existing entries can still use the `refs` array. Use one dependency field per entry.
- A bundle can contain both a `sim` and a `policy` entry. Run `dl bundle list --kind policy` to find bundles containing policies. For a metadata-only listing, set `uses` to `[]` and keep the implementation outside the bundle. A full bundle pull includes files regardless of entry filters. See [Simulators and policies](https://docs.dreamlake.ai/bundles/reference#simulators-and-policies).
- An `env-set` has a `generator` or an `envs` list, not both.
  `generator.objects` can select objects of another bundle:
  `{"ref": "ns/objects@3", "prefix": "objects/mug-*"}`.

At push, each source manifest becomes its **stored form**: plain JSON without
comments, object keys sorted, 2-space indent, one final newline. A comment,
whitespace or key-order edit thus does not make a new entry version.

```bash cli-help="bundle fmt"
dl bundle fmt ./kitchen          # normalize whitespace; keeps comments and key order
dl bundle fmt ./kitchen --check  # report only; exit 1 when a manifest is not formatted
```

## Versions and entry versions

All hashes are BLAKE3-256, written `blake3:<hex>`. The **effective hash** of an entry covers its stored manifest, the hashes of
its `uses` prefixes and the effective hashes of its refs. The **displayed
version** of an entry is the bundle version where its effective hash last
changed. Example: an entry with versions `@5`, `@7` and `@9`; a ref to `@8`
normalizes to `@7`. Caches, lock files and evaluation results use the
effective hash.

## Project commands

See [Bundle lifecycle](cli-bundles-lifecycle.md) for init, add, locked sync, link and unlink, update, and local install.

### Generate a USD reference

From the project root, use a numeric entry pin already installed by
`dl bundle add` or `dl bundle sync --locked`. The consuming layer may be new.

```bash cli-help="bundle usd-ref"
dl bundle usd-ref 'your-team/dryers@1#front-load' --from rooms/laundry.usda
dl bundle usd-ref 'your-team/dryers@1#front-load' --from rooms/laundry.usda --release --json
```

The default output is a USDA asset token, including delimiters. Paste it after
`prepend references =`. With `--json`, use `assetPath` for OpenUSD APIs or
`usda` for USDA text. The command verifies the locked download and its USD
`model` locally. It leaves the layer and manifest unchanged. Linked checkouts,
tags and backend selectors are unsupported.

| Mode | Meaning of `--from` | Target |
| --- | --- | --- |
| Default | Layer relative to project root | Project installation, including custom directories |
| `--release` | Layer relative to the proposed release root | Dependency under `.dreamlake/refs/namespace/name@N/` after pull |

For a release, declare the same pin in the consuming entry's `deps` and check
the assembled entry. A path-only reference requires a usable default prim.
Regenerate the path after moving the layer or updating the pin.

## Build a Python wheel

```bash cli-help="bundle build"
dl bundle build ./authoring --output ./dist/payload
```

The command runs from the local project containing `pyproject.toml`. It
runs the optional `build.preBuild` argument array from that directory's
`bundles.json`, then runs `uv build --wheel` and copies the wheel to the
requested payload directory. Either step can stop the build. Use the hook to
generate authoring assets before packaging. Run the command on source you trust.

```json
{
  "build": {
    "preBuild": ["python3", "scripts/prepare_assets.py"]
  }
}
```

`dl bundle push`, `add`, and `sync` do not run the build hook. A declared
consumer installation runs separately through `dl bundle install`.

## Push

Since 0.198.0, push and dry run check each stored manifest before uploading
blobs. The maximum is **1,048,576 UTF-8 bytes per file** after conversion to
stored form. For a large root manifest, move each inline entry value to
`entries/<name>.json` and remove its inline key. For one oversized entry,
move large data into a payload file and include its prefix in `uses`.

```bash cli-help="bundle push"
dl bundle push ./kitchen -m "add a red mug"     # name: manifest "name", else the directory name
dl bundle push ./kitchen --name kitchen --namespace fortyfive
dl bundle push ./kitchen --release v1.0.0
dl bundle push ./kitchen --dry-run              # validate and show effective hashes; upload nothing
dl bundle push ./kitchen --no-previews          # do not render thumbnails
dl bundle push ./kitchen --exclude .git/ --exclude '**/*.blend'
dl bundle push ./dist/updates --namespace fortyfive --name kitchen --partial --base 4 --dry-run
```

With `--partial`, provide the definitions and files you want to update. The
CLI starts from the exact published snapshot given by `--base`, applies your
updates, and keeps the other files and entries. Use `--delete <path...>` to
remove exact payload files. A dry run shows added, modified, and deleted
paths. If an update would change the effective hash of an entry whose
definition you did not supply, include that entry to make the change
explicit. The parent must still be the latest snapshot when you publish.

- Only blobs that the server does not have are uploaded. The push sends each
  blob's size; the server answers a single PUT or an S3 multipart upload (for
  example above 5 GiB). A failed multipart upload keeps a local record of its
  finished parts (`~/.dreamlake/uploads/bundles/`), and the next push of the
  same directory sends only the missing parts.
- BLAKE3 hashes of files of 64 MiB or more are cached by path, size and
  modification time, so a re-run does not hash them again.
- The push names its parent version. When another push wins first, the push
  fails and nothing changes: pull the latest version, merge, and push again.
- A push whose stored tree equals the latest version makes no version and
  prints `unchanged @N`.
- The push warns, but continues, when a source manifest is not formatted
  (`dl bundle fmt`), or when the bundle has no manifest or entry definitions.
- Symbolic links are not allowed.
- The push is lossless. In CLI 0.143.3 and later, it pushes every file of the
  directory, also dot files, dot directories (`.thumbs/`, `.git/`) and paths
  under `node_modules/` or `__pycache__/`. The only default exclusion is
  `.dreamlake/` at the bundle root: the local index and cache that
  `dl bundle pull` writes. Earlier versions skipped dot paths and
  `node_modules/`.
- To leave out more, use `--exclude <pattern>` (repeatable). The patterns
  apply to the path in the bundle and use the same rules as the import
  patterns (see [Migrate libraries and scenes](#migrate-libraries-and-scenes)).
  `.git/` is not excluded by default: when the push includes `.git/`, it
  prints a warning; add `--exclude .git/` to leave it out.
- The push prints each excluded path: the count, then the first 20 paths and
  `… and N more`. With `--json`, the output has `excluded: {count, paths}`.
- After a new version, the push renders a thumbnail for each changed entry
  that has a `model`, when the Python asset tools are installed
  (`pip install "dreamlake[compose]"`, or set `DREAMLAKE_PYTHON`). Without
  them, the push prints a note and continues. Only MJCF models render today,
  whatever the entry's `kind`; an entry in another format is skipped with a
  note that names the format. `--no-previews` skips this.

`--release v1.0.0` binds the published snapshot to an immutable semantic release tag. Use a `v` prefix.

A full push, including a dry run, warns when the payload appears to include local build directories or a consumer lockfile, or contains a Python project without a wheel. Review the staged files before publishing. A pulled checkout published under a different bundle identity also prompts you to review redistribution terms and credit the upstream release. The warnings leave the file list and exit status unchanged.

## Rename a bundle

Every member of the namespace can rename a bundle. Use the current canonical name and a bare new name.

```bash cli-help="bundle rename"
dl bundle rename example/lab-tools workshop-tools --json
```

The command returns the updated bundle summary with `--json`. The bundle keeps
its ID, visibility, version history and release tags. The old name becomes a
read alias, so pins such as `example/lab-tools@1#vise` still resolve. Use
`example/workshop-tools` for future pushes.

An occupied name, including a reserved name or an active or pending alias,
returns HTTP 409 and leaves both bundles unchanged.

## Set who can open a bundle or an entry

```bash cli-help="bundle visibility"
dl bundle visibility example/piles
dl bundle visibility example/piles unlisted
dl bundle visibility 'example/piles#pile-1' public
dl bundle visibility example/piles unlisted --entry pile-2 pile-3
dl bundle visibility example/piles private --all-entries
```

| Setting | Who can open it |
|---|---|
| `public` | Anyone, and it appears in search |
| `unlisted` | Anyone who has the address |
| `private` | Members of the namespace |

Without a setting, the command shows the current ones. Settings apply to all
versions, and any member of the namespace can change them.

You can open single entries further than their bundle. The more open of the two settings
applies. For example, set one of 100 piles in a private bundle to `public`: that one opens,
and the other 99 stay private. To undo it, set the pile to the bundle's own value.

An entry cannot be hidden in an open bundle, so the command refuses `private` for an entry
of a public or unlisted one. Put secret entries in a private bundle. Opening a bundle opens
everything in it.

An open entry gives out every file in its `uses` list, also files that other entries use,
such as a towel that 100 piles share. Before it opens a private entry, the command shows
those files and asks. Older versions of the entry open too, so files that only they have are
listed separately. In a script, check the files first, then add `--yes`. Opening a whole
bundle does not ask.

An entry without a `uses` list cannot be opened on its own. `--all-entries` skips such
entries and names them.

If you remove an open entry and later push a new one with the same name, it is open from the
start. `dl bundle push` warns about that.

The command names entries that are still open only in older versions. Undo them the same way.

A limited API token does not get the settings of the entries. The command then shows `unknown`
instead of guessing.

In TypeScript, use `bundles(ns).setVisibility(name, { entryVisibility: { "pile-1": "public" } })`,
with at most 500 entries per call. `null` also removes a setting. It does not ask first:
`bundles(ns).entryFiles(name, { entries: ["pile-1"] })` returns the `files` that would open and
the `olderFiles` that only older versions have.

## Release snapshots

Push and test a numbered snapshot, then attach a semantic release tag to it.
The command takes an exact bundle ref with a snapshot number and uploads no files.

```bash cli-help="bundle release"
dl bundle release your-team/workcell@1 v1.0.0
dl bundle release your-team/workcell@2 v1.1.0 --parent v1.0.0
dl bundle release your-team/workcell@3 v1.0.1 --parent v1.0.0
```

`--parent` takes an existing semantic release of the same bundle at the same or
an earlier snapshot. Omit it for a release without a parent. After publication,
the tag keeps its snapshot and parent. Repeating the same command is safe.

```bash cli-help="bundle releases"
dl bundle releases your-team/workcell
dl bundle releases your-team/workcell --json
```

The list shows `tag`, `version` (the snapshot number), and `parentRelease`.
The example has two releases with parent `v1.0.0`. Snapshot `@3` still has
snapshot `@2` as its parent. Use `dl bundle versions your-team/workcell --json`
to view snapshot parents and root hashes.

Use the TypeScript API to publish a release or read its parent.

```typescript
import { createClient } from "@dreamlake/dreamlake-cli/api";

const client = createClient({
  remote: "https://api.dreamlake.ai",
  token: process.env.DREAMLAKE_API_KEY!,
});
const bundles = client.bundles("your-team");
await bundles.release("workcell", {
  tag: "v1.1.0",
  version: 2,
  parentRelease: "v1.0.0",
});
console.log((await bundles.get("workcell")).releases);
```

## Bundle README and thumbnail readiness

On CLI versions with bundle README support, place `README.md` at the root
of the staged payload. Use the exact filename. An optional entry README uses
the entry's `readme` field. Put images and videos referenced by an entry
README under its declared `uses` prefixes. For supported directives and
variables, see [Bundle READMEs](https://docs.dreamlake.ai/bundles/reference#bundle-readmes).

Push reports a missing root README as a warning. On a publish, it checks for
entry thumbnails and points out entries that need one. A dry run shows
preview guidance without uploading anything. Keep automatic previews enabled
for supported models, or attach a thumbnail from a file when the model
cannot be rendered automatically:

```bash
dl bundle preview 'your-team/workcell@4#bench' --file bench-thumbnail.webp
```

To make documentation and thumbnails a release gate, run the read-only
readiness check against the exact published snapshot or release tag:

```bash
dlb check 'your-team/workcell@4' --release-readiness
dl bundle check 'your-team/workcell@v1.0.0' --release-readiness --json
```

The command exits unsuccessfully if the root README is missing or empty,
an entry has no readable thumbnail, or the release cannot be verified.
Run the normal entry closure check separately to validate the model and
declared dependencies.

A README image or video is a file in the versioned payload. It does not set
the card thumbnail. Preview uploads follow the separate rules below.

## Previews

An entry can have a thumbnail, gallery images and a turntable video. A
bundle can have a preview too. Previews are keyed by the entry's effective
hash (a bundle preview by its root hash). They are not part of the version
tree or of any hash, so adding or replacing a preview never makes a version,
and every displayed version of an entry shows the same preview.

```bash cli-help="bundle preview"
dl bundle preview fortyfive/kitchen#mug-red --render          # render the model (Python asset tools)
dl bundle preview fortyfive/kitchen#mug-red --file mug.png    # PNG, JPEG or WebP as the thumbnail
dl bundle preview fortyfive/kitchen#mug-red --file side.webp --gallery --video turntable.mp4
dl bundle preview fortyfive/kitchen --file cover.png          # the bundle preview (root hash)
```

## Pull

```bash cli-help="bundle pull"
dl bundle pull fortyfive/kitchen#mug-red            # only the entry's closure
dl bundle pull fortyfive/kitchen@4#mug-red -o ./mug
dl bundle pull fortyfive/kitchen                    # the whole bundle version
dl bundle pull fortyfive/kitchen#mug-red --full     # the whole bundle, plus the entry's refs
dl bundle pull fortyfive/kitchen#mug-red --lazy     # manifests and the index only
```

A pull of an entry writes only its **closure**: the files under its `uses`
prefixes, its manifest, the stored release's `bundle.json`, and recursively
the closure of each ref. A ref into the same bundle version goes into the
same directory. A ref into another bundle, and the objects of a generator
in another bundle, go to
`.dreamlake/refs/<ns>/<bundle>@<version>/`.

Every pull writes `.dreamlake/bundle-index.json`: the ref, the root hash, the
effective hash, and for each part (bundle version and directory) the list of
files with `path`, `hash` (`blake3:<hex>`) and `size`.

With `--lazy`, the pull writes only `bundle.json`, `entries/*.json` and the
index. The other files are not on disk; a loader (for example the Python SDK)
fetches each file at its first use, by the index.

Every placed file is verified by its BLAKE3 hash, also files that come from
the cache (a damaged cache file is downloaded again). Downloads are kept in a shared cache
(`$XDG_CACHE_HOME/dreamlake/bundles/blobs/blake3/`, else
`~/.cache/dreamlake/bundles/blobs/blake3/`; set `DREAMLAKE_BUNDLE_CACHE` to change
it). The Python SDK uses the same cache.

## Read

```bash cli-help="bundle info"
dl bundle info fortyfive/kitchen             # the bundle and its entries at the latest version
dl bundle info fortyfive/kitchen@4#mug-red   # one entry: effective hash, uses, refs
```

```bash cli-help="bundle versions"
dl bundle versions fortyfive/kitchen
```

```bash cli-help="bundle entries"
dl bundle entries fortyfive/kitchen@4 --kind entity
```

```bash cli-help="bundle entry"
dl bundle entry fortyfive/kitchen#mug-red              # same as info for one entry
dl bundle entry fortyfive/kitchen#mug-red --versions   # versions where the effective hash changed
```

`dl bundle entry` prints the entry's Memo and Chat directives: `directive`
(`:bundle[ns/bundle@N#entry]`, pinned to the displayed version) and, for an
entry with a `model`, `viewerDirective` (`:viewer[ns/bundle@N#entry]`, its live
3D Preview). With `--json` both are fields of the output. See
[`dl viewer`](https://cli.dreamlake.ai/layout#3d-preview-panels) to open the Preview panel.

```bash cli-help="bundle search"
dl bundle search "small arm"
dl bundle search --robots "arm"
dl bundle search --scenes "workcell"
dl bundle search "red mug" --bundle 'your-team/kitchen@4' --entities --json
```

```bash cli-help="bundle browse"
dl bundle browse
dl bundle browse --robots arm
dl bundle browse "red mug" --bundle 'your-team/kitchen@4' --entities
```

Use `dl bundle info <package>` to inspect a known bundle. Search matches
keywords and shows each entry’s ref, kind, and summary. Choose one filter
with `--kind` or a shortcut such as `--robots`, `--scenes`, or `--tasks`.
In an interactive terminal, `browse` shows the same matches and prints the
selected ref.

CLI 0.168.0 adds `--bundle namespace/name` to query a Bundle's published asset index.
Append `@N` to require a specific numeric snapshot. If the index is missing or
serves a different snapshot, the command exits with an error. Use
`--namespace` for catalog search, or `--bundle` for the indexed search.

The text results and picker give the ref at the indexed snapshot. With
`--json`, read `hits[].indexedRef` for `dl bundle pull` or `dl bundle add`,
and compare `indexed.version` with `latestVersion` if the index is behind.
To continue a JSON result, pass its `nextCursor` to `--cursor` with the same
query, bundle, kind and mode. Use `--mode keyword-native` for authored text
only. The default mode searches keywords and meaning.

See [Find and share bundle assets](https://docs.dreamlake.ai/bundles/find-assets)
to enable an index. The same indexed search is available in the
[TypeScript API](https://cli.dreamlake.ai/dev/typescript-api#bundle-asset-search).

```bash cli-help="bundle list"
dl bundle list --namespace fortyfive
```

`dl bundle cat` prints one manifest. For a remote ref it prints the stored
form. It also accepts a local `<dir>#<entry>`, a bundle directory (its
`bundles.json` or legacy `bundle.json`) or a manifest file, and prints the source as written;
`--strip-comments` prints plain JSON for tools such as `jq`.

```bash cli-help="bundle cat"
dl bundle cat fortyfive/kitchen@4#mug-red | jq .uses
dl bundle cat ./kitchen#mug-red --strip-comments | jq .refs
```

## Lock

```bash cli-help="bundle lock"
dl bundle lock fortyfive/astribot-s1@latest#s1-dual-wuji fortyfive/flexiv@3#rizon4s-claw
dl bundle lock --input refs.json                 # {"refs": ["ns/bundle@latest#entry", ...]}
dl bundle lock fortyfive/kitchen#mug-red --file eval/dreamlake.lock
```

`dreamlake.lock` is plain JSON in the stored form:

```json
{
  "bundles": [
    {
      "bundle": "fortyfive/astribot-s1",
      "effectiveHash": "blake3:…",
      "entry": "s1-dual-wuji",
      "ref": "fortyfive/astribot-s1@latest#s1-dual-wuji",
      "resolved": "fortyfive/astribot-s1@9#s1-dual-wuji",
      "rootHash": "blake3:…",
      "version": 9
    }
  ],
  "schema": "dreamlake.lock/v1"
}
```

- `ref` is the text that you gave; `resolved` and `version` use the displayed
  version of the entry.
- `rootHash` is the root hash of the bundle version that the lock read.
- A row has `objects` (`bundle`, `version`, `prefix`, `rootHash`) when the
  entry, or an entry it refers to, is an env-set whose generator selects
  objects of another bundle.
- A new lock keeps the rows of other refs, and replaces a row with the same
  `ref` or the same bundle and entry.

## Check declarations

The server and the client do not validate `uses`. A missing declaration gives
a "file not found" error at the first load. Use `check` and `deps --suggest`
to find such errors before CI does.

```bash cli-help="bundle check"
dl bundle check ./kitchen#mug-red
dl bundle check ./dryers#front-load --strict-usd --json
dl bundle check fortyfive/kitchen@4#mug-red
dl bundle check fortyfive/kitchen@4 --release-readiness
dl bundle check ./kitchen#pick-mug -- python -c "import mujoco, os; mujoco.MjModel.from_xml_path(os.environ['DREAMLAKE_BUNDLE_MODEL'])"
```

`check` copies only the declared closure into a temporary directory, then:

1. scans the model (MJCF `file=` with `meshdir`, `texturedir` and includes;
   URDF `filename=`) and reports each file that is not in the closure:
   **undeclared** when the bundle has it (add a `uses` prefix), **missing**
   when the bundle does not have it;
2. compiles an MJCF or URDF model with MuJoCo, or opens a USD stage, when the
   Python package is available (else the step shows `skip`);
3. warns when a `uses` prefix matches no file. Local checks also suggest the standard layout when the checkout uses separate entry files, legacy `refs`, or a Python package outside the usual `src/` layout. These suggestions are advisory;
4. runs the smoke command after `--` in the temporary directory, with
   `DREAMLAKE_BUNDLE_DIR` and `DREAMLAKE_BUNDLE_MODEL` set. Its exit code counts.

For a USD model, `--strict-usd` requires Python with OpenUSD (`pxr`).
Set `DREAMLAKE_PYTHON` to its executable or put `python3` on PATH. Python
runs in isolated mode, so install the module in the chosen environment.
The check loads payloads, scans dependencies and fails on missing files,
paths outside the declared files, composition errors or an unavailable loader.
A shader supplied by a simulator can fail this portability check. Verify
material bindings, variant selections and physics separately. Run
`--release-readiness` in a separate command.

```bash cli-help="bundle deps"
dl bundle deps --suggest ./kitchen#pick-mug -- python run_smoke.py
```

`deps --suggest` copies the whole bundle into a temporary directory, runs the
command under `strace -f`, and prints the `uses` prefixes that cover the files
the run opened. The result is a suggestion: confirm it with `check`. `strace`
is necessary (Linux); without it the command stops with a message.

## Compose with bundle entries

`dl scene compose` accepts bundle entries as layer sources:

```json
{"tag": "Merge", "src": "bundle:fortyfive/kitchen@4#table"}
```

The CLI pulls the entry closure into `~/.dreamlake/cache/bundles/<effective
hash>/`, gives the entry's `model` file to the compose engine, and writes the
pin `bundle:ns/bundle@W#entry` (W = displayed version). The entry must have a
`model`. A layer `src` cannot select a backend (`#entry:backend`); name the
backend's own entry. The compose engine must accept `bundle:` pins: see
[Compose a layered scene](https://cli.dreamlake.ai/scenes#compose-a-layered-scene) for the SDK version.

## Migrate libraries and scenes

Libraries and scenes keep working. The import commands copy their content into
bundles; the source stays unchanged. Use the migration map
(`migration/map.yml` of the bundle corpus) for target names, entry names,
kinds and `uses`.

```bash cli-help="bundle import-library"
dl bundle import-library fortyfive/flexiv
dl bundle import-library fortyfive/flexiv --map migration/map.yml --dry-run
dl bundle import-library --batch 1 --map migration/map.yml   # every library of batch 1
dl bundle import-library fortyfive/flexiv --exclude raw/ --exclude '**/*.blend'
```

Imports are **lossless**. In CLI 0.143.2 and later, the bundle gets every file
of the library or scene, also dot files and dot directories (`.thumbs/`,
`.metadata/`, `.simready/`, `.gitattributes`) and paths under `node_modules/`
or `__pycache__/`.

- The only default exclusion is the platform-generated files of a library:
  `.dreamlake/` at the library root (the manifest, the sidecar and the
  generated thumbnails) and the legacy root files `assets.json`,
  `assets.vectors.json` and `assets.vectors.f32`. A scene has no default
  exclusion.
- To exclude more, use `--exclude <pattern>` (repeatable) or `exclude:` (a
  pattern or a list) on the map row of the library or scene. The command uses
  the patterns of both.
- A pattern applies to the path in the source: the library path, or the scene
  path before the `<entry>/` directory. A pattern without `*` or `?` is a
  path prefix that stops at a `/`: `raw` excludes `raw` and `raw/…`, but not
  `raw2/…`. A pattern that ends with `/` excludes only a directory. A pattern
  with `*` or `?` is a glob: `**` matches all characters, also `/`; `*`
  matches all characters except `/`; `?` matches one character except `/`.
  A glob excludes a path when it matches the full path or one of its parent
  directories, so `**/.thumbs` excludes all `.thumbs/` directories.
- The import prints each excluded path: the count, then the first 20 paths
  and `… and N more`. The per-item status line shows `N excluded`.
- The server-side import uses the same rule, so a client import and a server
  import of the same source make the same root hash. The test vectors of the
  rule are in `src/bundles/__fixtures__/exclude-vectors.json`.
- `dl bundle push` uses the same rule (CLI 0.143.3 and later), so a layout
  that you keep with `--out` and push again, or a bundle that you pull, change
  and push, keeps its dot paths.

Imports are **shadow imports** by default: the bundle gets the content and a
record of its source (`importedFrom`, the scene-version → bundle-version
map), but the old library or scene is not changed and stays writable. When
the bundle is ready, cut the sources over:

```bash cli-help="bundle cutover"
dl bundle cutover fortyfive/flexiv                     # every source of the bundle
dl bundle cutover fortyfive/scenes --source scene:fortyfive/kitchen
dl bundle cutover fortyfive/flexiv --undo              # the old items are writable again
```

After a cutover, the old item's write commands answer "migrated to bundle",
and the old names (`old_name` in `bundle.json`) resolve to the bundle. The
command prints the sources that are cut over, the sources that are still
shadow imports, and the old names. `--no-shadow` on an import runs the same
cutover for that source right after the import. Only a source in the
namespace of the bundle can be cut over; a source in another namespace stays
a shadow import.

Read the old library or scene from another server with `--source-remote`
and `--source-token`, or `--source-profile <name>` (a saved login, see
`dl auth profiles`); the bundle goes to `--remote`/`--token`. By default both
are the same server.

```bash
dl bundle import-library --batch 1 --map migration/map.yml \
  --source-profile ge --remote http://localhost:3999 --token "$DEV_TOKEN"
```

```bash cli-help="bundle import-scene"
dl bundle import-scene fortyfive/kitchen --to fortyfive/scenes#kitchen
dl bundle import-scene --batch 1 --map migration/map.yml
```

- `import-library` keeps the library paths. Each asset becomes one entry that
  uses its own directory, with the asset's entry file as `model`. For releases
  `<id>--v<N>`, the latest release gets the entry `<id>`; earlier releases keep
  `<id>--v<N>`. Asset kinds map to entry kinds (arm, humanoid, … → `robot`;
  end_effector → `part`; scene types → `scene`; robot-env → `env`).
- `import-scene` replays every scene version, in order, as a bundle version.
  The scene goes into the directory `<entry>/`. The command writes the
  scene-version → bundle-version map to `dreamlake.import.json` (`--record`).
- Each entry records its source in `importedFrom`, and each version message
  starts with `import library ns/lib@r<revision>` or `import scene ns/scene@N`.
  A second run skips what is already imported, so you can run a batch again
  after a failure. A batch prints one report line per item.
- Imports copy the existing thumbnails: a library asset thumbnail becomes the
  preview of its entry; a scene thumbnail becomes the preview of the entry as
  of the scene version it shows (else the latest). Imports do not render.
- The import starts from the latest version of the target bundle, so a bundle
  that merges several sources keeps the other entries. A target with a new
  name records the old name as `old_name` in `bundle.json`.
- In CLI 0.143.1 and later, map entry fields override the defaults only when they are not null
  (`kind: null` keeps the default kind). When a scene version does not
  contain the map's `model`, that version uses its own entry file and the
  command prints a warning. A local ref (`#entry`) to an entry that the
  bundle does not have at that version is removed with a warning.
- `import-library` reads the target from the map row's `target_bundle` (or
  `name`), else `--to`, else the library name. It does not read a `targets`
  list; it prints a warning when the row has one, so pass `--to`.

`dl env` is a deprecated alias of `dl scene`; it still works and prints a
warning.

## Saved URLs

Use [Links](https://cli.dreamlake.ai/links) to save web and DreamLake URLs as ordinary files in Projects, Sources, and Bindrs. The guide
covers list, add, read, update and remove commands, immutable resource IDs,
creation recovery, version conflicts, and the TypeScript API.

## Pull an entry with independent visibility

Use `dl bundle pull 'example/cell@1#robot'` to fetch a public or unlisted
entry, even when the bundle is private. Public entries appear in search.
Anyone who knows an unlisted address can open it. Each dependency needs
its own permission. Outside the namespace you get the files that the entry
lists in `uses` and its manifest, and you can't use `--full`.

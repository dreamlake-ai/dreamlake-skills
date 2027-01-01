<!-- generated from https://docs.dreamlake.ai/bundles/reference.md at 0.1.467 bf912a57c; do not edit -->

# Bundles Reference

Use this reference to write a [Bundle](docs-bundles.md) manifest, check how a
version is hashed or call the REST API.

Use DreamLake CLI 0.157.0 or later for the project workflow and backend selectors.
On CLI versions that support the bundle shortcut, `dlb <command>` is
equivalent to `dl bundle <command>`.

## Layout of a bundle version

```text
<other paths>            files, for example shared/ and objects/<category>-<id>/
entries/<name>.json      one manifest for each entry
bundle.json              stored bundle metadata and inline entries
```

The entry name is the file name without `.json`.

## Manifest format

A manifest has two forms.

**Source form.** The files in your local directory or code repository. A
source manifest is JSON with comments, like `tsconfig.json`:

- `//` line comments and `/* */` block comments are permitted.
- Trailing commas are not permitted.
- All other syntax is strict JSON.
- The file extension is `.json`.
- DreamLake does not accept YAML manifests.

**Stored form.** What a bundle version stores, what `pull` delivers and what
lock files refer to. The stored form is plain JSON without comments:

```js
JSON.stringify(sortKeys(parsedValue), null, 2) + "\n"
```

`sortKeys` sorts the keys of each object, recursively, in the JavaScript
default order (`Object.keys(o).sort()`, by UTF-16 code units). Arrays keep
their order: the order of `uses` is part of the hash, and the order of `ops`
has a meaning. The encoding is UTF-8 with LF line endings. Numbers use the
shortest JavaScript form (`1.0` becomes `1`).

`dl bundle push` parses each source manifest (with `jsonc-parser`, no
trailing commas) and writes the stored form before upload. The server accepts
only the stored form. It parses the manifest with strict `JSON.parse`, sorts
the keys, serializes it again with the same rule and compares the bytes. If the bytes
are not equal, it returns 400 `{error: "manifest not in stored form", path}`.
The server does not parse comments.

Each stored manifest has a **1 MiB (1,048,576 byte)** limit. This applies to
the entire `bundle.json` including inline entries, and separately to each
`entries/<name>.json`. The limit applies after conversion to stored UTF-8.
If registration fails after uploading a large catalog, move individual entry
objects into separate files, remove their inline definitions and keep the root
metadata. Each file contains the entry object itself. Preserve filenames and
dependency slugs. Formatting alone cannot reduce the stored size.

Tools for source manifests:

- `dl bundle fmt <dir>` normalizes whitespace (2-space indent, LF, one final
  newline). It keeps comments and key order. It does not sort keys. It does
  not change the stored form.
- `dl bundle cat <dir#entry> --strip-comments` prints a local source
  manifest as plain JSON, for tools such as `jq`.
- `dreamlake.bundles.jsonc` (Python SDK) removes comments to read local
  source manifests, for example for `check` on a directory. Publish only
  with the CLI.

## Project manifest and stored metadata

In a project checkout, use `bundles.json` for authoring settings, project
dependency pins, or both. Use `entries` for the assets you publish. Top-level
`refs` and `targets` declare which published entries the project consumes
and where to materialize them. Optional `directory` selects the local
download root. The generated `bundles.lock.json` records the dependency
resolutions and hashes. See the [CLI lifecycle guide](https://cli.dreamlake.ai/bundles/lifecycle)
for compatibility and migration.

Published versions continue to store publisher metadata as `bundle.json`.
Project dependency settings are local to the checkout. Legacy authoring
checkouts can still use the singular filename.

| Field | Type | Meaning |
|---|---|---|
| `title` | string | Display title of the bundle. |
| `description` | string | Description of the bundle. |
| `sourceRepo` | string | Optional HTTP(S) URL of the source repository. Readers of the bundle can see the link. Use a URL without credentials. |
| `sourceCommit` | string | Full 40- or 64-character hexadecimal Git commit ID used to build this snapshot. Requires `sourceRepo`. |
| `sourceTag` | string | Optional Git tag identifying `sourceCommit` at publication. Requires `sourceCommit`. [Record the build](docs-bundles-cookbook.md#what-did-we-author-and-what-did-we-export) |
| `tags` | string[] | Search tags. |
| `license` | string | Default license identifier for entries in this Bundle. [Include the license files](docs-bundles-cookbook.md#share-license-files). |
| `attribution` | string | Attribution text. |
| `entries` | object | Inline entry definitions by slug. Use this map to point backend entries to Python files. |
| `name` | string | Optional bundle name for `dl bundle push`. Default: the directory name. |
| `old_name` | string | Written by an import that gives the bundle a new name. References to the old name continue to resolve. |

## Entry manifest

Declare an entry in the `entries` map of the root manifest or as `entries/<name>.json`. Use one definition per slug. Use the inline map for authored entries and for generators that write a complete catalog. Split entries into files when they are generated or reviewed independently. Use inline definitions for Python backends.

### Common fields

| Field | Type | Meaning |
|---|---|---|
| `kind` | string, required | `robot`, `part`, `entity`, `scene`, `env`, `env-set`, `sensor`, `task`, `sim`, `backend`, `physics`, `render`, `solver`, or `policy`. Use `policy` for a component that chooses actions from observations. The kind alone grants no execution rights and does not protect files included in a public bundle. |
| `title` | string | Display title. |
| `derivedFrom` | string | Canonical source in this snapshot, such as `#arm`. Omit it on the source. It does not add files to a pull. [Group exports](docs-bundles-publish.md#group-exports-with-their-source) |
| `description` | string | Description. Search reads it. |
| `tags` | string[] | Search tags. |
| `license` | string | License identifier for this entry. Overrides the Bundle default for this entry only. |
| `attribution` | string | Attribution text. |
| `uses` | string[] | Path prefixes that the entry uses. Default `["/"]`. `[]` means no files. Refer to [Uses grammar](#uses-grammar). |
| `deps` | object | Dependencies keyed by entry ref. Use `#entry` in the same bundle and `ns/bundle@N#entry` for an external entry. |
| `refs` | string[] | Legacy dependency field. Existing entries can use this form. Declare only one of `deps` or `refs`. |
| `model` | string | Bundle-relative path to the entry file, such as a USD root layer, MJCF model or URDF model. |
| `readme` | string | Optional bundle-root-relative Markdown path in the entry's declared `uses`. See [Bundle READMEs](#bundle-readmes). |
| `ops` | object[] | Composition operations: `Merge`, `Attach`, `Update`, `Remove`, `Replace`, `Vary`. |
| `importedFrom` | object | Written by the import commands: the source library asset or scene version. |
| `physical` | object | [Physical properties](#physical-properties) of this entry, including estimates and their source. |

An export names one source in the same bundle version. The source must exist
and must have no `derivedFrom` of its own. Point each export directly to the
source, even if you convert through an intermediate format.

The entry summary and detail endpoints return `derivedFrom` when present.
Changing the pointer changes the export manifest. Editing the source alone
leaves an independent export’s effective hash unchanged. Use `deps` when
the export needs source files at runtime. Rebuild exports when you change
their inputs.

### Simulators and policies

A bundle can contain several entry kinds. Use `robot` for the robot, including inverse kinematics and low-level control. Use `sim` for a simulator and `physics` for its dynamics and numerical solvers. Use `policy` for the component that selects actions and `task` for the scenario and goals. Give components separate bundles when they need independent versions or different access permissions.

This towel-loading catalog describes a simulator and a policy that depends on it. Neither entry selects files.

```json
{
  "entries": {
    "workcell": { "kind": "sim", "uses": [] },
    "expert": { "kind": "policy", "uses": [], "deps": { "#workcell": {} } }
  }
}
```

`uses` controls which files an entry pull includes. Anyone with access to the whole bundle can still pull all its files. Keep private weights, source code and service credentials outside public bundles. Listing a policy does not start a service or authorize a caller to run it.

### Bundle and entry visibility

| Setting | Who can read it |
|---|---|
| `public` | Anyone, and it appears in search |
| `unlisted` | Anyone who has the address, or guesses it |
| `private` | Members of the namespace |

You can open single entries of a bundle further than the bundle itself. **The more open of the two settings applies:**

| | Entry not set | Entry set to `unlisted` | Entry set to `public` |
|---|---|---|---|
| **Private bundle** | members only | by address | in search |
| **Unlisted bundle** | by address | by address | in search |
| **Public bundle** | in search | in search | in search |

For example, keep a robot bundle private. Set the robot model to `public`, set a calibration entry to `unlisted` for a collaborator, and leave the policy alone: only members can read it.

An entry cannot be less open than its bundle, because the bundle already gives out all of its files. Put anything secret in a private bundle. When you make a private bundle public or unlisted, everything in it opens, in every version.

In the app, open the bundle's **Share** menu and choose an entry under **Entry access**. Before a private entry opens, the app and the command show the files that open with it, and ask. In a script, `--yes` answers the question; Python, TypeScript and direct requests do not ask.

```bash
dl bundle visibility 'example/taku#robot' public
dl bundle visibility 'example/taku#robot' private
```

```python
client.bundles.set_entry_visibility("example", "taku", {"robot": "public"})
```

```ts
await api.bundles("example").setVisibility("taku", { entryVisibility: { robot: "public" } })
```

These clients use the same request, with at most 500 entries:

```http
PATCH /namespaces/example/bundles/taku
Content-Type: application/json

{
  "entryVisibility": {
    "robot": "public",
    "calibration": "unlisted"
  }
}
```

To undo it, set the entry to the bundle's own value, or to `null`. Only members of the namespace can change these settings. Members also see them as `entryVisibility` in the bundle detail.

**An open entry gives out every file that it lists in `uses`**, also files that other entries use. Older versions of the entry open too, with the files that they list. So check both lists before you open an entry. The Share menu and `dl bundle visibility` show them and ask first. In your own code, ask for them like this:

```python
opens = client.bundles.entry_files("example", "taku", ["robot"])
print(opens.files, opens.older_files)
```

```ts
await api.bundles("example").entryFiles("taku", { entries: ["robot"] })
```

```http
POST /namespaces/example/bundles/taku/entry-files
Content-Type: application/json

{ "entries": ["robot"] }
```

The request changes nothing. `files` are in the latest version, and `olderFiles` are only in older versions. Without `entries`, it covers every entry that is still private and lists files. Each list stops at 20,000 files; then `truncated` is `true`.

An open entry does not give out `bundle.json`, the manifests of other entries, or entries that it references: open those too if a reader needs them. Its own manifest and previews are visible, and so are the names of its bundle and references.

A setting belongs to an entry name and applies to every version with that name. If you rename an open entry, the new name starts without a setting. The old name still opens the old versions until you set it back. If you remove an open entry and later push a new entry with the same name, the new one is open from the start. The push names such entries in `alreadyOpen`, and `dl bundle push` warns about them.

Someone who may read only the entry names it in each request: `GET /namespaces/example/bundles/taku/entries/robot`, `GET /namespaces/example/bundles/taku/versions/1/tree?entry=robot` and `POST /namespaces/example/bundles/taku/versions/1/presign?entry=robot`. The first answer has `entryScoped: true` for such a reader. This is how DreamLake answers them:

| Error | Meaning |
|---|---|
| `entry_less_open_than_bundle` | The bundle is already more open than the value you chose. Make the bundle private first, then open the entries that others may read. |
| `entry_lists_no_files` | The entries that the message names have no `uses` list, so others would get none of their files. Nothing changed. Add `uses` and push a new version, or open the whole bundle. |
| `unknown_entry` | The latest version has no entry with this name. |
| `bundle_changed` | Someone changed the bundle at the same time. Read it and try again. |

A guest link still opens the whole bundle to people who have the link. Existing signed URLs can work until expiry. Visibility controls future requests and cannot recall copies already downloaded.

### Physical properties

Add `physical` to the entry that owns the measurements. For example, a
flat towel with a surface area of 0.28 m² and an assumed fabric weight of
500 g/m² has an estimated dry mass of 0.14 kg.

```json
{
  "kind": "entity",
  "physical": {
    "dimensions_m": [0.7, 0.4, 0],
    "up_axis": "Z",
    "rigid_body_count": 0,
    "area_m2": 0.28,
    "basis_weight_kg_m2": 0.5,
    "mass_kg": 0.14,
    "thickness_m": 0.003,
    "material": "cotton terry",
    "estimated": ["basis_weight_kg_m2", "mass_kg", "thickness_m"],
    "source": "Area from the flat mesh. Assumed 500 g/m² and 3 mm thickness. Dry mass is area times fabric weight."
  }
}
```

Omit unknown properties. If present, `physical` must contain at least one
of these fields.

| Field | Value |
|---|---|
| `dimensions_m` | Three nonnegative bounding extents along X, Y and Z in metres. A flat mesh can have zero extent along one axis. |
| `up_axis` | `X`, `Y` or `Z`. |
| `rigid_body_count` | Nonnegative integer. |
| `mass_kg`, `area_m2`, `basis_weight_kg_m2`, `thickness_m` | Positive numbers in kg, m², kg/m² and m, respectively. Use material surface area for cloth. |
| `material` | Material description, 1–256 characters. |
| `estimated` | List each estimated field once. Use any of the four positive numeric fields, `dimensions_m` or `material`. An absent flag does not verify a measurement. |
| `source` | Provenance, measurement method or assumptions, 1–2048 characters. |
| `extents` and `meters_per_unit`, `mass` and `kilograms_per_unit` | Alternative dimensions and mass in authored units. Supply a positive scale for each unit. |

Bundle and version details return `entries[].physical`. Entry detail returns
`physical` and the original `manifest.physical`. Both report authored values.
These fields need no search index. [Search evidence](docs-bundles-find-assets.md#find-simulation-assets)
can also use USD metadata and converts supported quantities to SI units.

### Kind fields

| Kind | Field | Meaning |
|---|---|---|
| `robot` | `slots` | Named attachment points for parts. |
| `part` | `mount` | How the part attaches to a robot slot. |
| `env` | `rate_hz` | Control rate in Hz. |
| `env` | `modes` | Operation modes of the env. |
| `env` | `describe` | Description of the task and of its spaces. |
| `env` | `reset` | Reset specification. |
| `env` | `limits` | Time limits, in seconds. |
| `env` | `code` | Env code: `runnable://ns/name@hash` or `git+url@commit`. Register code that DreamLake runs separately from the bundle. |
| `env` | `pair` | The paired entry (for example the real or the simulated counterpart). |
| `env-set` | `generator` | `{env, objects, distribution, count, seed}`: `env` is the env entry; `objects` is `{prefix, ref?}`, an object prefix and, for objects of another bundle, a bundle ref (`ns/bundle@N`); `distribution` is the variation distribution. An env-set has `generator` or `envs`, not both. |
| `env-set` | `envs` | A list of fixed envs. Use it to freeze an evaluation set. |

The server checks the manifest and its declarations. It does not open a
USD stage to validate the authored asset paths during manifest validation.

### USD paths and dependencies

| Field or path | What resolves it |
|---|---|
| `manifest.model` | The consumer joins this path to the entry checkout directory. |
| `uses` | The CLI selects files within this snapshot. Include shared layers and textures outside the model directory. |
| `deps` or legacy `refs` | The CLI follows the resolved entry dependencies recursively. Entries in the same snapshot share a tree. External snapshots go under `.dreamlake/refs/<namespace>/<bundle>@<version>/` in an entry pull. |
| USD references, payloads, sublayers and texture paths | The USD resolver interprets the paths authored in each layer. A relative path such as `./materials.usda` starts beside the layer that contains it. |

Declaring a dependency downloads its files. It leaves the USD layers
unchanged. For example, if `scenes/bench.usda` references an external arm
at `robots/arm.usda` in `lab/arms@4`, the relative path from that scene is
`../.dreamlake/refs/lab/arms@4/robots/arm.usda`. Moving the scene or
changing the pin can require a corresponding path change. A scene can
also reference a local export of the arm. In that case the export stays
the same until someone regenerates it.

When writing USDA by hand, enclose an asset path containing `@` in triple
delimiters, as in `@@@../.dreamlake/refs/lab/arms@4/robots/arm.usda@@@`.
See the [USD Asset Reuse Cookbook](docs-bundles-cookbook.md) for a tested release
layout and a separate project checkout.

**Project path calculation.** From the project root, join the project
`directory` (default `bundles/`), `targets[pin].directory` and the entry's
`model`. Make that file relative to the directory of the layer containing
the reference. Use forward slashes. In OpenUSD APIs pass the plain asset
path without USDA delimiters. A path-only reference selects the asset's
`defaultPrim`. Set a prim path explicitly when the asset requires it.

| Goal | USD mechanism |
| --- | --- |
| Compose an external asset while retaining its source | [Reference](https://openusd.org/release/api/class_usd_references.html) and local overrides |
| Load detail selectively | Payload. Include the files in the declared dependencies even when unloaded. |
| Share deliberate group edits | [Inherits](https://openusd.org/release/api/class_usd_inherits.html) from a class. Keep unique cloth points on each state. |
| Keep weaker defaults for a derived model | Specializes |
| Layer edits at the same prim paths | Sublayers, ordered by strength |
| Select compatible configurations | Variant sets, with the chosen variant recorded by the task |
| Share identical subtrees in memory | [Scenegraph instancing](https://openusd.org/release/api/_usd__page__scenegraph_instancing.html). Avoid instance proxies when editing children. |

**Generate and validate a reference.** With [CLI 0.200.0](https://cli.dreamlake.ai/bundles/reference/)
or later, run these commands from the project root after installing the
numeric pin in the [Cookbook](docs-bundles-cookbook.md#use-the-dryer).

```bash
ref='your-team/dryers@1#front-load'
dl bundle usd-ref "$ref" --from rooms/laundry.usda
dl bundle usd-ref "$ref" --from rooms/laundry.usda --release --json
dl bundle check "$ref" --strict-usd --json
```

The first command prints a USDA token for the installed model. For
`--release`, supply the path the consuming layer will have relative to
the release root. Use `assetPath` in code and `usda` in text. Declare the
pin in `deps` separately. Push and dry run also check stored manifest
sizes before upload.

Strict checking runs Python in isolated mode and requires OpenUSD
installed in that environment. Set `DREAMLAKE_PYTHON` to the interpreter if needed. It loads
payloads and fails on missing dependencies, paths outside the declared
files and composition errors. A runtime-only shader may need a separate
simulator check. A valid binding, plausible mass or stable reset still
needs its own test.

For USD, the default `dl bundle check` opens and traverses the stage when its Python
interpreter can import `pxr`. Check `smokeLoad.status` in the JSON result.
A skipped load can still pass, and a stage can open with unresolved assets.
The following example compares the smoke test with OpenUSD's dependency
scan. Use an empty destination and a Python environment with `usd-core`.

```bash
ref='fortyfive/wuji@1#hand1-right-usd-5c4dfa1'
dl bundle check "$ref" --json
dl bundle pull "$ref" -o hand
python3 - <<'PY'
from pxr import UsdUtils

model = "hand/wuji-hand1-right-usd-5c4dfa1/model.usda"
layers, assets, unresolved = UsdUtils.ComputeAllDependencies(model)
print(len(layers), len(assets), unresolved)
PY
```

With stock OpenUSD 26.11, this hand opened and the scan reported
`OmniPBR.mdl` as unresolved. Check whether the target runtime supplies
the shader. For a missing local file, compare its authored path with the
snapshot tree and the entry's `uses`. Test physics and articulation in
the target simulator separately.

## Bundle READMEs

The bundle page opens the published `README.md`
from the root of the selected snapshot. An entry page opens the file named
in its manifest's optional `readme` field. Use a portable bundle-root-relative
path ending in `.md` (case-insensitive). In `uses`, include its directory
(e.g. `docs/bench/`) or a name prefix (e.g. `docs/bench/README.md*`).
A bare filename is invalid in `uses`.

In prose, `{{bundle.name}}` gives the bundle slug, `{{bundle.title}}` gives
its display title, and `{{bundle.version}}` gives the selected snapshot
number. `{{entry.name}}` gives the entry slug in an entry README. Code spans
and fenced code preserve the literal text.

| Directive | Result |
| --- | --- |
| `:bundle-entry[bench]` | Open the `bench` entry in the selected bundle snapshot. |
| `:bundle-file[docs/setup.pdf]` | Open the published file at the given path. |
| `:bundle-image[docs/media/bench.webp]` | Embed a published raster image. |
| `:bundle-video[docs/media/bench.mp4]` | Embed a published video with playback controls. |
| `:artifact[team/workcell]` | Open the artifact in DreamLake. |
| `:artifact[team/workcell]{embed="4:3"}` | Run the interactive artifact inside the README at a 4∶3 aspect ratio. |

Use paths relative to the bundle root in each file and media directive.
In an entry README, those files must be in the entry's declared `uses`.
The reader's existing access applies to the referenced entry or file.
The `:bundle-*` directives always resolve against the selected snapshot.

**Interactive artifacts.** A reference opens the latest version of the
artifact. The artifact has its own access settings. A Bundle share link
only grants access to the Bundle. To keep an example tied to one release,
give it a dedicated artifact ID and leave that artifact unchanged.
Use `embed="true"` for 16∶9 or specify a ratio such as `embed="4:3"`.
The first four embeds run inline. Further references appear as links.

Use AVIF, GIF, JPEG, PNG, or WebP for image embeds and MP4, OGV, or WebM
for video embeds. Each README can display up to 256 KiB of Markdown and
resolve up to 64 distinct file paths. A missing or disallowed file displays
as a path.

Raw HTML displays as text. Standard Markdown links and image syntax display
their text labels. Use the bundle directives to open files and entries or
embed media. Versioned README media and [card previews](#previews) follow
different release lifecycles.

## Python backends

A task, simulation, environment, scene or model entry can choose from the backends it declares. Add a backend entry to the `entries` map of `bundles.json` and point its `path` at the Python file that composes its components. List component refs in the manifest so the CLI can resolve them while it reads data.

```json
{
  "name": "tabletop",
  "entries": {
    "mjlab": {
      "kind": "backend",
      "path": "backends/mjlab.py",
      "uses": ["backends/mjlab.py*"],
      "components": {
        "physics": "#mujoco-physics",
        "render": "your-team/renderers@2#rgb"
      }
    }
  }
}
```

The task entry points to the backend. Its common model and sensor dependencies stay with the task. A backend’s `physics` and `render` refs must target entries of the corresponding kinds. The Python file must be inside the paths declared in `uses`.

```json
{
  "kind": "task",
  "uses": ["tasks/pick-block/"],
  "deps": {
    "#block": {},
    "#overhead-rgb": {}
  },
  "backends": {
    "mjlab": "#mjlab"
  },
  "defaultBackend": "mjlab",
  "install": {
    "directory": "tasks/pick-block",
    "command": ["uv", "sync", "--locked"]
  }
}
```

`#pick-block:mjlab` selects the task and backend together. A bare task ref uses `defaultBackend` when present. The backend's physics and render entries can be reused or versioned independently. A mixed pairing needs a renderer that can consume the selected physics state, or a declared bridge that provides that interface.

DreamLake resolves and locks refs from the manifest. The consuming integration uses the resolved files to compose the backend and launch the task in the native framework. Select CPU or CUDA when you launch. The selected backend can provide its own install declaration.

See the [Python hooks](docs-bundles-develop.md#build-and-install-hooks) for build and install
sequences. An install declaration uses argument arrays. During explicit
installation, DreamLake runs the optional `install.preInstall` before
`install.command` in `install.directory`.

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

## Uses grammar

Each item of `uses` is a JSON string of one of these forms:

| Form | Example | Selects |
|---|---|---|
| Directory prefix | `shared/s1-meshes/` | All files under the directory. |
| Name prefix | `objects/mug-*` | All children of `objects/` whose names start with `mug-`, with all files under them. |
| Full bundle | `/` | The full bundle version. |

The tools reject these items: `**`, a `*` that is not the last character, `?`,
`[`, an absolute path, a path that contains `..`, and an item that is not a
string. Items of `refs` must also be strings.

## Hashing

All implementations produce the same bytes. They test against the shared
test vectors in `fixtures/bundles/hash-vectors.json`.

- A hash is lowercase hexadecimal BLAKE3-256 (32 bytes, 64 hex characters).
  APIs and lock files write it as `blake3:<hex>`. Readers also accept the
  bare hex.
- `H(x)` below is the hex BLAKE3-256 of the bytes `x`. `\0` is a zero byte and
  `\n` is a line feed. Text is UTF-8.

### File hash

```text
file_hash = H(file bytes)
```

### Directory hash

Sort the children of the directory by the UTF-8 bytes of their names. For
each child, write one line. Hash the concatenation:

```text
dir_hash = H( for each child: <name> \0 <t> \0 <child_hash> \n )
```

`<t>` is `f` for a file and `d` for a directory. An empty directory has the
hash `H("")`.

The **root hash** of a bundle version is the directory hash of the bundle
root. It includes `bundle.json` and `entries/`.

### Prefix hash

| Item | Prefix hash |
|---|---|
| `a/b/` | Directory hash of `a/b`. `H("")` when `a/b` does not exist. |
| `a/b/mug-*` | The directory-hash line format over the children of `a/b` whose names start with `mug-`. `H("")` when none match. |
| `/` | The root hash. |

### Effective hash

The effective hash uses the bytes of the stored manifest, that is, the file
hash of the stored manifest. The tools do not parse or serialize the manifest
again to calculate it.

```text
effective_hash = H(
    "entry" \0 <manifest file hash> \n
  + for each uses item, in declared order:   <item> \0 <prefix hash> \n
  + for each ref, sorted by its string:      <ref> \0 <effective hash of ref> \n
)
```

A ref string is `ns/bundle@N#entry` with the pinned version.

Comments, whitespace, key order and number spelling in the source manifest
do not change the stored bytes. Thus they do not change the effective hash.
Only a change of a value changes it. Array order is part of the value.

### Reference implementation

```python
from blake3 import blake3  # pip install blake3

def h(b: bytes) -> str:
    return blake3(b).hexdigest()

def dir_hash(children):  # children: [(name, "f" | "d", hex)]
    body = b"".join(
        name.encode() + b"\0" + t.encode() + b"\0" + hx.encode() + b"\n"
        for name, t, hx in sorted(children, key=lambda c: c[0].encode())
    )
    return h(body)

def effective_hash(stored_manifest_bytes, uses, prefix_hash, refs, ref_eff):
    body = b"entry\0" + h(stored_manifest_bytes).encode() + b"\n"
    for item in uses:
        body += item.encode() + b"\0" + prefix_hash(item).encode() + b"\n"
    for ref in sorted(refs, key=str.encode):
        body += ref.encode() + b"\0" + ref_eff(ref).encode() + b"\n"
    return h(body)
```

The released implementations are `dreamlake.bundles.hashing` (Python) and
`src/bundles/hashing.ts` (server and CLI).

### Displayed version

The displayed version of an entry at bundle version `V` is the smallest
version `W ≤ V` such that the entry exists with the same effective hash in
each version from `W` to `V`. A reference `@V#e` normalizes to `@W#e`.

## Lock file

`dl bundle lock <refs...>` writes `dreamlake.lock`, a plain JSON file:

```json
{
  "schema": "dreamlake.lock/v1",
  "bundles": [
    {
      "ref": "fortyfive/astribot-s1@latest#s1-dual-wuji",
      "resolved": "fortyfive/astribot-s1@7#s1-dual-wuji",
      "bundle": "fortyfive/astribot-s1",
      "entry": "s1-dual-wuji",
      "version": 7,
      "effectiveHash": "blake3:<hex>",
      "rootHash": "blake3:<hex>"
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `ref` | The reference as written. |
| `resolved` | The reference with the normalized (displayed) version. |
| `bundle` | `ns/name` of the bundle. |
| `entry` | The entry name. |
| `version` | The normalized (displayed) version. |
| `effectiveHash` | The effective hash of the entry, `blake3:<hex>`. |
| `rootHash` | The root hash of the bundle version, `blake3:<hex>`. |
| `objects` | Optional. Present only for an `env-set` generator that selects objects from another bundle: `{bundle, version, prefix, rootHash}`. It records the pinned bundle version, the object prefix and the root hash of that version, so that the selection is reproducible. |

## Directive

Memos and Chats refer to a bundle or an entry with the `:bundle` directive.
The bracket holds the reference grammar of `refs`:

| Source | Meaning |
|---|---|
| `:bundle[ns/name]` | The bundle, latest version. |
| `:bundle[ns/name@N]` | The bundle at version `N`. |
| `:bundle[ns/name@N#entry]` | One entry, pinned to version `N`. |
| `:bundle[ns/name#entry]` | One entry, latest version. |

- `ns` is a namespace. `name` and `entry` start with a letter or a digit and
  contain only letters, digits, `_`, `.` and `-` (128 characters maximum).
  `N` is an integer from 1.
- `@latest` is not accepted in the directive. Write no version to follow the
  latest version.
- The brace form `:bundle{namespace="ns" bundle="name" version="N" entry="e"}`
  is also accepted. No other attributes are accepted.
- An invalid directive stays literal text. Code spans and code blocks stay
  literal.
- The card reads `GET /namespaces/:ns/bundles/:name/entries/:entry?version=N`
  (an entry) or `GET /namespaces/:ns/bundles/:name` (a bundle) with the access
  of the reader. If the read fails, the card shows **Unavailable bundle** and
  links to nothing. A directive grants no access.
- The card links to `/:ns/bundles/:name[/v/:N][/entries/:entry]`.
- The editor completion and the command palette insert a pinned reference: a
  bundle at its latest version, an entry at its displayed version.
- The built-in agent cites entries with this directive. The Bundle tools return
  a `directive` field that it copies.

## REST API

The namespace bundle list and `GET /bundle-search` default to `archive=active`.
Members can request `archive=archived` or `archive=all` for a namespace
(set `ns` on entry search). Other searches stay active-only. Trash is a
separate member list selected by `deleted=true` and excluded from all three views.
The Harbor benchmark catalog also omits releases of archived Bundles; an exact
release still opens.

Members can send `PUT /namespaces/:ns/bundles/:name/archive` with
`{"id":"<bundle id>","version":5,"archived":true}` using the canonical name and
current version. A stale ID or version returns 409. Send `archived: false`
to restore discovery. Archiving sets `archivedAt` without changing access,
direct links, aliases, versions, or pinned dependencies.

All routes are scoped to a namespace. Authentication, visibility, share
tokens, delete and restore operate as for scenes. The Swagger tag is
`Bundles`.

### Read

| Route | Returns |
|---|---|
| `GET /namespaces/:ns/bundles?kind=&tag=&q=&archive=&cursor=&limit=` | `{viewerIsMember, bundles, nextCursor}`. Default 50 bundles, maximum 200 per page. |
| `GET /namespaces/:ns/bundles/:name` | Detail: `latestVersion` and the entries at the latest version. 404 when the bundle does not exist. |
| `GET /namespaces/:ns/bundles/:name/versions` | `{versions: [{version, rootHash, message, createdBy, createdAt, changedEntries}]}` |
| `GET /namespaces/:ns/bundles/:name/versions/:v` | `{version, rootHash, entries: [{name, kind, derivedFrom?, effectiveHash, displayedVersion, uses, refs}]}` |
| `GET /namespaces/:ns/bundles/:name/versions/:v/tree?prefix=&cursor=&limit=` | `{items: [{path, hash, size}], nextCursor}`. Default 1,000 files, maximum 5,000 per page. |
| `POST /namespaces/:ns/bundles/:name/versions/:v/presign` | Body `{paths?: [], prefixes?: []}`. Returns `{urls: [{path, hash, url}]}`: signed GET URLs, in one batch. |
| `GET /namespaces/:ns/bundles/:name/entries/:entry?version=` | `{name, kind, manifest, derivedFrom?, ref, rootHash, effectiveHash, displayedVersion, version, uses, refs: [{ref, bundle, version, entry, effectiveHash}], thumbnailUrl, previews: [{role, url, mime, width, height}]}` |
| `GET /namespaces/:ns/bundles/:name/entries/:entry/versions` | `{versions: [{version, untilVersion, effectiveHash, changedPaths}]}`. `version` is the displayed version. |
| `GET /bundle-search?q=&kind=&ns=&archive=&cursor=&limit=` | `{viewerIsMember, hits, facets, nextCursor}`. Default 20 entries, maximum 100 per page. |

For a complete listing, pass each nonempty `nextCursor` back as `cursor`
with the same filters until it is null. Each version's tree has its own
cursor. In CLI 0.197.0, `dl bundle list --json` returns one page.

For an entry without a backend selector, `version` and `rootHash` identify
the requested snapshot. The returned `ref` uses the entry's
[displayed version](#displayed-version). For example, snapshot 5 can
return a ref at 4 when the entry's effective hash stayed the same.
Use `version` for the snapshot tree and retain `effectiveHash` when
comparing entries.

Search uses keywords over title, description and tags, with a `kind` facet.
List and search rows also return `thumbnailUrl` (a signed URL, or `null`).

A client gets the closure of an entry like this: read the entry, presign its
`uses` prefixes, then do the same for each item of `refs`.

### Write

A push has three steps.

1. **`POST /namespaces/:ns/bundles/:name/upload-credentials`** — body
   `{hashes: ["blake3:..." | {hash, size, uploadId?}]}`. Returns
   `{missing: ["blake3:..."], uploads: [{hash, size?, transfer}]}`.
   Blobs that the server has already are not in `missing`. `transfer` is
   `{kind: "single-put", put: {url, headers}}` or an `s3-multipart` transfer
   with the same shape as the library upload authorizations. The server
   gives a single PUT up to 64 MiB (or when `size` is not given) and an
   `s3-multipart` transfer (16 MiB parts) above that. Call again with the same
   `{hash, size}` to resume: the server signs only the missing parts and
   returns the stored parts in `transfer.completed`. To find an open upload
   without `uploadId`, the server's S3 identity must have
   `s3:ListBucketMultipartUploads` on the bundle bucket. Without it, the
   server starts a new upload. Resume and abort also need
   `s3:ListMultipartUploadParts` and `s3:AbortMultipartUpload`. The server
   checks these actions at startup. `GET /health/bundle-storage` shows the
   result: `status` is `ok`, `missing` (with the denied actions in `missing`),
   `error`, `pending` or `disabled`. It returns 503 for `missing` and `error`.
   Set `BUNDLE_STORAGE_CHECK=0` to turn the check off.
2. Upload each missing blob to its target.
3. **`POST /namespaces/:ns/bundles/:name/versions`** — body
   `{parentVersion, tree: [{path, hash, size}], message}`. Use
   `parentVersion: null` for the first version. The server:
   - reads `bundle.json` and `entries/*.json` from the blobs,
   - validates them against the schema,
   - resolves `refs` to pinned versions,
   - calculates the Merkle tree, the effective hashes and the displayed
     versions,
   - stores the version if `parentVersion` is the latest version.

   It returns the version record. If `parentVersion` is not the latest
   version, it returns 409 with `{error, latestVersion?}`. Pull the latest
   version, merge, and push again.

### Rename a bundle

`POST /namespaces/:ns/bundles/:name/rename` takes `{"newName":"workshop-tools"}`
and returns the updated bundle summary. Any member of the namespace
can do this, and can rename it back. Use the current canonical name of a live bundle and a bare name
in the same namespace. A name or alias already in use, including a pending
alias or a reserved upload name, returns 409 without changing either bundle.

The previous name becomes a read alias. Pinned references keep resolving
to the same content. The catalog ID, storage prefix, versions, release tags
and sharing settings stay unchanged. Push future versions to the new name.

### Migration cutover

An import is a shadow import: the bundle records its sources, and the old
scene or library does not change.
**`POST /namespaces/:ns/bundles/:name/cutover`** — body
`{undo?, sources?: ["scene:ns/name" | "library:ns/name"]}`. Members only.
The default `sources` are all shadow sources of the bundle. After the
cutover, the old `/scenes` and `/libraries` read routes answer from the
bundle, their write routes answer `409 migrated_to_bundle`, and the old
names (`old_name` in `bundle.json`) resolve to the bundle. `{undo: true}`
reverses it: when no source stays cut over, the `old_name` names stop
resolving. Names that the bundle had before a rename are not part of the
cutover, so they keep resolving. Returns `{migrated, shadow, aliases}`. The
bundle detail returns the old names in `nameAliases`.

An old name can belong to one bundle only. When the cutover finds an old name
of another bundle, it answers `409 name_taken`, except in one case: when
`bundle.json` of this bundle has `split_from: {bundle: "ns/name", entry}`
that names that other bundle. Then the old name moves to this bundle at the
cutover. Use `split_from` when you move an entry out of a bundle, for example
a public scene out of a private bundle.

**`DELETE /namespaces/:ns/bundles/:name/aliases/:alias`** — drop one old name
(live or pending) of this bundle. Members only.

**`POST /namespaces/:ns/bundles/:name/aliases/:alias/transfer`** — body
`{to}`. Move one old name to another bundle of the namespace. Members only.
The target must hold the item that the old name names (it imported or cut
over `scene:<alias>` or `library:<alias>`), or its `split_from` names this
bundle. Otherwise the answer is `409 transfer_not_allowed`.

### Server-side import

For a library or a scene that is too large to download and push again, the
server can do the import. The result is the same bundle as
`dl bundle import-library` or `dl bundle import-scene` (without a map): the
same files, `bundle.json` and entry manifests, thus the same root hash and
effective hashes. The file bytes stay in object storage. The server reads
each library file once to calculate its BLAKE3 hash, and copies it in S3. A
scene file is not read: its BLAKE3 hash is in its storage address. The
import is a shadow import, and it does not change the source.

**`POST /namespaces/:ns/bundles/:name/imports`** — body
`{source: {kind: "library" | "scene", namespace, name, revision?}, shadow: true, concurrency?}`.
Members only; the caller must also be able to read the source. Returns
`202 {job}`. A library is imported at its current revision. A scene is
imported at `revision` (the scene version; default the latest), one version
for each job. The job registers one bundle version on the latest version of
the bundle, with the message `import library ns/lib@r<revision>` or
`import scene ns/scene@<version>`. The same request continues the same job.
When the job is done, the same request registers again and returns
`unchanged: true` if nothing changed.

**`GET /namespaces/:ns/bundles/:name/imports/:id`** — the job: `state`
(`queued`, `running`, `done`, `failed`), `phase`, `progress` (files and bytes:
total, done, copied), `error` and `result` (`{version, rootHash, unchanged}`).
**`GET /namespaces/:ns/bundles/:name/imports`** lists the jobs of the bundle.

**`POST /namespaces/:ns/bundles/:name/imports/:id/resume`** — continue a
failed or stopped job. The files that are already copied are not read again.
A job that lost its runner (for example, at a deploy) continues
automatically after its lease expires (90 seconds).

Operators can run a job to completion from a shell in a server pod:
`pnpm exec tsx scripts/bundle-import.ts --job <id>`, or
`--bundle <ns/name> --source library:<ns/lib>`.

The server-side import is lossless, as the CLI import is. `exclude` (an
optional list of path patterns) leaves out more paths. A pattern without `*`
or `?` is a path prefix at a segment boundary. A pattern with `*` or `?` is a
glob of the whole path: `**` matches across `/`, `*` and `?` do not, and the
glob also matches a leading directory. A trailing `/` matches directories
only. The job `result.excluded` lists the paths that were left out
(`{count, bytes, byReason, paths}`).

The server-side import also copies the asset thumbnails of a library: each
one becomes the thumbnail preview of its entry (`result.previews`). Asking
for an import again adds missing thumbnails, and imports again a version that
an earlier, lossy rule made without some files.

### Previews

**`POST /namespaces/:ns/bundles/:name/previews`** — body
`{effectiveHash, files: [{role, hash, size, mime}]}`. Owners and editors
only. Returns `{missing, uploads}`, the same shape as upload-credentials.
`role` is `thumbnail` or `gallery`. `mime` is `image/png`, `image/jpeg`,
`image/webp` or `video/mp4`. For a bundle preview, give `rootHash` (the root
hash of a version) in place of `effectiveHash`.

Previews are not part of the version tree and not part of a hash. A new or a
changed preview does not make a version.

## Storage

Each bundle has one storage prefix, `bundles/<ns>/<name>`, in DreamDB. The
prefix holds:

- `blobs`: one row for each unique file, keyed by its BLAKE3 file hash.
- `manifests`: one row for each version: version number, parent, root hash,
  file tree, entry index, message, author and time.
- `previews`: one row for each preview: effective hash, kind (`image` or
  `video`), role (`thumbnail` or `gallery`), hash, MIME type, width and
  height.

In the current server, the prefix is the stable catalog prefix
`bundles/catalog/<id>`, so a rename or an old name does not move the content.
Blobs and tree objects are content-addressed objects under the prefix, and
`manifests` and `previews` are DreamDB datasets.

The server stores each file one time in a bundle, across all versions of that
bundle. It does not share files across bundles or namespaces. A version write
uses a compare-and-swap on the bundle and the `parentVersion` check (409). A
catalog index of versions serves list and search; the server can rebuild it
from storage. Downloads use presigned URLs.

## CLI

The [CLI reference](https://cli.dreamlake.ai/bundles/reference) gives all flags. Summary:

| Command | Use |
|---|---|
| `dl bundle init <name>` | Scaffold an authoring workspace. |
| `dl bundle add <refs...>` | Record, lock, and materialize project dependencies. |
| `dl bundle sync` | Restore the saved dependency pins. |
| `dl bundle update <ref>` | Change one dependency's pin. |
| `dl bundle install <ref>` | Run the selected task's declared local install steps. |
| `dl bundle push <dir> [-m] [--dry-run] [--no-previews]` | Convert manifests to the stored form and push a new version. `--dry-run` shows the effective hashes and uploads nothing. A push without a change prints `unchanged @N`. |
| `dl bundle fmt <dir> [--check]` | Normalize source manifest whitespace. Keeps comments and key order. |
| `dl bundle cat <ref\|dir#entry\|dir\|file> [--strip-comments]` | Print a manifest: the source as written for a local path, the stored form for a remote reference. `--strip-comments` prints plain JSON. |
| `dl bundle pull <ns/name[@v]>[#entry] [-o dir] [--full] [--lazy]` | Get a bundle version, or one entry and its closure. `--full` gets the full bundle plus the refs of the entry. `--lazy` writes only the manifests and `.dreamlake/bundle-index.json`. Use `dl bundle fetch` or a bundle file API for individual files. The client verifies each file by its BLAKE3 hash. |
| `dl bundle preview <ref> --render \| --file <img> [--gallery] [--video <clip.mp4>]` | Add a preview to an entry or a bundle. |
| `dl bundle rename <ns/bundle> <new-name>` | Rename a bundle and retain the previous name for reads. Any member of the namespace can. |
| `dl bundle info <ref>` | Show a bundle or an entry. |
| `dl bundle list` | List bundles. |
| `dl bundle versions <ns/name>` | List versions. |
| `dl bundle entries <ns/name[@v]> [--kind]` | List entries. |
| `dl bundle entry <ref> --versions` | List the displayed versions of an entry. |
| `dl bundle search <q> [--kind]` | Search entries. |
| `dl bundle lock <refs...>` | Write `dreamlake.lock`. |
| `dl bundle usd-ref <ref> --from <layer> [--release] [--json]` | Generate a USD reference from a locked numeric pin for a project or pulled release. |
| `dl bundle check <ref\|dir#entry> [--strict-usd] [-- smoke cmd]` | Materialize the declared files and smoke test the model. Strict mode requires OpenUSD and checks dependencies. |
| `dl bundle deps --suggest <ref\|dir#entry> -- <cmd>` | Trace opened files and suggest `uses`. |
| `dl bundle import-library <ns/lib> \| --batch <n> [--map migration/map.yml] [--dry-run]` | Import libraries. Resumable; one status line for each item. |
| `dl bundle import-scene <ns/scene> [--to <ns/bundle#entry>] \| --batch <n> [--map migration/map.yml]` | Import scenes; replays each scene version. Resumable; one status line for each item. |

## Built-in agent tools

The built-in agent has read-only bundle tools: `dreamlake_bundles_list`,
`dreamlake_bundle_search`, `dreamlake_bundle_search_assets`,
`dreamlake_bundle_get`, `dreamlake_bundle_get_entry`, `dreamlake_bundle_tree`
and `dreamlake_bundle_view_images` (views the preview images). The agent
cannot write bundles. Writes go through `dl bundle push`.

`dreamlake_bundle_get_entry` returns `entryUrl` (the authenticated pinned entry
page carrying browser `.zip` download for self-contained model entries) and
`delivery` (`{entryUrl, cli}` with `dl bundle pull`). `dreamlake_bundle_search`
and `GET /bundle-search` are unchanged.

`dreamlake_bundle_search_assets` is not released on dreamlake.ai. It reads
the search index of one bundle, on an instance where the operator turned on
search in one bundle (in v1, default index policy enables in-domain
multilingual embeddings over pinned native entry metadata with `labels: false`
and `previewsToLabeler: false`; no LLM labeling service is provided in v1):

`POST /namespaces/:ns/bundles/:name/search`, body
`{q?, kind?, mode?, limit?, cursor?, version?}`. `version` is a bundle
version number. When the published index is pinned to a different version,
the answer is `409` with `{error: "indexed_version_mismatch",
requestedVersion, indexedVersion}`. The read check comes first: a bundle that
the caller cannot read answers `404`. Each result has the fields of the
search in one bundle, plus `indexedRef` (`ns/bundle@indexedVersion#entry`)
and `physicalEvidence`
(`{dimensionsM, massKg, upAxis, rigidBodyCount, source}`, each field
`null` when unknown). An index that was built before the evidence was
recorded returns no `physicalEvidence`. The built-in tool projects each hit's
`locked` identity with `ref`, `bundleVersion`, `displayedVersion`,
`effectiveHash`, `directive`, `entryUrl` and `cli`.

## Lazy Loading

Use a lazy checkout when you need only some files from an entry. The first
step gets the manifests and index. The second step gets and verifies one
indexed file. Each example reads the same public USD root layer. Run
each in a fresh directory. Opening that one file does not fetch its
sublayers, references or textures for a native USD loader.

Use a CLI that includes `dl bundle fetch`. The Python example also needs
`dreamlake.bundles`. The TypeScript example runs the CLI from Node.js.

**Python**

```python
from dreamlake import bundles

view = bundles.fetch("fortyfive/wuji@1#hand1-right-usd-5c4dfa1", "scratch/hand", lazy=True)
with bundles.open_file(view, "wuji-hand1-right-usd-5c4dfa1/model.usda") as file:
    layer = file.read()
```

**TypeScript**

```ts
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";

const ref = "fortyfive/wuji@1#hand1-right-usd-5c4dfa1";
const root = "scratch/hand";
const model = "wuji-hand1-right-usd-5c4dfa1/model.usda";
execFileSync("dl", ["bundle", "pull", ref, "--lazy", "-o", root]);
execFileSync("dl", ["bundle", "fetch", root, model]);
const layer = readFileSync(`${root}/${model}`);
```

**CLI**

```bash
dl bundle pull 'fortyfive/wuji@1#hand1-right-usd-5c4dfa1' --lazy -o scratch/hand
dl bundle fetch scratch/hand wuji-hand1-right-usd-5c4dfa1/model.usda
```

Use a full entry pull for a simulator that opens its meshes and textures
directly.

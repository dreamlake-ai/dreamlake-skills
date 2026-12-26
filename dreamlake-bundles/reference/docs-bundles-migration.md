<!-- generated from https://docs.dreamlake.ai/bundles/migration.md at 0.1.419 d96349c2a; do not edit -->

# Migrating to Bundles

You can move a library or a scene to Bundles while everyone keeps
using the original. Start with a **shadow import**. It creates a Bundle
you can test alongside the original library or scene. When you’re ready,
**cutover** switches reads and future updates to the Bundle.

**Before you switch**, send readers the new Bundle link. Existing share
links stop working at cutover. [Access after the cutover](#access-after-the-cutover)

## Shadow import, then cutover

1. Import a library or a scene with the DreamLake CLI (0.143 or later).
   Shadow import is the default. The original stays writable.
2. Compare the entries and versions with the source. Test each pinned
   entry in a clean checkout and move your consumers to the new refs.
3. Check access and run `dl bundle cutover`. You can
   [undo the switch](#undo) if needed.

<a id="what-stays-the-same"></a>
<a id="plan"></a>

While you migrate, `dl scene compose` accepts both scene sources and
Bundle entries such as `bundle:ns/name@v#entry`. If you have already
verified the destination, `--no-shadow` on the import command combines
import and cutover.

## Map

| Before | After |
|---|---|
| Library `ns/lib` | Bundle `ns/lib` |
| Library asset | Entry. Asset kinds map to entry kinds. Arms and humanoids become `robot`, end effectors become `part`, scenes become `scene` and robot environments become `env`. |
| Asset releases `<id>--v<N>` | The latest release is the entry `<id>`. Earlier releases keep `<id>--v<N>`. |
| Asset files | Same library paths. Each entry uses its own directory and has the asset entry file as `model`. |
| Library `dreamlake.yml` metadata | `bundle.json` and the entry manifests |
| Scene `ns/scene` | A `scene` entry in a bundle. The scene files go into the directory `<entry>/`. |
| Scene version | Bundle version (replayed in order) |
| Scene layer stack (`dreamlake.layers.json`) | `ops` of the entry, or a stack with `bundle:` sources |

Imports copy existing previews and keep the source files. Check the
report for excluded paths. Library imports skip platform files such as
`.dreamlake/` and the legacy root catalog files `assets.json`,
`assets.vectors.json` and `assets.vectors.f32`. Other hidden directories
and `node_modules/` are included unless you exclude them with `--exclude`
or your migration map. You can rerun an interrupted import. The CLI skips
items it has already imported.

## Import a library

Replace `your-team` and the source names with your own. Review the dry run
before importing.

```bash
dl bundle import-library your-team/props --dry-run
dl bundle import-library your-team/props
```

The command reads the current revision of the library, writes one entry
manifest for each asset, and pushes the result as a new bundle version. The
`--map` file (`migration/map.yml` of the bundle corpus) sets the target
names, the entry names, the kinds and `uses`. The version records its
source in `importedFrom`. Each version message starts with
`import library ns/lib@r<revision>`.

## Import a scene

```bash
dl bundle import-scene your-team/kitchen --to 'your-team/scenes#kitchen'
```

The command replays each scene version, in order, as one bundle version of
the target bundle. Each version message starts with
`import scene ns/scene@N`. The command writes the map from scene versions to
bundle versions to `dreamlake.import.json`.

An import starts from the latest version of the target bundle. Thus a bundle
that collects several sources keeps its other entries. When the target has a
new name, the import records the old name as `old_name` in `bundle.json`.

### Import from a different server

The old library or scene can be on a different server than the bundle. Give
the source server with `--source-remote <url>`. Give its credentials with
`--source-profile <name>` (a saved login profile, see `dl auth profiles`). The default source is `--remote`, with the active
login.

```bash
dl bundle import-library your-team/props --source-remote https://old.example.com --source-profile old
```

### Import a large library on the server

For a library or a scene that is too large to download and push again, use
the server-side import. The server copies the files in object storage and
makes the same bundle as the CLI import (without a map). A server-side import
is always a shadow import. Send
`POST /namespaces/:ns/bundles/:name/imports` with
`{source: {kind, namespace, name, revision?}, shadow: true}`, then do the
cutover as usual. Refer to
[Server-side import](docs-bundles-reference.md#server-side-import).

The [CLI reference](https://cli.dreamlake.ai/bundles/reference) gives all flags.

## After the import

1. Run `dl bundle versions ns/bundle` and `dl bundle entries ns/bundle`. Make
   sure that each source item has an entry and each scene version has a
   bundle version.
2. Pull the bundle and read the entry manifests.
3. Make the `uses` prefixes narrower. An imported entry can start with
   `"uses": ["/"]`.
4. Run `dl bundle check` for each entry. Fix each missing file.
5. Run `dl bundle fmt`, then `dl bundle push`.
6. Change consumers to pinned references (`ns/bundle@N#entry`) and write a
   lock file with `dl bundle lock`.
7. Set the visibility and the share link of the Bundle (see
   [Access after the cutover](#access-after-the-cutover)).

## Cutover

Choose one command. The first switches all the sources of a Bundle.
The second switches only the named scene.

```bash
dl bundle cutover your-team/props
dl bundle cutover your-team/scenes --source scene:your-team/kitchen
```

You need namespace membership. Review the confirmation prompt and check
the response. `migrated` lists sources you switched, `shadow` lists the
ones still in review and `aliases` lists names that now resolve to the
Bundle. [Migration cutover](docs-bundles-reference.md#migration-cutover)

### What changes at cutover

- Existing library and scene read routes and CLI commands read from the
  Bundle. Old names resolve to the new Bundle.
- The library manifest retains asset IDs, paths, sizes and `sha256`
  hashes. Libraries with up to 20,000 files also get `blake3` hashes.
- `dl library push` and `dl scene push` return `409 migrated_to_bundle`.
  Use `dl bundle push` for subsequent releases.

### Access after the cutover

Bundle permissions apply. Namespace members keep access. Other readers
need a public Bundle or its new share link. Confirm the visibility with
the owner before you make any changes. Use
`PATCH /namespaces/:ns/bundles/:name` with `{"share": true}` to issue a
Bundle share token. Set `share` to `false` to revoke it.

### Undo

Run `dl bundle cutover your-team/props --undo` to restore reads and
writes on the original source. Changes published to the Bundle stay
there. When you undo the last cutover, the names of the imported sources
stop resolving to the Bundle. Names that the Bundle had before a rename
keep resolving. [REST API](docs-bundles-reference.md#migration-cutover)

<!-- generated from https://cli.dreamlake.ai/bundles/lifecycle.md at 0.202.10 1936b3d4; do not edit -->

# Bundle lifecycle

A publisher maintains an editable bundle directory. A consuming project pins
published entries and materializes the files it needs. See the
[Bundle CLI reference](cli-bundles-reference.md) for manifest fields and command flags.
Use `dlb <command>` anywhere this page shows `dl bundle <command>`.

## Commands for a workspace

| Step | Command | Result |
| --- | --- | --- |
| Start authoring | `dl bundle init` | Create `bundles.json` with an inline entries map. |
| Name a release | `dl bundle release` | Attach a SemVer tag and optional parent release to an exact snapshot. |
| Inspect releases | `dl bundle releases` | List release tags, snapshots, and parent releases. |
| Unify existing manifests | `dl bundle migrate-manifest` | Move publisher settings into the project manifest and preserve its lock. |
| Add a dependency | `dl bundle add` | Add an exact pin to the project and update its lock. |
| Restore project files | `dl bundle sync` | Get the files for the saved pins. |
| Try local files | `dl bundle link` | Point an existing pin’s local path at an authoring checkout. |
| Restore published files | `dl bundle unlink` | Restore the linked pin’s verified release. |
| Install a task | `dl bundle install` | Run its declared local install steps. |
| Find a dependency path | `dl bundle why` | Find the direct pins or scene references that need an entry. |
| Change a pin | `dl bundle update` | Replace one pin with an exact version. |
| Remove a pin | `dl bundle remove` | Remove a pin from the manifest and lock. |

## Bundle workspace

Keep editable bundles under `workspace/` and add `/bundles/` and
`.dreamlake/` to the project's Git ignore file. Start with this root
`bundles.json`:

```json
{
  "namespace": "lab",
  "workspace": { "members": ["workspace/*"] }
}
```

A member has its own `bundles.json` with a name and entries. Its namespace
defaults to the root namespace. Names and namespaces identify members,
regardless of folder names. For example, in `workspace/hand/bundles.json`:

```json
{
  "name": "hand",
  "entries": {
    "v2": { "kind": "object", "deps": { "lab/cameras@3#wrist": {} } }
  }
}
```

From another member, add the editable hand and restore the whole project:

```bash
cd workspace/bench
dl bundle add 'lab/hand@workspace#v2'
dl bundle sync
dl bundle why 'lab/cameras@3#wrist'
```

Use `lab/hand@2#v2` to keep using release 2 even when a local hand exists.
Add writes development pins to that member’s `refs`. For a dependency that
consumers need, put the same reference in the entry’s `deps` map.
Run `dl bundle init bench --no-python` at a declaring root to create
`workspace/bench`. Use an explicit path for a different member glob.

Commit the root and member manifests, member source and root
`bundles.lock.json`. Sync walks every member and follows published entry
dependencies recursively. It records the exact snapshots and file hashes.
Use `dl bundle sync --locked` in CI to require an existing matching lock.
Run sync before a member build. Already installed files are verified offline.

The two camera entries `lab/cameras@3#wrist` and `lab/cameras@3#desk` share
`bundles/lab/cameras/v3/`. Version 4 goes in `bundles/lab/cameras/v4/`.
The CLI creates relative directory links under `.dreamlake/refs/` for
native loaders. Move the entire project together or restore it from the
tracked files. Use a filesystem that permits directory symlinks.

Push a complete member directory. Dry-run the push first. The CLI checks
the upstream member’s current files against published snapshots and replaces
workspace references in staged manifests with exact versions. If the files
have changed, publish the upstream member first. The source stays editable.
Keep native model paths relative and use release paths in the payload.
A project without `workspace.members` keeps the standalone layout below.

## Author and validate

```bash cli-help="bundle init"
dl bundle init tabletop --namespace your-team
dl bundle init tabletop --prefix bundle-authoring --namespace your-team
dl bundle init --root
dl bundle init tabletop --python --namespace your-team
```

Scaffold an editable bundle. In a terminal, choose the standard bundle or a
bundle with a Python project. The Python scaffold adds a root
`pyproject.toml` and an importable package under `src/`. Use `--python` or
`--no-python` to choose explicitly. Without a terminal or either flag, init
uses the standard scaffold.
Outside a declared workspace, the prefix comes from `--prefix`, then the project’s `bundles.json` `directory`, then `bundles/`. `--root` scaffolds directly at the project root. The command creates the scoped Git ignore file if it is absent.

```text
bundles/tabletop/
  bundles.json
  models/mug.xml
  models/meshes/mug.obj
```

Define entries by slug in `bundles.json`:

```json
{
  "name": "tabletop",
  "entries": {
    "mug": {
      "kind": "object",
      "model": "models/mug.xml",
      "uses": ["models/"]
    }
  }
}
```

Keep paths relative to the bundle root. For a shared dependency in another
bundle, declare its pinned reference in `deps`, such as
`"deps": {"your-team/shared-meshes@3#handle": {}}`. Entry pulls follow the
declared dependency closure and record its parts in the pull index.
Test the entry independently so it can run with only its declared files.

```bash
dl bundle check './bundles/tabletop#mug'
dl bundle push bundles/tabletop --namespace your-team --name tabletop --dry-run
dl bundle push bundles/tabletop --namespace your-team --name tabletop -m 'Publish mug'
```

The publication result includes the Bundle address for files and versions.
Add `--preview-source <name>` when the interactive browser preview lives in a
separate Source in the same namespace. For example:

```bash
dl bundle push ./tabletop --namespace your-team --name tabletop --preview-source tabletop-browser
```

Each address reports its own audience. Copying either address preserves its
current access. Use the corresponding sharing menu to change access explicitly.

To update selected entries, stage their definitions and files. Use the
current numeric snapshot as the base. Review the dry run before publishing.

```bash
dl bundle push ./dist/updates --namespace fortyfive --name kitchen --partial --base 4 --dry-run
dl bundle push ./dist/updates --namespace fortyfive --name kitchen --partial --base 4
```

Use a full checkout when you need to edit the bundle as a whole.

```bash
dl bundle pull 'fortyfive/kitchen@4' -o bundle-authoring/kitchen-v5
# Edit files and entry manifests, then check and dry-run the full checkout.
dl bundle push bundle-authoring/kitchen-v5 --namespace fortyfive --name kitchen --dry-run
```

## Document the release

On CLI and workspace versions with bundle README support, keep the root
`README.md` in the staged payload. Describe what the bundle contains, which
entry to start with, and how to use it. Add an entry README when that entry
needs its own setup or interpretation. Declare its path in `readme` and
include the README and its associated media in `uses`.

Review the [bundle README and thumbnail guidance](cli-bundles-reference.md#bundle-readme-and-thumbnail-readiness)
while checking the dry run. After publishing, attach any manual thumbnails,
then run the readiness check against the published snapshot:

```bash
dl bundle check 'your-team/tabletop@4' --release-readiness
```

Open that snapshot and verify its README, entry links, and media with the
audience's access.

## Compare and publish an edit

Compare your source files with the version you pulled.

```bash cli-help="bundle diff"
dl bundle diff bundle-authoring/kitchen-v5
dl bundle diff 'fortyfive/kitchen@4' 'fortyfive/kitchen@5'
```

The first command uses the checkout's recorded base. The second shows
changes between published versions. The output marks each path as added,
modified, or deleted.

Push checks that the base is still the latest version. If the checkout is
stale, pull the full latest version into a new directory. Apply your changes
to it. Compare the paths again. For an authoring directory without pull
metadata, use `dl bundle push ... --base 4` to require an exact parent.

If the bundle was moved to the Trash, push stops and asks you to restore it
first. If it was permanently deleted, its versions no longer exist and push
names the checkout's base record (`.dreamlake/bundle-base.json` and, for a
pulled checkout, `.dreamlake/bundle-index.json`). Delete those files to
publish the directory as a new bundle under the same name.

## Migrate a legacy manifest

A checkout with a legacy publisher `bundle.json` and a separate consumer
`bundles.json` can keep using both until it is ready to migrate. From the
authoring project, run:

```bash cli-help="bundle migrate-manifest"
dl bundle migrate-manifest
dl bundle migrate-manifest ./bundle-authoring/workcell
```

The command moves or merges the publisher metadata into `bundles.json`,
removes the old `bundle.json`, and leaves `bundles.lock.json` unchanged. If
both manifests give the same field different values, reconcile those values
before retrying. Review the Git diff before committing the migration.

## Add

```bash cli-help="bundle add"
dl bundle add 'your-team/tabletop@1#block'
dl bundle add 'your-team/tabletop@v1.0.0#pick-block:mjlab' 'your-team/tabletop@1#block'
dl bundle add 'your-team/tabletop@1#block' --prefix assets
```

From the consumer project root, add one or more entry refs. The command resolves the refs, downloads their files, and records the manifest and lockfile. The default download root is `bundles/`. Choose a prefix with `--prefix` when adding the first dependency. The manifest stores that choice in `directory`. If the checkout also
publishes a bundle, these project settings share `bundles.json` with the
publisher fields and `entries`.

Generated targets use `<directory>/<namespace>/<bundle>/v<snapshot>/<entry>[/<backend>]`. An explicit project target can set its own relative path. The command prints the resolved local path.

Commit the manifest and lockfile, and ignore the downloaded directory. Project files can share local content by BLAKE3 hash. Use a full authoring checkout to edit bundle files.

## Sync

```bash cli-help="bundle sync"
dl bundle sync
```

Restore all saved dependencies. A locked sync requires the manifest and lockfile to agree. Commit both files to make the setup reproducible.

## Link a local checkout

From the consumer project root, add or sync the entry before linking it.
Prepare a local directory with its `bundles.json`, generated files, and any
cross-bundle dependencies at their locked `.dreamlake/refs/` paths.

```bash cli-help="bundle link"
dl bundle link 'your-team/tabletop@v1.0.0#pick-block:mjlab' ../tabletop
```

The consumer entry path points directly at the prepared directory so edits
appear immediately and relative simulator paths work. The published copy stays
available locally. Linking leaves `bundles.json` and `bundles.lock.json`
intact, so other checkouts restore the published files. Sync preserves and
validates the local link. For an editable Python install, prepare the checkout
and use `uv pip install -e ../tabletop` in the consumer environment.

```bash cli-help="bundle unlink"
dl bundle unlink 'your-team/tabletop@v1.0.0#pick-block:mjlab'
```

Unlink before installing with the pinned entry’s hooks, updating the pin, or
removing it. Unlink restores the published copy without downloading it again.

## Update

```bash cli-help="bundle update"
dl bundle update 'your-team/tabletop@v1.1.0#pick-block:mjlab'
dl bundle update 'your-team/tabletop@v1.0.0#pick-block:mjlab' --to v1.1.0
dl bundle update 'your-team/tabletop#pick-block:mjlab' --latest
dl bundle update 'your-team/tabletop#pick-block:mjlab' --stable
```

Choose one form. `--to` lets you identify the old pin in the ref and name the target separately. `--latest` follows the latest alias. `--stable` chooses the highest published semantic release without a prerelease suffix. The lock records the resolved snapshot.

## Review lockfile changes in Git

```bash
dl bundle diff --lockfile bundles.lock.json
```

This command prints the lockfile as readable text. To see that text in Git diffs, add this line to the repository’s `.gitattributes`:

```gitattributes
bundles.lock.json diff=dreamlake-bundles
```

Enable the driver in your local checkout:

```bash
git config --local diff.dreamlake-bundles.textconv 'dl bundle diff --lockfile'
git diff -- bundles.lock.json
```

Commit the attributes rule so teammates can enable the same driver in their checkouts.

## Install

`dl bundle add`, `update` and `sync` manage bundle files and pins. They
leave the consumer’s `pyproject.toml` and `uv.lock` unchanged. To record a
Python dependency, follow [Develop a Python bundle](https://docs.dreamlake.ai/bundles/develop).

```bash cli-help="bundle install"
dl bundle install 'your-team/tabletop@v1.0.0#pick-block:mjlab'
```

Install a task already added to the project. The CLI contacts the registry to confirm that the locked installer and the restored file list match the published snapshot before executing it. Install commands run with your local privileges. The selected backend can provide an install declaration. Otherwise the command uses the task’s declaration. Each hook is an argument array, executed in the specified bundled project directory. The optional `preInstall` array runs before `command`.

```json
{
  "install": {
    "directory": "tasks/pick-block",
    "command": ["uv", "sync", "--locked"]
  }
}
```

Here, uv runs in the downloaded `tasks/pick-block` directory. Include
that project’s `pyproject.toml` and `uv.lock` in the entry’s files. Review
the commands before running them. They can modify files and environments.
If neither the selected backend nor the task declares an installer, the
command stops. A local `@workspace` reference has no published installer.

For the manifest fields for physics and render component refs, see [Python backends](https://docs.dreamlake.ai/bundles/reference#python-backends).

## Inspect or remove a pin

```bash cli-help="bundle why"
dl bundle why 'your-team/tabletop#block'
```

```bash cli-help="bundle remove"
dl bundle remove 'your-team/tabletop@1#block'
```

Removing a pin updates the manifest and lockfile. Existing downloaded files remain on disk.

## Pull a one-off copy or automate setup

An explicit ref downloads one bundle or entry directly and leaves the
project manifest and lock alone.

```bash
dl bundle pull 'fortyfive/kitchen@5#mug' -o scratch/mug
```

The Python wrapper uses the installed CLI. Call it in setup automation when
the CLI supports project bundles.

```python
from dreamlake import bundles

bundles.add("fortyfive/kitchen@5#mug", required=["models/mug.xml"])
bundles.pull()  # Restore the saved project pins.
```

## Lazy Loading

Use a lazy checkout when you need only some files from an entry. The first
step gets the manifests and index. The second step gets and verifies one
indexed file.

Use a CLI that includes `dl bundle fetch`. The Python example also needs
`dreamlake.bundles`. The TypeScript example uses the Node.js bundle file API.

```python
from dreamlake import bundles

view = bundles.fetch("fortyfive/kitchen@5#mug", "scratch/mug", lazy=True)
with bundles.open_file(view, "models/mug.xml") as file:
    xml = file.read()
```

```ts
import { openBundleFile, prepareBundle } from "@dreamlake/dreamlake-cli/bundle-files";

const view = await prepareBundle("fortyfive/kitchen@5#mug", "scratch/mug", {
  lazy: true,
});
const stream = await openBundleFile(view, "models/mug.xml");
for await (const chunk of stream) process.stdout.write(chunk);
```

```bash cli-help="bundle fetch"
dl bundle pull 'fortyfive/kitchen@5#mug' --lazy -o scratch/mug
dl bundle fetch scratch/mug models/mug.xml
```

Use a full entry pull for a simulator that opens its meshes and textures
directly.

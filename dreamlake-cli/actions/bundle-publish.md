# Author and publish a bundle

```sh
dl bundle init --help
dl bundle check "$workspace#$entry"
dl bundle push "$workspace" --namespace "$namespace" --dry-run
```

Use the `dreamlake-bundles` skill for the full authoring repo convention and
remix procedure. Choose a starting point for publishing.

| Starting point | Prepare the release |
| --- | --- |
| New bundle | Initialize an authoring directory with `dl bundle init`. |
| Existing source repo | Build from its reviewed Git checkout and pinned inputs. Use the repo's build command if it has one, and stage into its generated output directory. |
| Update to a shared bundle | Stage against the latest full snapshot so other entries remain present. Use the source repo's staging workflow when available. |

Start with entry definitions in the root `bundles.json` under `entries`, keyed by slug. Use separate `entries/<slug>.json` files when definitions are generated or reviewed independently. Define each slug once. The bundle workspace is the directory containing `bundles.json`, which can be the repo root.

For an existing singular `bundle.json`, follow the bundle skill's migration
procedure before changing its layout. The older filename still works.
Keep prepared payloads and consumer downloads out of Git. Keep source, entry definitions, and build inputs in Git. For a Python entry, test both the local source install and the prepared distribution with the same imports.

For a Python release, check `dl bundle build --help` before using the CLI
build step. Review any authored pre-build command before running it. Keep
asset generation before the wheel build and leave consumer installation to
the consumer workflow. For a shared bundle, check whether push supports
partial updates. Dry-run against the exact parent with the owned entries
and files, review deletions, and verify that sibling entries are preserved.

1. Inspect the entry's declared files and dependencies. Keep relative model and layer paths intact. For a task, inspect its bundled source and backend entry. Check that any Python backend path and component refs resolve.
2. Test the entry in isolation with the simulator or framework it uses. For a runnable task, exercise registration, reset, and a step through the native launch path.
3. Review the staged file list, intended namespace, and dry-run changes. With authorization to publish, run `dl bundle push` using the reviewed workspace.
4. In an empty consumer directory, add the published ref. Restore the resulting manifest and lock in another clean directory with `dl bundle sync`, then verify the requested files and imports. For an entry with a renderable model, include a thumbnail in the release workflow and use `dl bundle preview --help` for a missing preview. Report any preview still pending.

Use the [bundle-project action](bundle-project.md) to add the published pin to a consumer project. Use the CLI for routine bundle operations. If the user explicitly requests an SDK integration, use the documented API for their SDK version. The SDK can also fill a documented CLI gap.

Before handing off an exact snapshot, check `dl bundle check --help` for
`--release-readiness`, then use:

```sh
dl bundle check 'example-lab/tabletop@1' --release-readiness
```

The check requires a readable, nonblank root `README.md` and a readable
image thumbnail for every entry. Push warnings are advisory. If a model
cannot render automatically, attach a representative PNG, JPEG, or WebP
to that exact entry with `dl bundle preview <entry-ref> --file <image>`.
Keep customer dependency pins at their current version until the check passes.

An entry can declare a bundle-relative `readme` Markdown file under its
`uses`. In supported readers, use `{{bundle.name}}`, `{{bundle.version}}`,
and `{{entry.name}}` for stable identifiers and the current scope.
Directives can link a same-version entry or file and render bundled media
with `:bundle-entry[slug]`, `:bundle-file[path]`, `:bundle-image[path]`,
and `:bundle-video[path]`. Include README files and media in the staged
payload and under the declaring entry's `uses`. Embedded media and the
entry thumbnail are checked separately.

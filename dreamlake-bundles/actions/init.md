# Initialize an authoring repo

Use the repo root for a repository dedicated to one bundle, including a
checkout that also pins dependencies it needs to build or test. For several bundles, check the [workspace guide](../reference/cli-bundles-lifecycle.md#bundle-workspace)
and the installed CLI help. Declare the member glob at the project root and
scaffold each editable bundle in `workspace/`. Verify the identities and keep
the shared lock at the project root.
Reserve the project's configured download prefix for installed dependencies.

```bash
mkdir tabletop
cd tabletop
git init
dl bundle init tabletop --root --python --namespace your-team
```

Use `--no-python` for an asset-only bundle. In an existing project, run `dl bundle init tabletop --prefix workspace --namespace your-team` to scaffold a separate authoring directory. Choose the flags explicitly in automation. See [the init options](../reference/cli-bundles-lifecycle.md#author-and-validate).

Keep entries together when they release together. Pin independently released
assets in `deps`. For an asset-only repo, keep its model and resource paths
beside `bundles.json`. Init makes the recommended folders (`assets/<group>/<id>/`,
`scenes/`, `envs/`, `tasks/`, `collections/`, `generators/`, `licences/`): use them for
a new bundle, and keep the layout of an existing one. Give variants of one asset
a common name prefix so that a collection can select them. For a Python repo, use
this layout.

```text
tabletop/
├── src/
│   └── tabletop/
│       ├── __init__.py
│       ├── assets/
│       │   └── arm.xml
│       ├── backends/
│       │   └── mjlab.py
│       ├── sensors/
│       │   └── wrist_camera.py
│       └── tasks/
│           └── pick_block.py
├── validation_example/
│   └── load_arm.py
├── README.md
├── bundles.json
├── pyproject.toml
└── .gitignore
```

- Put the importable package, backend implementations, sensors, and package-owned assets under `src/<python_module>/`. Use a valid Python identifier derived from the bundle slug. Include package data in the wheel when Python loads it at runtime.
- Put the entry definitions in the root `bundles.json` under `entries`, keyed by slug. Keep each slug defined once. Preserve separate entry manifests when an existing catalog generates or reviews them independently.
- Declare the runtime files in `uses` and the entry dependencies in `deps`. Use `#entry` for an entry in the same release and a pinned ref for an external entry. Keep model, layer, and backend paths relative to the staged bundle root.
- Commit the source, manifest, build inputs, and README. Keep `dist/`, virtual environments, downloaded bundle directories, and generated runs out of Git. Check the scoped ignore file after init so your source remains tracked.

Next, [build and publish](publish.md) or [develop Python locally](develop.md).

## Migrate an existing checkout

Inspect `bundle.json`, `bundles.json`, and any lockfile before migrating. Review
the publish settings, entry definitions and local dependency destinations.

```bash
dl bundle migrate-manifest --help
dl bundle migrate-manifest
git status --short
git diff -- bundle.json bundles.json bundles.lock.json
```

Check that `bundles.json` now carries both sets of settings and that the existing
pins still match `bundles.lock.json`. Review the Git diff, run `dl bundle sync`
if the project has pins, and dry-run publishing if it authors a bundle.

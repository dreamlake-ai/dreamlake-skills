<!-- generated from https://docs.dreamlake.ai/bundles/use.md at 0.1.297 43814cec9; do not edit -->

# Use a bundle

## Add an entry to your project

Run this from the project where you want to open the model. This published
example ships an arm model and a Python wheel.

```bash
dl bundle add 'dreamlake/bundle-example@v1.0.0#arm'
```

The release tag resolves to snapshot 1. Open `robots/arm.xml` under
the directory that the CLI prints.

```text
my-project/
├── bundles/dreamlake/bundle-example/v1/arm/
│   ├── robots/arm.xml
│   └── bundle_example-0.1.0-py3-none-any.whl
├── bundles.json
└── bundles.lock.json
```

Commit `bundles.json` and `bundles.lock.json` and ignore the downloaded
`bundles/` tree. Use `--prefix` on the first add if your project uses a
different directory. A checkout that also publishes entries can put its
publisher settings in the same `bundles.json`.

<a id="reproduce-the-calibration-render"></a>

### Choose a model, scene, or task

Add a model when you want to load it into your own scene. Add a scene or sim
when you want the assembled setup. Add a task when you need its environment
and training code. A single entry brings the dependencies it declares.
Add a dependency separately when your app also needs its own pin for it.

### Read an entry ref

```text
your-team/tabletop@v1.0.0#pick-block:mjlab
└───────┘ └──────┘ └────┘ └────────┘ └───┘
Namespace Bundle  Release Entry      Backend
```

A release can be a snapshot number such as `@1` or a published release tag. The backend suffix selects how a task runs. Quote refs that contain `#`.

### Install Python code

If you only want to open the arm model, you can stop after `add`. To import the example, install its wheel in the environment that runs your app.

```bash
uv pip install './bundles/dreamlake/bundle-example/v1/arm/bundle_example-0.1.0-py3-none-any.whl[mujoco]'
python -c 'from bundle_example import load_model; print(load_model().njnt)'
```

If an entry ships a wheel, run `uv pip install <wheel>` in the Python
environment where your app runs. If it declares an installer, run
`dl bundle install <ref>` with the exact ref you added. Import the package
and explicitly register any tasks your app uses.

### Restore a checkout

```bash
dl bundle sync
```

Run this from a fresh checkout or in CI. Sync restores the saved pins. It reports an error if the project manifest needs a lock change.

### Upgrade an entry

```bash
dl bundle update 'dreamlake/bundle-example@1#arm'
dl bundle update 'dreamlake/bundle-example#arm' --latest
dl bundle update 'dreamlake/bundle-example#arm' --stable
```

Choose one command. An exact version selects that snapshot. Replace `1` with the snapshot you intend to adopt. `--latest` follows the latest alias. `--stable` selects the highest stable semantic release. The lockfile stores the resolved snapshot. Review the manifest and lockfile diff, test the new entry, then commit both files. Use the optional [Git diff driver](https://cli.dreamlake.ai/bundles/lifecycle#review-lockfile-changes-in-git) to show the changed pins. To roll back, revert those files and sync again.

For a download without adding a project dependency, use
`dl bundle pull <ref> -o <directory>`. To try unpublished changes in this
project, [link your local build](docs-bundles-develop.md#test-a-local-bundle-without-changing-the-lock).

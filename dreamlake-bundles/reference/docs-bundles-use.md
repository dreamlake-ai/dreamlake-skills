<!-- generated from https://docs.dreamlake.ai/bundles/use.md at 0.1.354 27fb6e9e6; do not edit -->

# Use a bundle

## Add a published model

Sign in to DreamLake with an account that can read the Bundle. From your project directory, inspect and add the MuJoCo model of the Bushel cart from snapshot 7.

```bash
dl bundle info 'fortyfive/bushel-cart@7#bushel-cart-mjcf'
dl bundle add 'fortyfive/bushel-cart@7#bushel-cart-mjcf'
```

With the default project layout, open `objects/bushel-cart-mjcf/cart.xml` under `bundles/fortyfive/bushel-cart/v7/bushel-cart-mjcf/`. Keep the downloaded tree together so the model can resolve its shared assets. This entry is an asset and is ready to open after `add`.

Commit `bundles.json` and `bundles.lock.json` and ignore the downloaded `bundles/` tree. Use `--prefix` on the first add if your project uses a different directory. A checkout that also publishes entries can put its publisher settings in the same `bundles.json`.

<a id="reproduce-the-calibration-render"></a>

### Choose a model, scene, or task

Add a model when you want to load it into your own scene. Add a scene or sim
when you want the assembled setup. Add a task when you need its environment
and training code. A single entry brings the dependencies it declares.
Add a dependency separately when your app also needs its own pin for it.

### Read an entry ref

In `fortyfive/bushel-cart@7#bushel-cart-mjcf`, `fortyfive` is the namespace, `bushel-cart` is the Bundle, `@7` pins snapshot 7, and `#bushel-cart-mjcf` selects the entry. A ref can also use a published release tag in place of the snapshot and can end with a backend suffix such as `:mjlab`. Quote refs that contain `#`.

### Restore a checkout

```bash
dl bundle sync --locked
```

Run this from a checkout with the committed manifest and lockfile. Sync restores the pinned files and reports an error if the manifest requires a lock change.

<a id="install-python-code"></a>

### Install executable entries

`add` and `sync` restore files and leave your Python environment unchanged. An entry that declares an installer requires a separate `dl bundle install <ref>`, using the exact ref you added. The installer runs publisher commands with your local privileges. Inspect the declaration and approve the code before running it. See the [Bundle security model](https://docs.dreamlake.ai/bundles/security) for the planned sandbox and approval workflow.

### Change a pin

Use `dl bundle update <ref>` with the exact snapshot and entry you intend to adopt. Review the manifest and lockfile diff, test the new entry, then commit both files. Use the optional [Git diff driver](https://cli.dreamlake.ai/bundles/lifecycle#review-lockfile-changes-in-git) to show changed pins. To roll back, revert those files and sync again.

### Download a standalone copy

```bash
dl bundle pull 'fortyfive/bushel-cart@7#bushel-cart-mjcf' -o ./cart
```

This downloads into `./cart` without recording a project dependency. To try unpublished changes, [link your local build](docs-bundles-develop.md#test-a-local-bundle-without-changing-the-lock).

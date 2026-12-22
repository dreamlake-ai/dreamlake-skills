<!-- generated from https://docs.dreamlake.ai/bundles/develop.md at 0.1.355 fb1427a57; do not edit -->

# Develop a Python bundle

A simulation consumer may load a model from disk and import its sensors or
backend from Python. Ship the files and the wheel in the same release so
the import and the model use the same calibration. During development, link
the local model files and install the Python source in editable mode so you
can test changes together.

## What gets installed?

`dl bundle init hand --python` creates a Python project with `pyproject.toml`
and a package under `src/`. Adding or syncing a bundle downloads the files
selected by its entries. A downloaded project can include its own
`pyproject.toml` and `uv.lock`. DreamLake leaves the consumer’s Python
dependencies unchanged.

To record a dependency in a uv project, run **one** of these commands from
the consumer directory. Use the actual package path or wheel filename.

| What you need | Command |
| --- | --- |
| Edit a sibling Python package and see changes immediately | `uv add --editable ../hand` |
| Use a wheel from a downloaded release | `uv add ../../bundles/lab/hand/v1/dist/hand-0.1.0-py3-none-any.whl` |

Commit the consumer’s `pyproject.toml` and `uv.lock` alongside the bundle
manifests and root `bundles.lock.json`. On a fresh checkout, run
`dl bundle sync --locked` to restore the bundle files, then `uv sync --locked`
in the consumer project. The recorded path must exist when uv runs.
Verify the import with `uv run --locked python -c "import hand; print(hand.__file__)"`.

## Install the source into your Python project

For an environment-only install, clone the [bundle-example repo](https://github.com/dreamlake-ai/bundle-example) and run the following command in the consumer’s Python environment. This leaves `pyproject.toml` and `uv.lock` unchanged.

```bash
uv pip install -e '../bundle-example[mujoco]'
```

```python file="my_project/scene_setup.py"
from bundle_example import load_model

model = load_model()
```

## Build and install hooks

| Hook | When it runs | What it prepares |
| --- | --- | --- |
| `build.preBuild` | On explicit `dl bundle build`, before uv builds the wheel | Author-side build inputs. Generate an MJCF here if the wheel needs it. |
| `install.preInstall` | On explicit `dl bundle install <ref>`, before `install.command` | Files or setup the consumer's declared install command needs. |

Hooks are argument arrays. A failing hook stops its sequence. The author
build uses the Python backend declared in `pyproject.toml`.

## Build a wheel for the release

```bash
dl bundle build . --output dist/bundle-example
```

Stage the bundle manifest and payload files alongside the wheel before
[publishing](docs-bundles-publish.md#check-and-publish). On CLI versions earlier
than 0.158.0, run asset preparation and `uv build --wheel` separately.

## Test a local bundle without changing the lock

An editable install controls Python imports. Use a bundle link when your app
also opens assets through its downloaded bundle path.

From a clean `bundle-example` checkout, run `./scripts/build_bundle.sh` to
prepare the complete payload. Then run these commands from a separate
consumer project next to that checkout.

```bash
ref='dreamlake/bundle-example@v1.0.0#arm'
dl bundle add "$ref"
dl bundle link "$ref" ../bundle-example/dist/bundle-example
dl bundle sync
```

Open the model or run your task against the local tree. The tracked pin stays
the same. When you finish, run `dl bundle unlink "$ref"` to restore the
published files. The [publishing guide](docs-bundles-publish.md#build-a-publishable-payload)
covers reviewing and releasing the candidate.

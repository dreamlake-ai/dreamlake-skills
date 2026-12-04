---
name: dreamlake-bundles
description: Initialize, author, remix, validate and publish DreamLake bundles for simulation assets and learning tasks. Find and pin entries, restore locked projects, and test local Python source or a staged release. Use for bundle workspaces, models, sensors, backends, tasks and their release payloads.
---

# DreamLake Bundles

Use this skill when a user wants to author or consume a versioned collection
of models, sensors, backends, scenes, or tasks. Use the bundle CLI for writes
and carry the exact entry ref through validation and handoff. Use `dreamlake-datasets` for
recordings, and the library and scene skills for changes to existing standalone
libraries or scenes. Use `dreamlake-cli` for CLI setup and login.

## Project manifests

Use `bundles.json` for publish settings, local dependency pins, or both.
Authoring fields such as `name`, `namespace`, and `entries` share the root
with the optional local dependency fields `refs`, `targets`, and `directory`.
Keep the generated `bundles.lock.json` with the manifest when the project has
pins. Use `dlb <command>` as shorthand for `dl bundle <command>` when installed.

Older checkouts with `bundle.json` and a separate `bundles.json` still work.
Use the [migration steps](actions/init.md#migrate-an-existing-checkout) to
unify them. Published releases can still contain the legacy `bundle.json`.

## Authoring defaults

- Scaffold new authoring work with `dl bundle init`. Keep a dedicated bundle at
  the repo root, and keep authored source separate from installed dependencies.
- Put Python modules and their runtime assets under `src/<python_module>/`.
  Define entry slugs in the root `bundles.json` and declare dependencies in `deps`.
- For an existing bundle or codebase, look for its source repository first.
  Follow the listing's source-repo link or search GitHub by the bundle name and
  owner. Verify the match, then clone the source or pull updates in an existing
  checkout. For release reproduction, check out the revision that built it.
  See [Remix](actions/remix.md) when only the published payload is available.
- Build from tracked source into a clean payload. Validate the declared entry
  closure, dry-run the push, and test the resulting release from a fresh
  consumer. Run reviewed build and install steps explicitly.

## Choose the workflow

| Goal | Open |
| --- | --- |
| Set up a new authoring repo and organize its source | [Initialize](actions/init.md) |
| Change and release someone else's bundle | [Remix](actions/remix.md) |
| Stage a payload, validate and publish a release | [Build and publish](actions/publish.md) |
| Work on an editable Python checkout or test with a bundle link | [Develop](actions/develop.md) |
| Add, restore, upgrade, or install a project dependency | [Use a bundle](actions/use.md) |
| Find an entry, browse versions, or share an exact ref | [Find and inspect](actions/search.md) |
| Download a release or an entry to a specific directory | [Pull](actions/pull.md) |
| Diagnose an undeclared file or set up closure checks in CI | [Check declarations](actions/check-and-deps.md) |
| Migrate an existing library or scene | [Migrate](actions/migrate.md) |
| Select and validate several simulation assets against measured criteria | [Select simulation assets](actions/select-sim-assets.md) |

## Canonical source

[Bundle docs](reference/docs-bundles.md) explain the product lifecycle.
[CLI lifecycle](reference/cli-bundles-lifecycle.md) and
[CLI reference](reference/cli-bundles-reference.md) describe the commands.
Check the installed CLI's help before relying on a version-sensitive command.
The docs listed in `skill.json` are the source for product behavior.

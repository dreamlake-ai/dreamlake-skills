---
name: dreamlake-bundles
description: Initialize, author, remix, validate and publish DreamLake bundles for simulation assets and learning tasks. Find and pin entries, restore locked projects, and test local Python source or a staged release. Use for bundle workspaces, models, sensors, backends, tasks and their release payloads.
---

# DreamLake Bundles

Use this skill when a user wants to author or consume a versioned collection
of models, sensors, backends, scenes, or tasks. Use the bundle CLI for writes.
For SDK-only requests check the installed SDK and [documented reads](reference/docs-bundles-reference.md#lazy-loading).
If a requested operation is unavailable, explain the gap and keep the SDK-only constraint.
Carry the exact entry ref through validation and handoff. Use `dreamlake-datasets` for
recordings, and the library and scene skills for changes to existing standalone
libraries or scenes. Use `dreamlake-cli` for CLI setup and login.

## Start from the source

- For new work, [initialize](actions/init.md) the authoring repo. Keep
  source apart from installed dependencies. For older checkouts, use the
  [manifest migration](actions/init.md#migrate-an-existing-checkout).
- For an existing Bundle, [locate its source](actions/remix.md) and match
  the release revision. Check the selected entry in isolation. Keep pins
  and the lockfile together.
- Build a clean payload from tracked files. Review the dry run. Check a
  published release in a fresh consumer. Inspect hooks before running code.

## Choose the workflow

| Goal | Open |
| --- | --- |
| Set up a new authoring repo and organize its source | [Initialize](actions/init.md) |
| Compose a scene from shared USD layers or load one saved state | [Reuse assets](actions/compose.md) |
| Change and release someone else's bundle | [Remix](actions/remix.md) |
| Stage a payload, validate and publish a release | [Build and publish](actions/publish.md) |
| Write a robot task with its instruction, checks and pictures | [Write a task](actions/write-task.md) |
| Score a policy on a published robot task, on the team's compute | [Score a policy](actions/score-policy.md) |
| Work on an editable Python checkout or test with a bundle link | [Develop](actions/develop.md) |
| Add, restore, upgrade, or install a project dependency | [Use a bundle](actions/use.md) |
| Find an entry, browse versions, or share an exact ref | [Find and inspect](actions/search.md) |
| Make a bundle or some entries public, unlisted or private | [Set who can open it](actions/visibility.md) |
| Download a release or an entry to a specific directory | [Pull](actions/pull.md) |
| Diagnose an undeclared file or set up closure checks in CI | [Check declarations](actions/check-and-deps.md) |
| Migrate an existing library or scene | [Migrate](actions/migrate.md) |
| Select and validate several simulation assets against measured criteria | [Select simulation assets](actions/select-sim-assets.md) |

## Canonical source

[Bundle docs](reference/docs-bundles.md) introduce entries and snapshots.
[CLI lifecycle](reference/cli-bundles-lifecycle.md) and
[CLI reference](reference/cli-bundles-reference.md) describe the commands.
Check the installed CLI's help before relying on a version-sensitive command.
The docs listed in `skill.json` are the source for product behavior.

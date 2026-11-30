# Select and acquire simulation assets for a task

Use this action when a task needs several assets chosen against requirements
("three cups of different sizes that this robot can pick and that fit this
bin") and acquired locally as usable USD assets. To find one entry by words,
use the [search action](search.md).

The end result is **usable, acquired assets on disk** — following pinned refs,
materializing each USD asset with its declared dependencies, and validating
each materialized USD with OpenUSD — together with a selection manifest shaped
like [the example](../assets/selection-manifest.example.json). A list of refs
alone is incomplete unless the runtime has no local pull or OpenUSD
environment (in which case record acquisition and validation as `not_run` and
never claim the assets are acquired or validated).

The search runs inside one bundle at one fixed version. Use the first surface
that is offered:

```text
built-in agent   dreamlake_bundle_search_assets
Python           DreamLakeClient().bundles.search(namespace, bundle, q, version=N)
TypeScript       dl.bundles(namespace).searchAssetPages(bundle, req)
```

Parameters, response fields, errors and paging are product facts of the
surface you use. Read them from the tool's own input schema and from
https://docs.dreamlake.ai/bundles/reference; where this page and the docs
differ, the docs win.

The same facts have different names on each surface. Read the fields the
surface actually returned; do not expect another surface's names.

| This page says | Built-in tool | SDK (raw response) |
|---|---|---|
| pinned ref | `hits[].locked.ref` | `indexedRef` (TypeScript), `indexed_ref` (Python) |
| effective hash | `hits[].locked.effectiveHash` | the effective hash field of the hit |
| ranking channels | under `ranking` | the channel fields of the response |
| indexed version | `indexed.version` | `indexed.version` |

## Search index model (v1) and status

The three search surfaces above are in development together with this action.

- **Released** behaviour is what https://docs.dreamlake.ai/bundles/reference
  describes. Until that page describes the scoped search, treat it as
  unreleased.
- **Local, unreleased** means: it works only against a local build of the
  server and the SDKs. Installing this skill does not enable it anywhere.
- **v1 search index (no LLM labeling):** When an admin enables search on a
  bundle, v1 indexes **pinned native entry metadata** and **multilingual
  embeddings** only, and publishes the new generation atomically after
  indexing succeeds (preserving the previous serving generation if a rebuild
  fails). **v1 provides no LLM labeling service** (LLM labeling is deferred to
  a later release). Do **not** request labels, pass label options, expect a
  labeler, or treat absent labels / `generated` text as an error or failure.
- At run time the test is the surface itself, not this skill's copy of the
  docs: if the tool is offered, or the installed SDK has the method, use it.
  If neither is true, say that the capability is not available in this
  environment and stop.

In neither case replace it with the global keyword search of the search
action: that search has no fixed version and no measurements. Do not call the
HTTP route by hand in place of a missing tool or method.

## Language parity (EN / ZH)

Every rule in this action — fixed pool, version pinning, one focused query per
role, evidence separation, missing-input `unknown` reporting, read-back hash
verification, pinned materialization of USD and dependencies, OpenUSD
validation, and non-overclaiming of physics, robot, or training readiness —
applies equally to English (EN), Chinese (ZH), and mixed EN/ZH tasks.

- Never drop pins, skip materialization or OpenUSD validation, or loosen
  evidence and non-claim boundaries in either language.
- v1 uses multilingual embeddings over pinned native metadata, so EN and ZH
  queries search the same pinned index. When a role query returns empty or
  sparse hits — or when embeddings did not take part — also try a concise
  query for the same role in the other language (EN ↔ ZH), keeping one role
  per query and the same pinned `version`.
- Write the user-facing report, unknowns, and scope limits in the user's
  language (EN or ZH) with equal precision. Keep machine identifiers verbatim:
  never translate pinned refs, `effectiveHash`, manifest JSON keys, `native`
  authored strings, source IDs, or local file paths.

## Steps

1. **Write down the requirements.** Object class, count, the variation wanted
   (for example different dimensions), the robot and its gripper maximum
   opening and payload, the bin or container opening, units. Take numbers
   only from the user or from a document the user gives. List every missing
   one in `task.missing` by name. Do not fill a missing number from memory of
   a robot model or from a typical bin.
2. **Fix the pool.** The pool is the list of bundles the user or the operator
   named for this task. A bundle that nobody named is not in the pool, even
   when you can read it; do not look for more bundles with the global
   search. The user's existing read access is enough: do not ask for another
   approval to search a named bundle.
   - The user gave a version (`ns/bundle@N`): that is the pool version.
   - The user gave no version: run the first search without one, take
     `indexed.version` from the response as the pool version, and continue.
     Do not stop to ask. Record in the manifest that the version came from
     the serving index.
3. **Search each pool bundle with its pool version, one query per role.**
   Split a task with several roles (for example table, cups, bin / 桌子、杯子、收纳箱)
   into one short query per role, each with its own `kind` when it applies.
   Never put several roles into one query: the ranking then blends them and
   returns none well. Do not request LLM labels. If a role query returns empty
   or sparse hits (or when embeddings did not take part), also run a focused
   query for the same role in the other language (EN ↔ ZH) before concluding
   no candidate exists. After the searches, list every role that has no
   candidate and report it as unfilled, with the queries tried. Send the pool
   `version` on every later request and every page, so that all hits come from
   one bundle version. If a request with a version the user gave is refused,
   never switch to another version on your own (see Exceptions). Use the
   caller's own session; do not put a token, a share token or a signed URL (a
   thumbnail URL is one) in a prompt, the manifest, a Memo or a log.
4. **Read enough hits.** Page until you have the candidates you need or no
   page is left. For each search, record the indexed version the response
   reports, the total, the number read, and what the response says about the
   ranking channels. A search that stopped early does not prove that no other
   entry exists: set `exhausted` to `false` and say so.
5. **Record evidence for each candidate**, keeping the sources apart:
   - identity: the pinned ref and the effective hash, copied as the surface
     returned them (see the table above);
   - `native`: what the owner authored. A license string here is the owner's
     statement, not a verified license;
   - `physicalEvidence`: copy every field, `null` included. A value without
     a stated source is not evidence: record it as unknown. When you cite a
     hit, name each of its unknown fields (for example "mass: unknown") and
     state the bounds of what is known (measured extents, up axis, and the
     `source`), so the reader sees what was and was not measured;
   - `generated`: absent in v1 because v1 provides no LLM labeling service; do
     not treat its absence as an error. If a later release returns `generated`
     text, use it for recall only — never copy a size, a mass, a material, or
     a license from it.
6. **Choose for the variation.** Compare only measured values. For "different
   dimensions", order the candidates by their measured dimensions and take
   entries that differ; put a candidate without dimensions in `notSelected`
   with that reason, or select it only if the user accepts an unmeasured
   entry. When the up axis is `null`, do not call any extent the height.
7. **Check against the robot and the bin, or say why not.** One check per
   requirement per entry, with a status:
   - `unknown`: an input is missing. Name it exactly ("gripper maximum
     opening not given", "bin opening not given", "dimensions are null").
   - `compared`: both numbers exist. State the two numbers and the result
     ("largest extent 0.09 m, stated opening 0.085 m: larger"). A comparison
     of extents is not a grasp or placement result; say so.

   Mass against payload works the same way. Nothing else is checked: see
   "Not available and non-claims" below.
8. **Read back.** Read each selected entry at its pinned ref and confirm
   that its `effectiveHash` equals the one in the hit. Use the built-in
   entry tool, `dl bundle info <pinned ref>`, or `dreamlake.bundles.resolve`
   ([Python SDK](../reference/docs-bundles-reference.md#python-sdk)); the
   field is in the entry row of
   [Read](../reference/docs-bundles-reference.md#read). If the surface you
   used does not show the hash, use another one; do not mark the entry
   verified without it. A difference stops the selection for that entry;
   report both hashes.
9. **Follow pins and materialize USD and dependencies.** Acquire every
   selected entry locally using its verified pinned ref (`ns/bundle@N#entry`,
   never `@latest` and never unpinned) so that the USD file(s) and their
   declared `uses` and `refs` closure (sublayers, references, payloads, meshes,
   materials, textures) are materialized on disk with verified BLAKE3 hashes:
   - CLI: `dl bundle pull <pinned ref> -o <dest>` (see [pull](pull.md) and
     [Delivery by prefix](../reference/docs-bundles.md#delivery-by-prefix)).
   - Python SDK: `dreamlake.bundles.fetch(ref, dest=..., lazy=False)`
     ([Python SDK](../reference/docs-bundles-reference.md#python-sdk)).
   - Browser-only caller (no local CLI/SDK): give each verified pinned entry
     link (`/:ns/bundles/:name/v/:v/entries/:entry`, see
     [Browse in the app](../reference/docs-bundles.md#browse-in-the-app)) so
     the user can use **Download asset (`.zip`)** for bounded self-contained
     models (including SimReady object models); otherwise use the CLI or
     Python SDK. Offering a link does **not** download or validate the asset:
     keep `acquisition.status: "not_run"` and `validation.status: "not_run"`
     until downloaded, unpacked, and OpenUSD-validated locally.
   - Write a lock file for the acquired set when producing a reproducible
     workspace: `dl bundle lock <pinned refs...>` or
     `dreamlake.bundles.lock(refs, path)`
     ([Lock file](../reference/docs-bundles-reference.md#lock-file)).

   Do **not** pass `--lazy` (`lazy=True`) for the final acquired assets: files
   and dependencies must be materialized on disk before validation. Do **not**
   use `--full` to hide missing `uses` declarations. A pull or lock may
   normalize `@V#e` to its
   [Displayed version](../reference/docs-bundles.md#displayed-version) `@W#e`;
   this is expected only when `effectiveHash` is identical to step 8 — any
   hash mismatch stops acquisition for that entry. Locate each entry's USD
   file(s) from the materialized manifest (`model` or entry paths) and record
   `localDir`, `usdPath`, `displayedRef`, and `lockFile` in `acquisition`.
10. **Validate materialized USD and dependencies with OpenUSD.** Before
    calling any acquired asset usable, validate the materialized USD on disk
    with OpenUSD (`pxr` and/or `usdchecker`; optionally also
    `dl bundle check <pinned ref>` from [check-and-deps](check-and-deps.md)):
    - **Stage open & structure:** Open the materialized root USD with
      `pxr.Usd.Stage.Open(usd_path)`. Confirm it opens without errors, has a
      non-empty prim hierarchy, and record `metersPerUnit`, `upAxis`, and
      default prim / geometry presence (`UsdGeom`). If stage metadata disagrees
      with `physicalEvidence`, report both without overwriting
      `physicalEvidence`.
    - **Dependency closure:** Inspect all external references with OpenUSD
      (`pxr.UsdUtils.ComputeAllDependencies` and/or layer external references
      and `Sdf.AssetPath` values). Confirm every referenced sublayer,
      reference, payload, mesh, and texture resolves to an existing file inside
      the materialized directory tree, with zero missing dependencies.
    - **On failure:** If an entry has no USD file (when USD is needed), fails
      to open in OpenUSD, or has missing dependencies, mark
      `validation.status: "failed"`, move it to `notSelected` with the exact
      error or missing path, and either replace it with the next measured
      candidate from the same pinned pool (repeating steps 8–10) or report the
      role/count shortfall honestly.
    - **If OpenUSD is unavailable:** Record `validation.status: "not_run"` with
      the reason (`pxr` / `usdchecker` not installed) and do not claim the USD
      is validated or usable.
    - **Strict claim boundary (no overclaiming):** A `passed` OpenUSD check
      proves **USD loadability and local dependency completeness only**. It
      does **not** prove physics simulation validity, robot compatibility or
      grasp/execution success, or RL/IL training readiness — even when
      `UsdPhysics` schemas are present in the stage.
11. **Write the manifest and report.** Respond in the user's language (EN or
    ZH) while keeping machine identifiers verbatim. Give for each acquired
    entry: the pinned ref (`indexedRef` in the manifest, whatever the surface
    called it), verified `effectiveHash`, materialized `localDir` and
    `usdPath`, `lockFile` (if written), the evidence, the OpenUSD validation
    result, every `unknown` check, `task.missing`, and any unfilled roles.
    Lead with what could not be decided and with any failed or `not_run`
    acquisition/validation steps. State explicitly in the user's language that
    OpenUSD validation confirms stage loading and dependency resolution only,
    not physics, robot execution, or training readiness.

## Fallback to the public NVIDIA SimReady search

Off by default. Use it only when the user or the operator approves it for
this task; record who in `external.approvedBy`. It is a way to find the name
of a public asset, not a source of assets for the task.

1. Send only generic object words ("ceramic mug"). Never send task text,
   bundle or namespace names, entry metadata, private file names or images.
   Do not use any other external or private search unless the user names it.
2. A public result is a candidate, not an entry. Look for it in the pool:
   search each pool bundle (with its `version`) for the asset ID.
3. Compare three things between the public record and what the bundle hit
   authored in `native`: the dataset with its pinned revision, the package
   name with its version, and the asset ID. Record both sides in
   `external.candidates` with one status:
   - `verified`: all three are present on both sides and equal.
   - `unverified`: a hit exists, but one of the three is missing on either
     side or differs. A hit that matches by ID alone is `unverified`: the
     same ID can name another revision or package.
   - `not_found`: no hit in the searches you ran. Name the bundles and
     versions searched and whether each search was exhausted.
4. Only `verified` continues, from step 5 above, with the bundle hit (and
   through pinned materialization and OpenUSD validation in steps 9–10); the
   measurements come from the bundle hit, not from the public page. For
   `unverified` and `not_found`, report that status and the public ID. Do not
   say that the asset is in a bundle, and do not say that it is absent: an
   unverified or unexhausted search does not show either. Do not select it
   and do not import it.

## Not available and non-claims

Say that these are not provided or not proved; do not estimate or claim them:

- **LLM labeling (deferred beyond v1):** v1 search uses pinned native entry
  metadata and multilingual embeddings only; no LLM labeling service or
  `generated` labels are provided.
- **Physics simulation validity:** contact and collision quality, mass,
  inertia, center of mass, friction/restitution fidelity, rigid-vs-deformable
  correctness, solver stability (in Isaac Sim, MuJoCo, Newton, or any other
  simulator), or runtime verification of authored `UsdPhysics` schemas.
- **Robot compatibility and execution:** gripper fit or grasp success,
  reachability, payload margin, bin or container interior size, kinematics or
  dynamics, articulation, joints and controllers, or task execution success.
- **Training and evaluation readiness:** RL/IL training readiness, policy
  convergence, sim-to-real transfer, domain randomization coverage, or visual
  realism.
- **Other gaps:** a verified license, and one search over several bundles.
  `dl bundle search` is the global keyword search, not this one.

These may come later; none is promised.

## Exceptions

| Symptom | Likely cause | Do |
|---|---|---|
| The search refuses a `version` the user gave (a conflict) | The index was built from another bundle version | Stop for that bundle. Report the requested version and the indexed one if the answer gives it. The user decides: use the indexed version, or have a namespace Owner or Admin rebuild. Do not drop `version` or change it and retry |
| The search refuses a `version` you took from `indexed.version` | A new index generation atomically replaced the serving generation during the task | Report it. Hits from two index versions must not be mixed in one manifest: start the searches of that bundle again and say so |
| No index, or the bundle is not searchable | Search is not turned on for this bundle or this server | Report it. Do not enable or rebuild an index yourself: that is the administrator's decision, and never part of this action on production |
| Labels / `generated` text absent or `labels` channel is `false` | Expected in v1: v1 provides no LLM labeling service (pinned native metadata + multilingual embeddings only) | Continue normally. Do not request labels, do not retry expecting a labeler, and do not report this as an error |
| The response says the semantic / embedding channel did not take part | Multilingual embeddings were unavailable or skipped | Record it. Search again with the asset's own words (name, source ID) and concise EN/ZH role terms before you conclude that nothing matches |
| An EN or ZH role query returns empty or sparse hits | Native metadata may be authored in the other language, or embeddings did not participate | Try a focused query for the same role in the other language (EN ↔ ZH) using the same pinned `version` before marking the role unfilled |
| A hit has no pinned ref or no `physicalEvidence` | The index was built before these fields existed | Treat both as unknown. Do not build the ref yourself for the manifest; report that a rebuild is needed |
| The response says a newer bundle version exists | The pool version is not the latest | Keep the pool version. Tell the user that a newer version exists |
| Fewer usable entries than the count | Too few measured or OpenUSD-valid candidates in the pool | Report the number found and why the others failed. Do not widen the pool yourself |
| Materialized USD has missing textures, sublayers, references, or payloads | The entry's `uses` declaration is incomplete or the asset has broken paths | Mark the entry `failed` (not usable) and report the missing paths and pinned ref. Do not use `--full` to hide it; try another measured candidate from the same pinned pool or report the shortfall |
| `dl bundle pull` or `dl bundle lock` returns an earlier version `@W#e` | `@W` is the [Displayed version](../reference/docs-bundles.md#displayed-version) where `effectiveHash` last changed | Expected when `effectiveHash` equals the read-back hash; stop if `effectiveHash` differs |
| OpenUSD (`pxr` / `usdchecker`) is not installed | The local runtime lacks OpenUSD | Record `validation.status: "not_run"` with the reason. Do not claim USD validation passed or that the asset is OpenUSD-verified |
| Caller has a browser only or runtime cannot run `dl bundle pull` / `dreamlake.bundles.fetch` (e.g. read-only built-in chat) | No local CLI/SDK or filesystem write access | Give each verified pinned entry link (`/:ns/bundles/:name/v/:v/entries/:entry`) for **Download asset (`.zip`)** on bounded self-contained models (otherwise CLI/SDK pull commands). Keep `acquisition.status: "not_run"` and `validation.status: "not_run"` — never mark an entry downloaded or validated just from offering a link |
| The user asks whether the cup fits the gripper and no robot is given | A missing input | Answer `unknown` and name the missing number |
| The user asks for the Python or TypeScript form and the installed SDK lacks the method | The SDK release does not include it yet | Report the gap. Do not switch to HTTP |

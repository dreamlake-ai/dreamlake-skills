# Select simulation assets for a task

**Status: local, unreleased.** The scoped search this action uses exists only
in a local server build. Its contract is
[the local contract](../assets/sim-asset-search-contract.md); read it first.
Before any step, check what is deployed: the offered tools, `dl bundle --help`
and the docs site. If nothing offers a search inside one bundle with a fixed
`version`, say that the capability is not available here and stop. Do not use
the global search of the [search action](search.md) in its place.

Use this action when a task needs several assets chosen against requirements
("three cups of different sizes that this robot can pick and that fit this
bin"). To find one entry by words, use the search action.

```text
POST /namespaces/<ns>/bundles/<bundle>/search
{"q": "cup", "kind": "object", "version": <N>, "limit": <n>}
```

The result is a selection manifest shaped like
[the example](../assets/selection-manifest.example.json).

## Steps

1. **Write down the requirements.** Object class, count, the variation wanted
   (for example different dimensions), the robot and its gripper maximum
   opening and payload, the bin or container opening, units. Take numbers
   only from the user or from a document the user gives. List every missing
   one in `task.missing` by name. Do not fill a missing number from memory of
   a robot model or from a typical bin.
2. **Fix the pool.** The pool is the list of bundles the user or the operator
   named for this task, each with one version: `ns/bundle@N`. Record who
   authorized each one. A bundle that nobody named is not in the pool, even
   when you can read it. If the user gave no version, read the version list
   with the search action, propose one, and wait for the answer. Do not look
   for more bundles with the global search.
3. **Search each pool bundle with its `version`.** Send the same `version` on
   every page. Use the caller's own session; do not put a token, a share
   token or a signed URL in a prompt or in the manifest.
4. **Read enough hits.** Follow `nextCursor` until you have the candidates
   you need or it is `null`. Record `total`, the number read, `indexed`,
   `semantic`, `labels` and `notes` for each search. A search that stopped
   early does not prove that no other entry exists: set `exhausted` to
   `false` and say so.
5. **Record evidence for each candidate**, keeping the three sources apart:
   - identity: `indexedRef` and `effectiveHash`, copied as returned;
   - `native`: what the owner authored. A license string here is the owner's
     statement, not a verified license;
   - `physicalEvidence`: copy all five fields, `null` included. A value
     without a `source` is not evidence: record it as unknown.
   - `generated` text helps to find candidates only. Do not copy a size, a
     mass, a material or a license from it.
6. **Choose for the variation.** Compare only measured values. For "different
   dimensions", order the candidates by `dimensionsM` and take entries that
   differ; put a candidate with `dimensionsM: null` in `notSelected` with that
   reason, or select it only if the user accepts an unmeasured entry. When
   `upAxis` is `null`, do not call any extent the height.
7. **Check against the robot and the bin, or say why not.** One check per
   requirement per entry, with a status:
   - `unknown`: an input is missing. Name it exactly ("gripper maximum
     opening not given", "bin opening not given", "dimensionsM is null").
   - `compared`: both numbers exist. State the two numbers and the result
     ("largest extent 0.09 m, stated opening 0.085 m: larger"). A comparison
     of extents is not a grasp or placement result; say so.
   Mass against payload works the same way. Nothing else is checked: see
   "Not available" below.
8. **Read back.** Run `dl bundle info <indexedRef>` for each selected entry
   and confirm that the effective hash equals the one in the hit. A
   difference stops the selection for that entry; report both hashes.
9. **Write the manifest and report.** Give the pinned `indexedRef` of each
   selected entry, the evidence, every `unknown` check and `task.missing`.
   Lead with what could not be decided. To fetch the entries, use the pull
   action with the same refs.

## Fallback to the public NVIDIA SimReady search

Off by default. Use it only when the user or the operator approves it for
this task; record who in `external.approvedBy`. It is a way to find the name
of a public asset, not a source of assets for the task.

1. Send only generic object words ("ceramic mug"). Never send task text,
   bundle or namespace names, entry metadata, private file names or images.
   Do not use any other external or private search unless the user names it.
2. A public result is a candidate, not an entry. Before you say it is
   available in a bundle, locate it in the pool: search each pool bundle (with
   its `version`) for the asset ID and check the exact match in the hit's
   `native` source IDs.
3. Compare the provenance that the bundle authored with the public record:
   dataset and its pinned revision, package name and version, asset ID. All
   that are present on both sides must be equal. Record both sides in
   `external.candidates`.
4. Located and equal: continue from step 5 above with the bundle hit; the
   measurements come from the bundle hit, not from the public page. Not
   located, or different: report "public candidate, not in an authorized
   bundle" with its public ID. Do not select it and do not import it.

## Not available

Say that these are not provided; do not estimate them: gripper fit or grasp
success, bin or container interior size, articulation, joints and
controllers, collision and friction quality, a verified license, one search
over several bundles, a CLI or SDK command for this search. They may come
later; none is promised.

## Exceptions

| Symptom | Likely cause | Do |
|---|---|---|
| `409` with a `version` | The index was built from another bundle version | Report the requested version and the indexed one if the answer gives it. Ask the user: use the indexed version as the pool version, or have a namespace Owner or Admin rebuild. Do not drop `version` and retry |
| `409` without a `version`, or `404` on a bundle you can read | No published index, or search is off on this server | Report it. Do not enable or rebuild an index yourself: that is the administrator's decision, and never part of this action on production |
| A hit has no `indexedRef` or no `physicalEvidence` | The index generation is older than the contract | Treat both as unknown. Do not build the ref yourself for the manifest; report that a rebuild is needed |
| `stale` is `true` | A newer bundle version exists | Keep the pool version. Tell the user that a newer version exists |
| `notes` is not empty, or `semantic` is `false` | A ranking channel did not take part | Record it. Search again with the asset's own words (name, source ID) before you conclude that nothing matches |
| Fewer usable entries than the count | Too few measured candidates in the pool | Report the number found and why the others fail. Do not widen the pool yourself |
| The user asks whether the cup fits the gripper and no robot is given | A missing input | Answer `unknown` and name the missing number |

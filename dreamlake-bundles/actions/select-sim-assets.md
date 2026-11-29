# Select simulation assets for a task

Use this action when a task needs several assets chosen against requirements
("three cups of different sizes that this robot can pick and that fit this
bin"). To find one entry by words, use the [search action](search.md).

The search runs inside one bundle at one fixed version. Use the first surface
that is offered:

```text
built-in agent   dreamlake_bundle_search_assets
Python           DreamLakeClient().bundles.search(namespace, bundle, q, version=N)
TypeScript       dl.bundles(namespace).searchAssetPages(bundle, req)
```

Parameters, response fields, errors and paging are product facts. Read them
from the tool's own input schema and from the owning docs:
[Built-in agent tools](../reference/docs-bundles-reference.md#built-in-agent-tools),
[Python SDK](../reference/docs-bundles-reference.md#python-sdk) and
[REST API](../reference/docs-bundles-reference.md#rest-api); the TypeScript
client is documented on docs.dreamlake.ai. The field names used below
(`version`, `indexedRef`, `physicalEvidence`, `native`, `generated`) are the
ones in development; where the docs differ, the docs win.

The result is a selection manifest shaped like
[the example](../assets/selection-manifest.example.json).

## Status: local, unreleased

The three surfaces above are in development together with this action.

- **Released** means: the fetched reference sections above list the scoped
  search, and the surface you use has it (the tool is in the offered tools;
  the installed SDK has the method). Then follow this action as written.
- **Local, unreleased** means: it works only against a local build of the
  server and the SDKs. Installing this skill does not enable it anywhere. If
  the tool is not offered and the installed SDK has no such method, say that
  the capability is not available in this environment and stop.

In neither case replace it with the global keyword search of the search
action: that search has no fixed version and no measurements. Do not call the
HTTP route by hand in place of a missing tool or method.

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
   token or a signed URL (a thumbnail URL is one) in a prompt, the manifest,
   a Memo or a log.
4. **Read enough hits.** Page until you have the candidates you need or no
   page is left. For each search, record the indexed version the response
   reports, the total, the number read, and what the response says about the
   ranking channels. A search that stopped early does not prove that no other
   entry exists: set `exhausted` to `false` and say so.
5. **Record evidence for each candidate**, keeping the sources apart:
   - identity: `indexedRef` and the effective hash, copied as returned;
   - `native`: what the owner authored. A license string here is the owner's
     statement, not a verified license;
   - `physicalEvidence`: copy every field, `null` included. A value without
     a stated source is not evidence: record it as unknown;
   - `generated` text helps to find candidates only. Do not copy a size, a
     mass, a material or a license from it.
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
   "Not available" below.
8. **Read back.** Read each selected entry at its `indexedRef` and confirm
   that its `effectiveHash` equals the one in the hit. Use the built-in
   entry tool, `dl bundle info <indexedRef>`, or `dreamlake.bundles.resolve`
   ([Python SDK](../reference/docs-bundles-reference.md#python-sdk)); the
   field is in the entry row of
   [Read](../reference/docs-bundles-reference.md#read). If the surface you
   used does not show the hash, use another one; do not mark the entry
   verified without it. A difference stops the selection for that entry;
   report both hashes.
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
4. Only `verified` continues, from step 5 above, with the bundle hit; the
   measurements come from the bundle hit, not from the public page. For
   `unverified` and `not_found`, report that status and the public ID. Do not
   say that the asset is in a bundle, and do not say that it is absent: an
   unverified or unexhausted search does not show either. Do not select it
   and do not import it.

## Not available

Say that these are not provided; do not estimate them: gripper fit or grasp
success, bin or container interior size, articulation, joints and
controllers, collision and friction quality, a verified license, and one
search over several bundles. `dl bundle search` is the global keyword search,
not this one. These may come later; none is promised.

## Exceptions

| Symptom | Likely cause | Do |
|---|---|---|
| The search refuses the `version` (a conflict) | The index was built from another bundle version | Report the requested version and the indexed one if the answer gives it. Ask the user: use the indexed version as the pool version, or have a namespace Owner or Admin rebuild. Do not drop `version` and retry |
| No index, or the bundle is not searchable | Search is not turned on for this bundle or this server | Report it. Do not enable or rebuild an index yourself: that is the administrator's decision, and never part of this action on production |
| A hit has no `indexedRef` or no `physicalEvidence` | The index was built before these fields existed | Treat both as unknown. Do not build the ref yourself for the manifest; report that a rebuild is needed |
| The response says a newer bundle version exists | The pool version is not the latest | Keep the pool version. Tell the user that a newer version exists |
| The response says a ranking channel did not take part | Vectors or labels were unavailable or not allowed | Record it. Search again with the asset's own words (name, source ID) before you conclude that nothing matches |
| Fewer usable entries than the count | Too few measured candidates in the pool | Report the number found and why the others fail. Do not widen the pool yourself |
| The user asks whether the cup fits the gripper and no robot is given | A missing input | Answer `unknown` and name the missing number |
| The user asks for the Python or TypeScript form and the installed SDK lacks the method | The SDK release does not include it yet | Report the gap. Do not switch to HTTP |

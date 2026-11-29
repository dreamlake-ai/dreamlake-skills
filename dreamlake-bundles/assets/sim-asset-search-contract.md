# Scoped bundle search for simulation assets: local contract

**Status: local, unreleased.** This page records the contract a local server
build implements. It is not deployed, it is not on the docs sites, and no CLI
command, SDK function or built-in agent tool is promised by it. When
docs.dreamlake.ai documents this route, that page wins and this file is
replaced by a `reference/` link. Installing this skill does not enable the
feature on any server.

The released search is the global keyword search in
[REST API](../reference/docs-bundles-reference.md#rest-api). It has no fixed
revision and no physical measurements, so it cannot stand in for this one.

## Request

`POST /namespaces/:slug/bundles/:name/search`, with the read access of the
bundle itself (the same rule as the other bundle reads).

| Body field | Meaning |
|---|---|
| `q` | An entry name, a source ID or natural language. |
| `kind` | Optional kind filter. |
| `mode` | Optional ranking mode. Omit it unless the user asks for one. |
| `limit`, `cursor` | Paging. `cursor` is the `nextCursor` of the previous page. |
| `version` | Optional positive integer. The index that serves the request must be the index of exactly this bundle version. If it is not, the answer is `409`. |

There is no fallback. A `409` or a missing index is never answered from
another version, and never from the global keyword search.

## Response

One search reads one index, built from one bundle version: `indexed.version`
(with `indexed.rootHash` and `indexed.generation`). `stale` says the index is
older than the latest bundle version. `semantic`, `labels` and `notes` say
which ranking channels took part. `total` and `nextCursor` say whether more
hits exist.

Each hit keeps the fields it had before (`entry`, `kind`, `title`,
`description`, `ref`, `bundleVersion`, `displayedVersion`, `effectiveHash`,
`thumbnailUrl`, `hasPreview`, `score`, `match`, `channels`, `native`,
`generated`) and adds two:

| Field | Shape | Meaning |
|---|---|---|
| `indexedRef` | `namespace/bundle@<indexed.version>#entry` | The entry at the bundle version the index was built from. |
| `physicalEvidence` | `{dimensionsM, massKg, upAxis, rigidBodyCount, source}` | Measurements read from the asset, or `null` for each one that was not found. |

`physicalEvidence` fields:

| Field | Type |
|---|---|
| `dimensionsM` | `[number, number, number]` or `null` |
| `massKg` | number or `null` |
| `upAxis` | `"X"`, `"Y"`, `"Z"` or `null` |
| `rigidBodyCount` | number or `null` |
| `source` | string or `null`: where the values were read from |

An index generation built before this contract may omit `indexedRef` and
`physicalEvidence`. An omitted field is unknown; it is not zero and not
"none".

## Two kinds of text

- `native`: authored in the bundle (tags, license and attribution strings,
  model path, source IDs, authored USD labels). It is what the owner wrote,
  not a verification of it.
- `generated`: written by a model to help recall, or `null`. It is never a
  source for size, mass, material, license or compatibility.

`thumbnailUrl` is a signed URL. It is a credential for a short time: do not
copy it into a prompt, a manifest, a Memo or a log.

## Not in this contract

No field states gripper fit, bin or container interior size, articulation,
joints, controllers, collision quality, friction, or a verified license. No
request searches several bundles at once.

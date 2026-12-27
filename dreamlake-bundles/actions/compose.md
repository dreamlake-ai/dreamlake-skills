# Reuse a model or saved state in a scene

```bash
dl bundle pull 'fortyfive/usd-laundry-examples@1#pile-a' -o one-pile
test -s one-pile/towels/scenes/pile-a.usda
test ! -e one-pile/towels/scenes/pile-b.usda
dl bundle check 'fortyfive/usd-laundry-examples@1#pile-a' --strict-usd
```

Use this public example in an empty directory for a tutorial. For a real
project start with the user's pinned entry. Check both paths from the same root. Keep the downloaded copy intact.

1. Identify the source model, the changed state and each placement. Reference
   the shared model. Keep a changed material, a deformation and a placement
   in the layers that own them. [Towel layers](../reference/docs-bundles-cookbook.md#reuse-a-towel-mesh)
2. Match every model reference to a declared dependency. Check which files
   arrive from a clean [pull](pull.md). Verify an unrelated scene stays out
   and every required [license and notice](../reference/docs-bundles-cookbook.md#share-license-files)
   arrives.
3. Test the [project and release paths](../reference/docs-bundles-reference.md#usd-paths-and-dependencies)
   separately. Run the [isolated check](check-and-deps.md). Open both placements
   and verify that a local edit changes only the intended one.
4. For saved simulator states, look for values stored twice, such as float64
   positions beside float32 `points`. Before you change the precision, agree on
   the largest acceptable error with the user. Follow
   [Store each state once](https://docs.dreamlake.ai/bundles/cookbook#store-each-state-once).
   Compare every state after rounding, repeat the intersection check, and
   compare simulator results against repeats of the exact state. Use a new
   format name and snapshot. Keep the old snapshot for readers that pin it.
5. Report the selected download and [stored bytes](../reference/docs-bundles-reference.md#storage)
   separately. For a stack, compare the lower objects before assuming only
   the top one changed. Report a simulator reset only after restoring and
   stepping it. State which checks remain open.

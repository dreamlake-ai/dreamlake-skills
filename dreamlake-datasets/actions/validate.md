# Validate the `.dreamrc` and iterate

```bash
# from a checkout of dreamlake-ai/viz-workspace, in packages/viz/
npx tsx scripts/check-dreamrc.mts ./draft.dreamrc   # samples up to two episodes (use --episodes N to widen)
```

Errors are written to be fixed mechanically — each names the offending key,
the allowed values, and the nearest registered name
(`views[2].view 'lineChart2' is not registered (did you mean 'lineChart'?)`).
Loop write → validate → fix until clean; then confirm every binding decodes
the payload you expected. One catch: a root-arranged draft (no `storage:`)
cannot resolve standalone — temporarily add a `storage:` line while
validating, drop it before upload.

For a depth overlay, compare a moving frame to its depth tile and check
left/right, scale and orientation. Seek backward, scrub across tracking gaps,
and confirm that old points and untracked joints disappear. Compare playback
with the 3D view alone and with all cameras enabled. Record any stalls and
distinguish local checks from the hosted Source.

The gallery ([reference/viz-dataset-viz-gallery.md](../reference/viz-dataset-viz-gallery.md))
is a **playground**: complete `.dreamrc` files over public data. Pick the
entry closest to the dataset, edit the YAML in the left pane, and the
render follows every valid edit — point its `storage:` at your data to
tune against the real thing.

For a multi-episode Source, open **Episodes** without a file selection.
Compare the episodes with the expected inventory through the last page.
Verify that the configured panels appear without a second search box, task
filter or card click. For multi-chart episodes, switch List/Grid in the UI
and confirm the episode membership and saved configuration stay unchanged.
For MCAP, select two different recordings in **Files** and
verify that each preview uses its own duration, frames and signal traces.
If only one file differs, check for a sibling override before changing the
shared layout. For a large recording that fails to open, inspect the actual
Range response, MCAP index and chunk sizes against the
[reader limits](../reference/viz-dataset-viz-reference.md#mcap). Keep signed
URLs out of screenshots and diagnostics.

## Reference

Fetch these when you need option-level detail — never invent keys:

- Spec — every `.dreamrc` key, defaults, errors, TypeScript API:
  [reference/viz-dataset-viz-spec.md](../reference/viz-dataset-viz-spec.md)
- Views — every view, its options, live demos:
  [reference/viz-dataset-viz-views.md](../reference/viz-dataset-viz-views.md)
- Reference — inventory kinds, payload contracts, storage drivers,
  `index.json` manifests:
  [reference/viz-dataset-viz-reference.md](../reference/viz-dataset-viz-reference.md)
- Requirements — folder recipe, shape rules, annotations, camera encoding:
  [reference/viz-dataset-viz-requirements.md](../reference/viz-dataset-viz-requirements.md)
- Templates — two annotated Hub datasets to copy:
  [reference/viz-dataset-viz-templates.md](../reference/viz-dataset-viz-templates.md)
- Architecture — why the system has this shape:
  [reference/viz-dataset-viz-overview.md](../reference/viz-dataset-viz-overview.md)
- First dataset walkthrough:
  [reference/viz-dataset-viz-start.md](../reference/viz-dataset-viz-start.md);
  package overview: [reference/viz-index.md](../reference/viz-index.md);
  full corpus: https://viz.dreamlake.ai/llms-full.txt

When the file is clean, place it at the dataset root with no `storage:` block
([connect](connect.md)), and update the folder README ([readme](readme.md)).

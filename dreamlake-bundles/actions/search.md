# Find and inspect a bundle entry

```bash
dl bundle search --robots arm
dl bundle search --scenes workcell
dl bundle browse --robots arm
dl bundle info example-lab/tabletop
dl bundle versions example-lab/tabletop
dl bundle entries 'example-lab/tabletop@v1.0.0'
dl bundle entry 'example-lab/tabletop#arm' --versions
```

Use `search` for keyword results and `browse` for a terminal picker. Each
row shows an entry ref, kind, and summary. Selecting a row prints the exact
ref. The shortcuts and picker require CLI 0.159.0. On older releases, use
`dl bundle search arm --kind robot`. In automation, read back the candidate with
`dl bundle info "$ref"`. Inspect its kind, declared files and dependencies.

Search across bundles currently matches keywords. [Search in one
bundle](../reference/docs-bundles-find-assets.md#search-in-one-bundle) is
available on instances that enable it. When the task needs measured sizes
and verified USD files, use [select simulation assets](select-sim-assets.md).

To share an entry, run `dl bundle entry "$ref"` and use its returned
`:bundle[...]` directive or app link. For a renderable model, its returned
`:viewer[...]` opens the 3D preview. Use [add](use.md) to adopt the pinned
entry or [pull](pull.md) for a one-off download.

See [read commands](../reference/cli-bundles-reference.md#read).

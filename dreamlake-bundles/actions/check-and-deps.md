# Check an entry's declared files

```bash
dl bundle check './dist/tabletop#arm'
dl bundle check "$ref"
dl bundle deps --suggest './dist/tabletop#arm' -- python /path/to/smoke.py
```

Use the staging directory when the published file paths only exist there.
`check` materializes the declared closure in a temporary directory. An
**undeclared** file exists in the bundle but falls outside the declared
closure. A **missing** file is absent from the bundle.

1. Fix the declared `uses` or dependencies for undeclared files. Fix the
   staging or referenced path for missing files.
2. If the declaration is unclear, run `deps --suggest` on Linux with
   `strace` and a command that actually loads or steps the entry. Review the
   suggested prefixes and rerun `check` against the edited manifest.
3. Add a smoke command after `--` to exercise runtime behavior beyond an
   available model compiler. It runs inside the temporary tree. Read
   `DREAMLAKE_BUNDLE_DIR` and `DREAMLAKE_BUNDLE_MODEL` to locate its inputs.
4. In CI, test the entry's closure so a full bundle checkout cannot hide a
   missing declaration. Treat a skipped simulator load as unverified and
   run the native validation separately.

See [check declarations](../reference/cli-bundles-reference.md#check-declarations).

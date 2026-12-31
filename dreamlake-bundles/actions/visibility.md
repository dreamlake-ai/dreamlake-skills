# Set who can open a bundle or its entries

```bash
dl bundle visibility example-lab/piles                          # show the settings
dl bundle visibility example-lab/piles unlisted                 # the whole bundle
dl bundle visibility 'example-lab/piles#pile-1' public          # one entry
dl bundle visibility 'example-lab/piles#pile-1' same-as-bundle  # take that setting back
```

1. Run the command without a setting and tell the user what is open now.
2. Settle with the user who should open what: everyone and search (`public`), anyone
   with the address (`unlisted`), or members only (`private`). Change only what they
   name. If everything should have one audience, set the bundle and leave its entries
   alone.
3. An entry without its own setting is the same as the bundle, also when it is added
   later. So before you open a private bundle, tell the user how many entries open with
   it, and set the ones that must stay closed to `private` first. Add `--yes` only after
   they agree.
4. Set it, and read the warnings. A file that a private entry uses stays closed for
   others, even when an open entry lists it. Name the entries, and let the user choose:
   open every entry that uses the file, or publish the file as its own entry in a new
   version and refer to it. Do not open private entries on your own to clear a warning.
5. Check as a reader from outside: signed out, open the entry page and pull the entry.
   A pull that prints `incomplete for you` is missing files.

- The command refuses entry settings while the bundle has a guest link. Ask before you
  add `--revoke-guest-link`: people who use that link lose access. A new link is possible
  when no entry has its own setting; undo with `same-as-bundle --all-entries`.
- While any entry has its own setting, other people can't download the whole bundle at
  once, only entry by entry.
- After each push, run the command again. A new entry is the same as the bundle, but if
  the push takes a private entry away, its new entries start private. One new private
  entry can close a shared file for all the others.
- An error can come after some entries were saved. Run the same command again.
- To give one person or team access through a page, use `dreamlake-artifacts`. Do not
  make a bundle public for that.
- Python: `client.bundles.set_entry_visibility(...)`. Check that the installed SDK has it.
- If `dl bundle visibility --help` is unknown, or the server says it does not support
  entry settings, report that. Do not open the whole bundle instead.

Rules: [CLI reference](../reference/cli-bundles-reference.md) and
[Bundle and entry visibility](../reference/docs-bundles-reference.md).

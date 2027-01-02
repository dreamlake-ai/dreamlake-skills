# Set who can open a bundle or its entries

```bash
dl bundle visibility example-lab/piles                          # show the settings
dl bundle visibility example-lab/piles unlisted                 # the whole bundle
dl bundle visibility 'example-lab/piles#pile-1' public          # one entry
dl bundle visibility example-lab/piles private --all-entries    # undo, in a private bundle
```

The more open of the bundle's and the entry's setting applies. An entry can be opened
further than its bundle, never hidden in an open one.

1. Run the command without a setting and tell the user what is open now.
2. Settle with the user who should open what: everyone and search (`public`), anyone
   with the address (`unlisted`), or members only (`private`). Change only what they name.
   Opening a bundle opens everything in it, in every version. To keep some entries secret,
   leave the bundle private and open the others.
3. To open an entry of a private bundle, run the command first without `--yes`. It shows
   every file that opens, also files that private entries use and files that only older
   versions have, and changes nothing. Show the user the list, name anything that looks
   secret, such as code or weights, and ask.
4. After the user agrees, run it again with `--yes`, and check as a reader from outside: signed out, open the entry page and pull the entry.

- To undo an entry, set it to the bundle's own value.
- A renamed entry starts without a setting. The command names entries that are still open
  in older versions; ask whether to undo them.
- An entry without a `uses` list cannot be opened on its own, and `--all-entries` skips it.
  Add the list and push, and do not open the whole bundle instead.
- `unknown` means that the server did not send the settings, as for a limited API token. Do
  not report such an entry as private.
- When `dl bundle push` says that a new entry is open already, an earlier entry with that
  name was opened. Ask the user whether to keep it open.
- An error can come after some entries were saved. Run the same command again.
- To give one person or team access through a page, use `dreamlake-artifacts`. Do not
  make a bundle public for that.
- Python: `client.bundles.entry_files(...)` names the files that would open, and
  `client.bundles.set_entry_visibility(...)` opens them without asking. They need
  `dreamlake` 0.79.0 or newer.
- If `dl bundle visibility --help` is unknown, or the server says it does not support
  entry settings, report that.

Rules: [CLI reference](../reference/cli-bundles-reference.md) and
[Bundle and entry visibility](../reference/docs-bundles-reference.md).

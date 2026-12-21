# Write the folder README

Every Source folder that people browse (the root, each dataset or date folder,
each folder with its own `.dreamrc`) needs a `README.md`. It is what people
read when they browse the folder in DreamLake, and what the next agent reads
before touching the data. A folder of MCAPs or videos without one says nothing
about where the data came from, which recordings are worth opening or what is
known to be broken.

Write or update it **in the same change** that uploads the data or writes the
`.dreamrc`. A README that lands later rarely lands.

```bash
dl source browse <folder> --source <name>             # what is there, and whether README.md already is
dl source download <folder>/README.md --source <name> -o ./readme-check   # existing one: update, don't replace
# edit README.md next to the data, then upload it with the data:
dl source upload ./README.md --source <name> --to <folder>
```

Facts in the README come from what you inspected (`ffprobe`, the MCAP summary,
the field inventory of [dreamrc](dreamrc.md)), never from memory or the
filename. Keep it short: a reader should know in one screen what to open.

## Template

```markdown
# <What this is, in one line>

<Two or three sentences: what was recorded or generated, by what, and why.
Say plainly if it is synthetic or simulated.>

| Recording / folder | Content | What to look at in Visualize |
| --- | --- | --- |
| [<folder or file>](<link>) | <count, duration, rig> | <the views of this folder's `.dreamrc` and what they should show> |

## Provenance
Rig or generator, software and version, date, how files were converted or
indexed, and how to reproduce them. Size and checksum for small fixed files.

## Known gaps and caveats
Dropped frames, tracking gaps, blank streams, renamed topics, with the numbers
you measured, and what a viewer will see because of them.

## License / attribution
Upstream license and required notice, or who owns the data.
```

Link each row to the folder or recording it describes; when one folder holds
several layouts (a `.dreamrc` per subfolder), say which one applies where.
Folders below the root get a shorter README of the same shape.

## Verify

- `dl source browse <folder> --source <name>` lists `README.md`; download it
  back and diff it against what you wrote.
- Open the folder in the app and check that it renders: headings, tables,
  links resolve inside the Source, no raw HTML or broken relative paths.
- Report the path and the verdict with the upload, like any other file.

## Exceptions

- Linked storage you may not write to (a public Hugging Face repo, a read-only
  bucket): propose the README text to the owner, or put it in a managed prefix
  of the Source with `dl source upload`; do not skip it silently.
- Never put credentials, signed URLs, private hostnames or personal data in a
  README; it is shown to everyone who can open the folder.

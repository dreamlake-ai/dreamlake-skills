<!-- generated from https://cli.dreamlake.ai/uploading.md at 0.202.11 5fe3a646; do not edit -->

# Uploading

`dl upload` sends a file (or a flat directory) to a Project or episode. Large
files use resumable S3 multipart uploads.

To preserve nested folders and exclude local files, see [Upload a project folder](https://cli.dreamlake.ai/project-upload).

> **Note:** `dl upload` accepts `project@namespace` for Project files and `project@namespace:episode` for episode files. To put original bytes into a Source's
> managed files, use `dl source upload` — see
> [Upload files into a Source](cli-sources.md#upload-files-into-a-source).

## A single file

```bash file="terminal"
dl upload ./clip.mp4 --episode my-robots:run-001 --to /camera/front
```

- `--episode` — the target `project[@namespace][:episode]`. The episode is
  created automatically if missing.
- `--to` — the destination path inside the episode.
- The asset **kind** (video, audio, image, …) is auto-detected from the
  extension. Override with `--type`. Unknown extensions upload as `file`.

On success it prints the BSS id and the node id.

## A folder

Point `upload` at a directory to upload every file in it (flat — top level
only):

```bash file="terminal"
dl upload ./capture/ --episode my-robots:run-001 --to /sensors --yes
```

- Junk/hidden files (`.DS_Store`, `*.tmp`, dotfiles, …) are skipped.
- `--yes` skips the confirmation prompt.
- Progress is tracked in a manifest, so re-running resumes where it left off.

## Resumable uploads

Multipart uploads checkpoint each part. If an upload is interrupted, just run
the same command again:

```text
  resuming: 1/2 done, 1 remaining
```

It asks the server which parts already landed and only sends the rest.

## Add to bindrs while uploading

`--bindr` adds the uploaded node(s) to one or more bindrs (created if they
don't exist):

```bash file="terminal"
dl upload ./clip.mp4 --episode my-robots:run-001 --to /camera/front --bindr cam-set
```

> **Note:** There is no separate `video` command — upload a `.mp4` like anything else,
> then `list --type video` and `download` it.

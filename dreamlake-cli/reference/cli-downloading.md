<!-- generated from https://cli.dreamlake.ai/downloading.md at 0.202.11 5fe3a646; do not edit -->

# Downloading

`dl download` pulls an asset out of an episode by its path.

## A single file

```bash file="terminal"
dl download --episode my-robots:run-001 --from /camera/front/clip.mp4 -o ./out.mp4
```

- `--from` — the path inside the episode (file or folder).
- `-o` / `--output` — where to write it. Defaults to the file's basename.

The file is streamed from storage with a progress indicator.

## A whole folder or episode

Point `--from` at a folder (or the episode root) to download everything under
it recursively, preserving the relative tree:

```bash file="terminal"
dl download --episode my-robots:run-001 --from /camera -o ./out/
```

This writes `./out/front/clip.mp4`, `./out/.../...`, etc.

## Listing before you download

Use `list` to see what's there:

```bash file="terminal"
dl list --episode my-robots:run-001
dl list --episode my-robots:run-001 --type video
```

`list --json` emits machine-readable output for scripting.

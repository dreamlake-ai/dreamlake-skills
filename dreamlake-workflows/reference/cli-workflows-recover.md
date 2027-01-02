<!-- generated from https://cli.dreamlake.ai/workflows/recover.md at 0.229.0 ca54989a; do not edit -->

# Recover a past session

`dl workflow recover` turns the local record of a past Claude Code or Codex
session into a workflow. Recovery does not run the commands again.

## Step 1 — Find the session

Run this on the computer that recorded the session, with Python 3.11 or later and
`dreamlake` 0.74.0 or later (`pip install -U dreamlake`). Search by words of the title:

```bash file="terminal"
dl workflow recover find bowl --kind codex
```

- `--kind` — `claude` for Claude Code, or `codex`.
- `--since` — only sessions from this date on.

## Step 2 — Preview it

Use the ID from step 1. The preview stays on your computer.

```bash file="terminal"
ns=acme
SESSION_ID=the-id-you-selected
dl workflow recover show "$SESSION_ID" --namespace "$ns" --dry-run
```

> **Warning:** Check the session, redaction counts, pictures and destination.
>   Private text can survive redaction. Pictures can contain private data.
>   The workflow keeps a history.

## Step 3 — Send it

Only after review and confirmation, repeat the command without
`--dry-run`. Open the returned link to see the recorded work.

## Options

```bash file="terminal" cli-help="workflow recover"
dl workflow recover find bowl --since 2026-01-01 --json
dl workflow recover show SESSION_ID --namespace acme --dry-run
```

- `SESSION_ID` — an ID, a unique start of an ID, or the path of a transcript.
- `--workflow` — the name of the workflow. By default it comes from the session.
- `--pictures FILE` — pictures you approved, one SHA-256 hash per line. Without it,
  the saved approval list is used.
- `--state DIR` — a private folder for the index of sessions.
- `--json` — print the result as JSON.
- `DREAMLAKE_PYTHON` — an environment variable with the path of Python, if the CLI
  cannot find the package.

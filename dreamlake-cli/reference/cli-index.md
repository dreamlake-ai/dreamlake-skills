<!-- generated from https://cli.dreamlake.ai/index.md at 0.202.11 5fe3a646; do not edit -->

# DreamLake CLI

**`dl`** is the command-line tool for the DreamLake data warehouse.
The longer `dreamlake` command remains supported for compatibility.
Upload and download assets, organize them into projects, bindrs, and
datasets, and administer organizations and teams — all from your terminal.

> **Note:** The CLI talks to a DreamLake server (REST + GraphQL) and BSS
> (big-streaming-server). It ships with two built-in environments —
> **staging** and **prod** — so you can switch targets with one command.

Use the DreamLake CLI for supported operations. Use Python or TypeScript APIs only when a required operation is unavailable through the CLI or the task explicitly requires SDK integration.

## Get started

| I want to… | Start here |
| --- | --- |
| Install the CLI | [Installation](cli-installation.md) |
| Log in and move a file end-to-end | [Quick start](cli-quick-start.md) |
| Switch between staging and prod | [Environments](cli-environments.md) |
| Upload files or folders | [Uploading](cli-uploading.md) |
| Organize data (projects, bindrs, datasets) | [Projects & data](cli-projects.md) |
| Manage an organization | [Organizations](cli-organizations.md) |
| Create or open a named tmux terminal | [Named tmux references and creation](https://cli.dreamlake.ai/host-enrollment#named-tmux-references-and-creation) |
| See every command | [Command reference](cli-command-reference.md) |

## What it does

```
your terminal                DreamLake server              BSS (storage)
─────────────                ────────────────              ─────────────

 dl upload  ──┬──▶  POST /nodes (register)
                     └────────────────────────────▶  multipart /files → S3
 dl list    ─────▶  GET /nodes/:id/contents
 dl org ... ─────▶  POST /graphql
```

| Surface | What it covers |
| --- | --- |
| **Data** | `upload`, `download`, `list` — assets in projects/episodes |
| **Resources** | `create` / `update` / `delete` for projects, bindrs, datasets, episodes, files |
| **Org & teams** | `org` and `team` — members, roles, nested teams |
| **Auth & envs** | `login`, `logout`, `profile`, `env` — multi-environment |

## Quick example

```bash file="terminal"
dl login
dl create project my-robots --public
dl upload ./clip.mp4 --episode my-robots:run-001 --to /camera/front
dl list --episode my-robots:run-001
dl download --episode my-robots:run-001 --from /camera/front/clip.mp4 -o ./out.mp4
```

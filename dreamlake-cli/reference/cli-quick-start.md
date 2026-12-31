<!-- generated from https://cli.dreamlake.ai/quick-start.md at 0.225.1 8dcdc2ad; do not edit -->

# Quick start

The [default installation](cli-installation.md) is enough for these steps.
Login does not enroll a computer or start history collection. For local
agent conversations use [Session Sync](https://cli.dreamlake.ai/session-sync). To provide compute
use [Nymph](https://cli.dreamlake.ai/nymph). Both are [optional](cli-plugins.md).

## Step 1 — Log in

The CLI ships with built-in environments and logs into **prod** by default:

```bash file="terminal"
dl login
```

A browser opens for device authorization. Approve it, and your token is
saved. Confirm:

```bash file="terminal"
dl profile
```

It prints your user and **namespace** — note the namespace, you'll use it
in targets below.

## Step 2 — Create a project

```bash file="terminal"
dl create project my-robots --description "robot captures"
```

Projects are **private by default**. Pass `--public` to share. The output
shows the project **slug** — use it in targets.

## Step 3 — Upload a file

```bash file="terminal"
dl upload ./clip.mp4 --episode my-robots:run-001 --to /camera/front
```

- `my-robots:run-001` is a **target**: `project[:episode]`.
- The episode `run-001` is created automatically if it doesn't exist.
- `--to` is the path inside the episode.

## Step 4 — List and download

```bash file="terminal"
dl list --episode my-robots:run-001
dl download --episode my-robots:run-001 --from /camera/front/clip.mp4 -o ./out.mp4
```

> **Note:** Create → upload → list → download. From here, explore
> [uploading](cli-uploading.md) (folders, resume), [projects & data](cli-projects.md)
> (bindrs, datasets), or [organizations](cli-organizations.md).

## Targets at a glance

Most data commands take a target string:

| Form | Used by | Example |
| --- | --- | --- |
| `project[@namespace]` | `--project` | `my-robots@alice` |
| `project[@namespace][:episode]` | `--episode` | `my-robots@alice:run-001` |

`@namespace` is optional — omitting it uses the effective CLI namespace. Check it with `dl namespace status`.

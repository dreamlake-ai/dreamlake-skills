# Install and authenticate

## Check what works first

First make sure DreamLake can do what the user asks: search the skills and their
`reference/` pages for it (for example `rg -n -i '<word from the request>'`).
Setup only makes documented commands work; it never adds one. If nothing
documents the request, tell the user DreamLake can't do it here, name the page
that does if a reference names one, and offer no install or sign-in.

Check before the first DreamLake step in a session, and again when a step fails
with a missing command, a sign-in error or a network error. Never stop at
"DreamLake is not available": match what you see below, help the user fix it,
then continue the task.

If DreamLake MCP tools are in your tool list, call `whoami`. If you can run
commands on the user's computer, run:

```bash
command -v dl || ls "$HOME/.local/bin/dl"
dl auth status
env | grep '^CODEX_SANDBOX'
```

| You see | Do |
| --- | --- |
| `whoami` answers and the task has an MCP tool | Use the MCP tools; install nothing. |
| You run in claude.ai, the Claude app or ChatGPT, not on the user's computer | Use the MCP tools, or [connect them](#connect-the-mcp-tools). Do not install the CLI in this chat: it cannot reach the user's account. For a task only the CLI can do, give the user the commands for their own terminal, or suggest Claude Code or Codex. |
| No `dl` and no `~/.local/bin/dl` | [Install the CLI](#install-the-cli). |
| `~/.local/bin/dl` exists but `dl` is not found | Call it by that full path; a new terminal finds `dl` ([PATH setup](../reference/cli-installation.md#ssh-commands-and-other-noninteractive-shells)). |
| `dl auth status` says `Not signed in`, or a command returns 401 | Run `dl login` yourself in the background and give the user the printed link to approve; nothing changes until they approve. |
| `CODEX_SANDBOX_NETWORK_DISABLED=1`, or `CODEX_SANDBOX` is set and you see `DreamLake is unreachable`, `ENOTFOUND` or `Operation not permitted` | Codex's sandbox blocks it, not DreamLake. Give the user both fixes from [In Codex](#in-codex): `/permissions` > **Full Access**, or restart with `codex --dangerously-bypass-approvals-and-sandbox`. |
| MCP tools are missing, or `whoami` asks for sign-in | [Connect them](#connect-the-mcp-tools). |

When something is missing, answer in this shape: one sentence on what is
missing; the fix as copy-paste commands or exact clicks for the user's app;
one sentence offering what you can do yourself, such as installing the CLI or
starting the sign-in.

### Install the CLI

```bash
curl -fsSL https://dl.dreamlake.ai/install.sh | bash
dl login
```

- Offer this in one sentence and wait for a yes, unless the user already asked
  you to install or set up DreamLake.
- `dl login` prints a sign-in link, opens it in the browser and waits until
  the user approves. When you run it, run it in the background, give the user
  the link, and check `dl auth status` once they approve. Without a browser,
  such as over SSH, add `--no-browser`.
- `dl init` chooses agents, scope and automatic updates, and installs skills for
  those agents. Skip it when the skills came with a plugin: the agent would get
  a second copy. `dl auth env list` shows the deployments.
- On Windows, use the PowerShell command in [installation](../reference/cli-installation.md).

### In Codex

Codex runs commands in a sandbox. `CODEX_SANDBOX_NETWORK_DISABLED=1` means the
sandbox has no network; it also blocks the writes outside the workspace that
installing and signing in need.

- If you can request escalated permissions, rerun the same command with them and
  say why in one sentence.
- Otherwise give the user two ways: type `/permissions`, choose **Full Access**,
  confirm, and ask again; or quit and start Codex without the sandbox:
  `codex --dangerously-bypass-approvals-and-sandbox`.
- Don't ask the user to edit `~/.codex/config.toml`.

### Connect the MCP tools

Open the [plugin guide](../reference/docs-plugin.md), find the section for the
app you run in (Claude Code, Codex, Claude or ChatGPT), and give the user its
sign-in command or steps exactly as written. After signing in, the user starts
a new Claude Code or Codex session so the tools load. For other clients, see
[MCP](https://docs.dreamlake.ai/mcp).

## Resolve an existing resource

Use the target command's help to check whether it offers terminal search.
When guiding a person, use the picker for an unknown ID. If a newly created
item is absent, refresh once and verify the namespace and selected ID. For
scripts and agents, use the scoped list API or JSON output and supply the
resolved identifier explicitly. Do not infer a target from the first name
match. Keep the connection name with resources from different servers.

## Commands, deployments and accounts

Use `dl` for new commands. If the command is missing or conflicts with another
program, follow the [installation guide](../reference/cli-installation.md#the-dl-and-dlb-commands)
and use the supported `dreamlake` command until resolved. Keep existing package,
configuration, service, and process-management identifiers unchanged.

Built-in deployments keep separate tokens. Check `dl auth env --help` for
switching and custom deployment setup. Do not assume the active environment is
production. See [installation](../reference/cli-installation.md) and
[environments](../reference/cli-environments.md).

"Your saved login is for … and is not sent to …" (CLI 0.215.0, Python 0.73.0) means that
`--remote`, `--url` or `DREAMLAKE_REMOTE` names another server than the login. Nothing was
sent. Do what the message says: log in there, or set `DREAMLAKE_API_KEY` to a token of that
server. If the user did not mean another server, unset `DREAMLAKE_REMOTE`. Never pass the
output of `dl auth token` to another server.

For saved accounts, refresh, logout, token retrieval or default namespace work,
check the installed version and open the relevant help first. These procedures
require CLI **0.140.0+**; an updated skill alone does not upgrade the binary.

```bash
dl --version
dl auth --help
dl auth status
dl auth profiles list
dl namespace --help
dl namespace list
```

Use the user's profile and namespace names. Choose the saved login before
selecting its resource scope. For repository work, inspect namespace status from
the working directory and choose local or global scope to match the request:

```bash
dl auth switch work
dl namespace use fortyfive --local
dl auth status
dl namespace status
```

For a global account preference, inspect and use
`dl namespace use acme-robotics --global`. For automatic scope, omit the scope
flag and inspect the resulting
source path. In scripts and agents, supply the namespace name; leave the
interactive picker to a user in a terminal. To remove a selection, inspect
`dl namespace reset --help` and reset the requested scope. Confirm the resulting
namespace and source with status and a read-only operation from the intended task.
If status reports a managed namespace, use that effective selection. When the
repository supplies the effective namespace, use its configuration within the requested task; do not add an enrollment step or a
separate approval gate for each write. Preserve explicit namespace arguments
the user supplied. If a selection is denied, inspect
membership and the effective identity; do not substitute another account or
namespace to make the operation succeed.

For login, refresh, removal, token export or Git integration, open that action's
help (`dl auth login --help`, `dl auth refresh --help`, `dl auth logout --help`,
`dl auth token --help`, or `dl auth setup-git --help`) and perform only the
requested action. Keep credentials out of status reports, transcripts and saved
notes. Check status after changing saved authentication. Do not infer that a
DreamLake login authenticates GitHub or authorizes changes to Git credentials.

To log in from CI or a script, use [API tokens](api-tokens.md); never copy the
output of `dl auth token` there.

For an SDK-only request, use that SDK's documented profile or namespace API
and check its installed version; do not silently change the CLI's active profile.
For details, follow [authentication](../reference/cli-auth.md),
[repository configuration](../reference/cli-dreamrc.md),
[environments](../reference/cli-environments.md) and the
installed command help. Before using bundled authentication or namespace
reference text, check its recorded source version. If it predates CLI 0.140.0,
do not use its global-only defaults or reset guidance for repository scope;
use installed help and the published docs for the installed version. Reference
pages update only after docs publication and the next reference sync.
Handle resource moves, identity changes or GUI session changes only when
requested. If a command is missing, use the documented upgrade path; do not
invent hidden binding files or substitute unrelated credential changes. For a
requested `.dreamrc` edit, preserve its other fields and comments and verify the
effective source afterward; keep credentials out of repository configuration.

For offline setup in a script, use `dl init --agent codex`. To install another
skill from the release, name it explicitly, for example
`dl skill install dreamlake-memos --agent claude --global`. Review local edits before
using `--force`. See [agent skills](../reference/cli-skills.md).

On a managed machine, start with `dl auth identity` and
`dl machine self`. Machine mode supports granted host/project metadata
reads; other APIs require personal identity. `dl login` uses the existing
device flow without altering machine credentials. Explicitly select personal
access with `dl --identity user profile`. Do not copy user tokens into
machine configuration. See [machine authentication](../reference/cli-machine-auth.md).

CLI 0.56.0 and later support quiet product-analytics opt-out with
`dl telemetry disable --quiet` or `DREAMLAKE_TELEMETRY=0`. See
[product analytics](../reference/cli-analytics.md) for scope and limitations.

## Optional CLI tools

```bash
dl plugin list --json
dl plugin info NAME --json
dl plugin doctor --json
```

1. [Identify the installation](../reference/cli-plugins.md#check-what-you-have)
   and check the requested command's `--help`. Keep external tools with
   their existing installer and preserve pins. Use the user's original
   CLI channel for a missing plugin command.
2. For an explicit install, follow [version selection](../reference/cli-plugins.md#install-and-select-a-version).
   Install only the named tool, then verify its path, version and status.
   Stop there for installation alone. A login, skill update or resource link
   never authorizes a background service, machine enrollment or upload.
3. For an [update](../reference/cli-plugins.md#update-independently) check
   active jobs and transfers first. Report selection and running version
   separately. Never restart an occupied node for a version check.
4. For [removal](../reference/cli-plugins.md#remove-one-tool) check service
   state and preserve local progress. Require explicit approval to purge.
   Recheck other plugins and leave independent installs intact.
5. On a validation error retain the last working version. Follow
   [troubleshooting](../reference/cli-plugins.md#troubleshooting) and report
   the blocked step without suggesting an unverified download. If directory
   access is the problem, verify ownership and ask before changing permissions.
   Preserve shared paths and never apply a recursive change.

Keep an existing compute identity when working with Nymph. Confirm the
exact enrollment before editing access, and verify the running service
separately. Never grant history collection to diagnose compute access.

Use CLI 0.86.1+ for named Nymph enrollments. Version 0.86.0 could ignore a
subcommand enrollment selector and mutate the default profile; upgrade before
grants, revocations, configuration edits or restarts of a named enrollment.

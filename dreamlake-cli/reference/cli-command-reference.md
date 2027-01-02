<!-- generated from https://cli.dreamlake.ai/command-reference.md at 0.229.0 ca54989a; do not edit -->

# Command reference

Run `dl --help` to list installed command groups, then `dl <command> --help` for subcommands and options. For Harbor registry entries, worker jobs and trial queries, see [Run released Harbor tasks](https://cli.dreamlake.ai/benchmarks).

## Search for an identifier

In a terminal, check the command's help for **Terminal search**. On supported
commands, omit the last required identifier or pass `'?'` to open a picker.
Quote `'?text'` to start with a filter, especially in zsh. Supply an explicit
identifier for automation. A new name, a request ID or a secret is never a search.

```bash
# search_for_an_identifier.sh
dl connection show '?research'
dl provider show '?slurm' --namespace my-team
dl memos read '?release' --namespace my-team
```

```bash
# search_for_an_identifier.sh
dl connection show "$CONNECTION_ID" --json
dl provider show "$PROVIDER_ID" --namespace my-team --json
dl memos read "$MEMO_ID" --namespace my-team --json
```

Type to filter the current rows, use ↑ and ↓ to move, and Enter to select.
Ctrl-U clears the filter. Escape cancels. A missed search retries once after
you pause. Press Ctrl-R to reload in place if a matching row has changed.
Every new picker starts with a fresh listing. Piped commands and JSON output
skip the terminal UI. Use `--plain` on lists that offer it to keep a table in
the terminal.

## Optional tools

| Command | Guide |
| --- | --- |
| `dl plugin list`, `info`, `version`, `install`, `update`, `uninstall`, `doctor` | [Signed releases and independent updates](cli-plugins.md) |
| `dl nymph` | [Compute, service lifecycle, policy and jobs](https://cli.dreamlake.ai/nymph) |
| `dl session-sync` or `dl ss` | [Local scan, consent, incremental sync and migration](https://cli.dreamlake.ai/session-sync) |
| `dl dreambot` or `dreambot` | [Assistant](cli-installation.md#dreambot) |

## Collection defaults and help

Collection groups that show `Default: … list` in their help accept listing
directly on the parent. For example, `dl hosts --all` is equivalent to
`dl hosts list --all`. Parent help combines the listing options and the
available subcommands; explicit `list --help` remains focused on listing.

```bash cli-help="hosts"
dl hosts
dl hosts --all
dl hosts -h
dl hosts list -h
```

The same convention applies to agents, Memos, tasks, sessions, jobs, pipelines,
workflows, runnables, run configurations, sources, connections, organizations,
teams, artifacts, scenes,
libraries, provider/storage/queue definitions, provider registrations,
service accounts, queues, infrastructure stacks, layouts, installed skills,
Vault metadata, ownership transfer requests, and nested groups whose help identifies a default list action. For Harbor,
use the explicit commands `dl benchmarks list` (benchmark releases), `dl benchmarks distributions list` (registry packages) and `dl benchmarks jobs list`.
`auth env` also lists saved login environments. Groups without a `list`
operation retain their existing behavior.

Required list scopes still apply: for example, `dl providers NAMESPACE`
and `dl infra --project PROJECT` supply the same scope as their explicit
`list` forms. Optional list arguments work too, such as `dl tasks PREFIX`.
When a value matches a subcommand name, use explicit `list` to disambiguate it.
List options apply to the default listing; other subcommands keep their own
options and validation. Existing scripts using explicit `list` continue to work.

This convention is available in CLI 0.76.0 and later. Earlier releases require
explicit `list`.

## Host inventory

`dl hosts list [prefix]` browses verified online hosts in a terminal. Use
`namespace`, `namespace/group` or `namespace/group/host` for an exact scope.
Add `--all` for every connection state. Choose `--plain` for a printed page
or `--json` for structured output. A prefix, `--page` or `--page-size` enables
pagination in JSON. Without these, `dl hosts list --json` returns all pages.
See [Host browsing and status](https://cli.dreamlake.ai/host-enrollment#list-and-inspect-hosts).

## Named tmux terminals

| Command | What it does |
| --- | --- |
| `tmux new [name] --host <selector>` | Create a new named tmux session; never attach on a name conflict |
| `tmux open <reference>` | Attach only to the exact existing named reference |
| `tmux list --host <selector>` | Read cached enrolled-host tmux metadata |
| `tmux resolve <reference>` | Resolve cached metadata without creating or attaching |

These actions also exist under `hosts tmux`. See
[Named tmux references and creation](https://cli.dreamlake.ai/host-enrollment#named-tmux-references-and-creation)
for capability requirements, request UUID retries, the matching command palette
syntax and `:tmux[...]` directives. The compatibility command `tmux HOST
--session NAME` retains its original create-or-attach behavior.

## Auth & environments

| Command | What it does |
| --- | --- |
| `login [--env <name>]` | Log in (device flow, or `--token`). Built-in envs: `staging`, `prod` |
| `logout` | Log out of the active environment |
| `profile` | Show the current user and active environment |
| `auth env list` | List logged-in environments (`*` = active) |
| `auth env use <name>` | Switch the active environment |
| `auth env remove <name>` | Forget a saved environment |

## Vault import

| Command | What it does |
| --- | --- |
| `vault add -p <prefix> -n <name> --stdin --request-id <id>` | Create or replace with `--if-match`; retain ID for uncertain response recovery |
| `vault add -p <prefix> -n <name> --stdin --env <VARIABLE>` | Create from stdin and save the variable name `vault get --to-envs` exports; the value is never an argument |
| `vault get -n <path> [-n ALIAS=<path>] --to-envs [--env-prefix <p>]` | Emit `export` lines named by the saved `--env`, or by `ALIAS`; wrap in `eval "$(…)"` |
| `vault add -p <prefix> -n <name> --stdin --expires-in 90d` | Relative retrieval expiry (`s`, `m`, `h`, `d`, `w`); `--expires-at` takes an exact UTC timestamp and `--no-expiry` clears one |
| `vault write-status --request-id <id>` | Authenticated metadata receipt for an identified write |
| `vault import --ssh -p <prefix> [--config <file>]` | Empty checklist, explicit profile/key selection and destination review |
| `vault import --ssh -p <prefix> --dry-run` | Metadata discovery; no private-key reads or vault calls |
| `vault import --ssh -p <prefix> --json --select <item>` | Explicit noninteractive upload; repeat `--select` for more items |
| `vault import --pass-otp -p <prefix> --dry-run --store <directory>` | Redacted OTP preview only; no upload |
| `vault import --pass-otp -p <prefix> --store <directory> --select <path>` | Selected OTP creation; HOTP inactive by default (0.16+) |
| `vault otp -p <prefix> -n <name> [--to-json]` | Owner-only code retrieval (CLI 0.13.0); Python `client.vault.otp(name, prefix=..., to_json=...)` |
| `vault otp -n <name> --activate --counter-owner dreamlake --if-match <revision>` | Activate inactive HOTP without generating a code (0.16+) |
| `vault otp -n <name> --request-file <private-path>` | Issue/recover HOTP using one immutable request intent |
| `vault list -p <prefix> [--include-deleted]` | Complete metadata list through bounded pages |
| `vault list -p <prefix> --limit 50 [--cursor <cursor>]` | One metadata page and nextCursor |
| `vault unbind --binding-id <id> --entry-id <id> --entry-revision <revision>` | Release an exact retention reference; does not revoke remote SSH access |

See [Vault operations](cli-vault-operations.md) for the 0.16 commands and paired Python 0.13 examples.

Choose exactly one of `--ssh` or `--pass-otp`. Ordinary `--pass` is reserved and rejected.
For an API key, pipe from `pass` into `vault add --stdin --env`; see
[Third-party API keys](cli-vault-api-keys.md) for the naming convention and retrieval.
Legacy `vault ssh sync` and `vault pass sync --otp` remain compatibility aliases.

See [Selected SSH import](cli-ssh-sync.md) for file restrictions, revisions and partial retries.

## Data

| Command | What it does |
| --- | --- |
| `project upload [directory] --project <project@namespace> [--to <folder>] [--dry-run]` | [Upload a directory tree](https://cli.dreamlake.ai/project-upload) with `.dlignore` exclusions |
| `upload <path> --episode <t> --to <p>` | Upload a file or folder (resumable); `--bindr`, `--type`, `--yes` |
| `download --episode <t> --from <p> [-o <out>]` | Download a file, or a folder/episode recursively |
| `list --episode <t> [--type <k>] [--json]` | List assets in an episode |
| `list project [--json]` | List projects in your namespace |
| `list episode --project <t>` | List episodes in a project |
| `list bindr --project <t>` | List bindrs in a project |
| `list dataset --project <t>` | List datasets in a project |

## Resources

| Command | What it does |
| --- | --- |
| `create project <name> [--public] [--visibility <v>]` | Create a project (private by default) |
| `update project <slug> [--name] [--description] [--visibility] [--tags]` | Update a project |
| `delete project <slug> [--yes]` | Soft-delete a project: resources kept, files inaccessible, slug freed; no restore |
| `create bindr <name> --project <t> [--episode <glob>] [--yes]` | Create a bindr (episode members) |
| `update bindr <name-or-id> --project <t> [--add <glob>] [--remove <glob>]` | Add/remove episodes |
| `delete bindr <name-or-id> --project <t>` | Delete a bindr |
| `create dataset <name> --project <t>` | Create a dataset (bindr members) |
| `update dataset <name> --project <t> [--add <glob>] [--remove <glob>]` | Add/remove bindrs |
| `delete dataset <name> --project <t>` | Delete a dataset |
| `delete episode <name> --project <t> [--yes]` | Hard-delete an episode + its files |
| `delete file <path> --episode <t> [--yes]` | Hard-delete a file (or folder) |

## Declarations & versions

See [Declaration collections](cli-collections.md).

| Command | What it does |
| --- | --- |
| `declare <file...> [--collection <n>] [--if-exists ok\|fail] [--dry-run]` | Create head rows from JSON/YAML; the collection is inferred from the payload |
| `runnable list [--kind <k>] [--module <m>]` | List runnables (`udf` \| `session` \| `agent`) |
| `runnable show <name>` | One runnable, with its full 64-char `latestVersion` and global path |
| `runnable version push <name> --source <file> [--signature <file>]` | Register a version; the key **is** `sha256(source)` |
| `runnable version list <name>` | Versions, newest first (source is not included) |
| `runnable version show <name> [version] [--at <ref>] [--source-only]` | One version; `version` is optional and defaults to `latest` |
| `runnable import <name> [--at <latest\|prefix\|sha256>] --out <dir>` | Fetch source + signature + `PINNED.json`, pinned to one version |
| `runconfig list [--provider <n>] [--host-key <hk>]` | List run configs, or the ones with the same host key |
| `runconfig show <name>` | One run config, runtime and extras in full |

> **Warning:** `-v, --version` is declared on the root program and Commander resolves a root
> option from any descendant, so `runnable import <name> --version <sha256>`
> prints the CLI version and **exits 0 having imported nothing**.

## Agents

See [Agents](cli-agents.md).

| Command | What it does |
| --- | --- |
| `agents create [name] --prompt <text>` | Declare an agent from an inline prompt |
| `agents create [name] --file <path>\|-` | …from a Claude agent file, or stdin (heredoc) |
| `agents create [name] --edit` | …from a scaffold opened in `$EDITOR` |
| `agents create … --tools <csv> --model <id>` | Constrain the tool set and the model |
| `agents create … --allow/--ask/--deny <rule>` | Permission rules (repeatable) |
| `agents create … --arg 'name:type!'` | A typed prompt argument; every `{{ placeholder }}` needs one |
| `agents create … --run-config <n> --queue <n>` | Attach a machine by reference |
| `agents create … --dry-run` | Resolve, validate and print — send nothing |

## Lakeshore resources

See [Lakeshore resources](https://cli.dreamlake.ai/lakeshore). Substitute `storage` or `queue-def` for
`provider` — the five verbs are identical.

| Command | What it does |
| --- | --- |
| `provider create --name <n> --kind <k> [--config <j>] [--secret <j>]` | Create a row; `--kind` is required |
| `provider create --file <path> [--if-exists ok]` | …from JSON/YAML; `ok` makes a 409 a success |
| `provider list [--kind <k>] [--page <n>] [--page-size <n>]` | List rows in a namespace |
| `provider show <name\|id>` | One row, `config` included |
| `provider update <name\|id> [--config <j>] [--secret <j>] [--clear-secret]` | Update; `--config` **replaces** wholesale |
| `provider delete <name\|id> [--yes]` | Soft-delete; without `--yes` on a non-TTY it cancels, rc 0 |

## Provider lifecycle

See [Provider lifecycle](cli-provider-lifecycle.md). Every one of these takes
`--json` and reports a `status` plus a `nextAction`.

| Command | What it does |
| --- | --- |
| `provider create -n <name> --provider <vendor> [--continue]` | Scaffold `.dream/providers/<name>/` and scan for unresolved decisions |
| `provider plan -n <name>` | `init` + `validate` + `plan`. Applies nothing |
| `provider apply -n <name> --yes` | Apply. **This spends money** |
| `provider connect -n <name> [--host user@host]` | Start a daemon on the result under the best supervisor available |
| `provider status -n <name>` | Recompute the phase from the world |

## Fabric

See [Code snapshots](cli-snapshot-launch.md). To run a Python function on a remote machine, use
a [function run](https://docs.dreamlake.ai/lakeshore/function-runs).

| Command | What it does |
| --- | --- |
| `snapshot [--server <url>] [--namespace <slug>]` | Archive this tree, upload it, register it; prints the snapshot id |
| `launch <script>` | [Switched off](cli-snapshot-launch.md); the service answers `HOST_EXECUTION_REMOVED` |

## Sources

See [Sources](cli-sources.md).

| Command | What it does |
| --- | --- |
| `source list` | One page of sources in a namespace |
| `source create <name> [--description <text>]` | Create an empty managed-only source (owner only) |
| `source import` | Import an external source (S3, Hugging Face) |
| `source browse [path] --source <n> [--dirs] [--files] [-r] [-0]` | List paths in the resolved view, one level by default; `--dirs`/`--files` filter |
| `source stat <path> --source <n>` | One exact path in the resolved view, with metadata and origin layer |
| `source fetch <path> --source <n>` | Mint a short-lived public download URL for one file |
| `source download <path> --source <n> [-o <dir>] [-r]` | Write bytes to local disk |
| `source upload <path> --source <n> [--to <prefix>] [-r]` | Upload into the managed layer; **silently replaces** existing managed paths |
| `source metadata` | Rename a source, or change its description |
| `source delete-object` | Delete one managed object (immediate, physical) |
| `source delete-prefix` | Queue a recursive delete of one managed directory |
| `source external-set` / `external-remove` | Attach or replace / detach a source's external layer (the provider is untouched) |
| `source enable` / `disable` | Enable (configuration validated first) or disable a source |
| `source check-access` | Probe a source's upstream (changes nothing) |
| `source editors` / `editor-add` / `editor-remove` | List, grant or remove per-source Editors |
| `source references` | Which projects and bindrs organize this source |
| `source share` / `share-off` / `shares` / `shares-remove` | Turn a share link on or off, list or remove admissions |

## Libraries

Asset libraries — a plain directory of 3D assets, searchable per asset.
Guide: [docs.dreamlake.ai/libraries](https://docs.dreamlake.ai/libraries/).

`--embed` shells out to the `dreamlake` Python package and must produce
vectors from the same model as the server's query encoder (**SigLIP2**,
`open_clip/ViT-B-16-SigLIP2/webli`), or the server ignores them and search
stays keyword-only — by design, with no error. `dreamlake` 0.25.0 and later
default to SigLIP2, so a current toolchain needs no flag; `--model siglip2`
pins it explicitly, and `--model clip` is the legacy escape hatch that
yields a keyword-only library here. The push prints the encoder it used
(`vectors: … (open_clip/ViT-B-16-SigLIP2/webli, 768-d)`) and warns when
that is not the space DreamLake queries — upgrade with
`pip install -U "dreamlake[embed]"`, or pass `--model siglip2`. Verify with
`library info <ns>/<name>` — `semantic` must be `true`.

Discovery labels each asset's `kind` from its files: MJCF and URDF by
sniffing the XML, `mesh`/`image` from a single model or image file, and
`splat` either from a single `.ply`/`.splat`/`.spz`/`.ksplat` or from a
compressed-splat **directory** — `meta.json` plus its WebP planes
(`format: sog`), or `lod-meta.json` with one set per node subdirectory
(`format: lod`). The `format` reaches the manifest, which is what selects
the 3D viewer in the web app. A `dreamlake.yml` `kind:`/`format:` still
overrides detection.

| Command | What it does |
| --- | --- |
| `library push <dir> [--namespace <ns>] [--library <n>]` | Push a directory as a library (assets discovered by convention, sha256-diff incremental); `--thumbnails`, `--embed`, `--model <name>`, `--dry-run`, `--verify` |
| `library push <dir> --force` | Override the drift guard — without it, push refuses to delete assets added remotely since this directory last registered |
| `library pull <ns>/<name> [--asset <id>] [-o <dir>] [--json]` | Materialize files, hash-verified and incremental — byte-identical local files are skipped, a non-empty directory is synced (extras never deleted); `--all` adds platform artifacts |
| `library list [--namespace <ns>] [--all] [--json]` | Libraries in a namespace, or every visible library |
| `library search <query> [--library ns/a,ns/b] [--json]` | Per-asset search, one line per hit + `N of T hits · semantic on\|off` footer; filters `--kind --category --tag --license --limit --offset` |
| `library stat <ns>/<name> [--asset <id>] [-o <dir>] [--json]` | Freshness check against a local directory — `up-to-date` (rc 0) / `stale` / `absent` (rc 1); transfers no bytes, and an unchanged revision reuses the locally cached manifest (`--verify` re-downloads) |
| `library info <ns>/<name> [--asset <id>] [--json]` | Library summary (facet counts, size, semantic) or one asset's decision card (files, bytes, digest, effective license); `--verify` bypasses the local manifest cache |
| `library add <ns>/<name> <path> [--id <id>] [--title …] [--replace] [--dry-run] [--json]` | Add ONE asset to a remote library, no full local copy needed; `--replace` updates an existing id in place |
| `library rm <ns>/<name> <assetId…> [--dry-run] [--json]` | Remove assets remotely (the server reclaims their files); refuses to empty a library |

## Scenes

See [Scenes](cli-scenes.md).

| Command | What it does |
| --- | --- |
| `scene push <dir> [--name] [--entry] [--type] [--visibility] [--thumbnail <png>]` | Push a directory as a new scene version (unchanged files are not re-uploaded); `--thumbnail` sets the cover image |
| `scene push <dir> --push-layers \| --allow-local` | Push a composed scene whose stack still references local layers — see [Scenes](cli-scenes.md) |
| `scene create <dir> [...]` | Push the FIRST version — fails if the name already exists |
| `scene list [--namespace <ns>] [--json]` | List scenes in a namespace |
| `scene pull <name>[@<version>] [-o <dir>] [--force]` | Download a version, hash-verified |
| `scene compose [stack] [-o <dir>] [--force]` | Materialize a layered stack (`dreamlake.layers.json`) into a runnable scene directory (needs `pip install "dreamlake[compose]"`) |
| `scene delete <name> [--permanent]` / `scene restore <name>` | Soft-delete / restore; `--permanent` purges storage |

## Experiments

See [Experiments](cli-experiments.md). Native run commands require a server with native
Experiments enabled and both `--namespace <slug>` and `--project <slug>`.

| Command | What it does |
| --- | --- |
| `experiments workspaces` | List verified eligible managed Dash workspaces |
| `experiments binding` | Inspect the current binding and revision |
| `experiments connect <workspace>` | Preview a unique slug or stable ID; apply requires stable ID, `--instance-id`, `--apply`, and `--expected-revision` |
| `experiments disconnect` | Preview local detachment; apply requires `--apply --expected-revision`, retaining remote data |
| `experiments runs list` | List native project runs, with cursor pagination |
| `experiments runs create <key>` | Create or recover a native run by stable key |
| `experiments runs log <id> <message>` | Append one log entry |
| `experiments runs archive <id>` / `experiments runs restore <id>` | Hide or restore a native run without deleting data |
| `experiments runs show <id>` / `experiments runs status <id> [status]` | Show a run, or read or set its status |
| `experiments runs update <id>` | Change a run's `--description` or `--tags` |
| `experiments runs params get\|set\|delete <id>` | Read, merge (`--data`) or delete run parameters |
| `experiments runs metrics list\|rows\|append\|stats\|metadata` | List metrics, page rows, append points, show stats, edit metadata |
| `experiments runs logs read\|append <id>` | Read filtered log pages or append entries |
| `experiments runs files list\|get\|upload\|download\|update\|delete` | Manage run files; downloads are checksum-verified |
| `experiments runs tracks list\|create\|append\|read` | Time-indexed tracks; `read` exports json, jsonl, parquet (Arrow IPC) or mcap |

## Skills

See [Agent skills](cli-skills.md).

| Command | What it does |
| --- | --- |
| `skill list [--local] [--remote] [--refresh] [--json]` | The skills catalog — from the server's registry when logged in, else the embedded snapshot — and whether each is installed at project or global scope |
| `skill read <name> [--file <path>] [--local] [--remote] [--json]` | Print one file of a skill (`SKILL.md` by default) with the bundle's tag and commit; `--json` has the fields of the agent's `dreamlake_skills_read` |
| `skill install [name] [--global] [--dir <path>] [--force]` | Copy one into `.claude/skills/`; refuses to overwrite without `--force` |

## Artifacts

| Command | What it does |
| --- | --- |
| `artifact push <file> [--title] [--kind] [--id]` | Push a new version; kind is auto-detected from the extension |
| `artifact push <file> [--visibility <v>] [--share]` | Make it public, or issue a `?share=` token |
| `artifact list [--namespace <ns>] [--json]` | List artifacts in a namespace |
| `artifact search [query] [--scope me] [--kind] [--limit] [--cursor] [--json]` | Search titles, IDs and tags a page at a time |
| `artifact delete <id> [--yes]` | Soft-delete (restorable) |
| `artifact delete <id> --permanent` | Purge storage and catalog — irreversible |
| `artifact restore <id>` | Restore a soft-deleted artifact |

## Workflows

| Command | What it does |
| --- | --- |
| `workflow live list / show / watch / start / append / send / pause / resume / stop / export` | [Stream a live graph and follow changes](https://cli.dreamlake.ai/workflows/live) |
| `workflow find / attach / status / detach` | Show a local Claude Code or Codex session on a canvas while it works |
| `workflow allow / disallow` | Allow sessions on this computer to be shown in a namespace, or take that back |
| `workflow recover find / show` | Find, preview or send a redacted local Claude Code or Codex run |
| `workflow push <file> [--name]` | Validate a WorkflowSpec v1 and push it as a new version |
| `workflow list` / `workflow show <name>` | List workflows / show one |
| `workflow update <name> [--description] [--tags]` | Update metadata |
| `workflow delete <name> [--yes]` | Soft-delete (version history survives) |
| `workflow push-run <name> <file>` | Send one run-trace snapshot |
| `workflow watch-run <name> <file> [--interval <s>]` | Send snapshots until the run finishes |

## Pipelines

| Command | What it does |
| --- | --- |
| `pipeline create <name> [--file <p>] [--message <m>]` | Create a pipeline; `--file` also creates the first version |
| `pipeline list` / `pipeline show <name>` | List pipelines / show one |
| `pipeline update <name> [--file] [--rename] [--tags]` | New version, or metadata changes |
| `pipeline delete <name> [--yes]` | Soft-delete (version history survives) |
| `pipeline version list <name>` | List versions, newest first |
| `pipeline version show <name> <hash>` | Full version data (JSON) |
| `pipeline node list <name> <hash>` | Nodes in a version, with state |
| `pipeline node show <name> <hash> <node>` | One node (JSON) |
| `pipeline node state <name> <hash> <node> --status <s>` | Write back execution state |
| `pipeline workspace host --dist <p>` | Host a bundle, get a `page_url` |
| `pipeline workspace upload --workspace-id <id> --dist <p>` | Replace a workspace's contents |

## Organizations

| Command | What it does |
| --- | --- |
| `org list` / `org show <slug>` | List your orgs / show one |
| `org create <slug> [--name] [--description]` | Create an org (you become OWNER) |
| `org update <slug>` / `org delete <slug>` / `org leave <slug>` | Manage an org |
| `org member list <org>` | List members |
| `org member add <org> <user> [--role]` | Add a member (by email/name) |
| `org member role <org> <user> --role <r>` | Change a member's role |
| `org member remove <org> <user> [--revoke-direct-project-grants]` | Remove a member (org OWNER only); optionally delete their direct grants on the org's Projects |
| `org rule list <org>` | Show who may add hosts, launch machines, and change or run CI/CD |
| `org rule set <org> <action> [--provider <ns/name> \| --repo <owner/name>] [--allow-team <t>] [--deny-user <u>] [--deny-team <t>]` | Set one rule (org OWNER); replaces the whole rule |
| `org rule remove <org> <action> [--provider <ns/name> \| --repo <owner/name>]` | Remove one rule (org OWNER) |

## Teams

| Command | What it does |
| --- | --- |
| `team list [<org>] [--archived]` | Teams in an org, or all your teams including guest teams; `--archived` for archived teams |
| `team show <org> <team>` | Show a team (your role and permissions, members, sub-teams) |
| `team create <org> <team> [--visibility] [--parent]` | Create a team (you become OWNER; nested via `--parent`) |
| `team update <org> <team> [--name] [--slug] [--description] [--visibility]` / `team leave <org> <team>` | Edit (including renaming the slug) or leave a team |
| `team archive <org> <team>` / `team restore <org> <team>` | Archive a team (reversible; grants nothing while archived) or restore it |
| `team delete <org> <team>` | Permanently delete a team (owner authority) |
| `team member list <org> <team>` | List members, including guests |
| `team member add <org> <team> <user> [--role]` | Add a member (`owner\|admin\|maintainer\|member`); an org owner adding an outsider also adds them to the org |
| `team member role <org> <team> <user> --role <r>` | Change a role |
| `team member remove <org> <team> <user>` | Remove a member or guest |
| `team guest invite <org> <team> <email>` | Invite an outside collaborator to one team without org membership (never host/SSH access through team grants) |
| `team guest list <org> <team> [--status]` / `team guest revoke <org> <team> <id\|email>` | Manage a team's guest invitations |
| `team guest inbox` / `team guest accept <id>` / `team guest decline <id>` | Your guest invitations |

## Terminal sessions

See [Terminal sessions](cli-sessions.md). Requires CLI 0.74.1+ and matching API and terminal gateway deployments.

| Command | What it does |
| --- | --- |
| `sessions targets` | Discover authorized targets and exact enrollments |
| `sessions list` / `sessions show ID` | Read saved descriptors |
| `sessions --prefix TEXT [--archived include] [--page-size N]` | Your sessions whose title starts with TEXT |
| `sessions create --target ID --cwd PATH --codex-session UUID` | Save without executing; discover or explicitly pin `--enrollment` |
| `sessions resume UUID --target ID --cwd PATH` | Save/find and attach interactively; `--json` saves only |
| `sessions open ID` | Reattach in this terminal; Ctrl-] detaches |

## The CLI itself

See [Installation](cli-installation.md).

| Command | What it does |
| --- | --- |
| `install [target] [--no-modify-path]` | Install or re-install under `~/.local`; configure the selected shell unless opted out |
| `self-update [target]` | Update the CLI to a channel or exact version. Manage [plugins](cli-plugins.md) separately |
| `doctor` | Print install and auto-update diagnostics |
| `-v, --version` | Print the version and exit — **root only**; passing it to a subcommand exits 0 without running it |

> **Note:** `<t>` is a target string: `project[@namespace]` for `--project`, or
> `project[@namespace][:episode]` for `--episode`. `@namespace` defaults to
> your own.

## Unreleased prefix KMS policies

`vault kms show`, `preview --key`, `activate --key --request-id`, and `status <request-id>` use an explicit personal `--prefix` for policy operations. Activation requires an operator-approved key reference and an empty prefix. [Paired CLI/Python usage](cli-vault-kms.md).

## Library immutable-generation compatibility

When the server requires Library upload protocol 2, `library push`, `library add`
and `library rm` publish a complete immutable generation. Unchanged local files
are uploaded into that generation; retained remote files and generated artifacts
are streamed through a private local cache rather than left pointing at an old
mutable prefix. This costs more upload traffic than the legacy differential
path, but an old cleanup can never delete a newly published generation.

The CLI negotiates the server's upload capabilities before writing. It uses the
legacy path only when the server explicitly allows it or the older server has
no capability endpoint. A v2 failure, missing required session support or unknown
capability response never downgrades to a legacy write. No new command flag is
needed. The server floor is independently gated and must not activate before a
compatible CLI and reader fleet are accepted.

Re-run the same command after interruption. The private local journal keeps the
stable session key, exact full-content fingerprint, prepared multipart plans and
completed-part ETags. The CLI reads authoritative per-session file presence
before retrying; it does not treat 412 or NoSuchUpload as success. Lost register
acknowledgements resolve through the durable session receipt. Expired sessions
start a fresh unique generation automatically. A changed source or a revision
conflict cannot rebase an existing session or fall back to the old protocol.
Local upload snapshots prevent concurrent source edits from changing the bytes
already planned for that session. Successful publication removes signed plans
and temporary snapshots; ordinary generated-file caches retain their existing
cache behavior. A previous publication receipt records its own published
revision, even if another writer has already advanced the current library.

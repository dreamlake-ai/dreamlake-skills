<!-- generated from https://cli.dreamlake.ai/dreamrc.md at 0.213.0 dc94cac2; do not edit -->

# The .dreamrc reference

The [Project upload guide](https://cli.dreamlake.ai/project-upload) covers `projectUpload.project` and `projectUpload.to` in the upload directory.

`.dreamrc` has existing consumers with different schemas. This reference indexes
them without reinterpreting visualization fields as launcher options or scene
composition. New registration fields are implemented in this change; release
availability must be verified separately.

## Repository namespace

**CLI 0.140.0+, Python SDK 0.58.0+.** The root `namespace` field selects the
DreamLake workspace for this repository. It is separate from provider placement and the
`LAKESHORE_NAMESPACE` control-plane scope, and does not contain credentials. Use Lakeshore **0.5.4+** when the same
file also configures compute: older releases can forward the root `namespace`
as a launcher extra.

```yaml file=".dreamrc"
# Default workspace for this repository
namespace: fortyfive
```

For commands that resolve an implicit namespace, precedence is:

1. Explicit command/API namespace or namespace-qualified target.
2. The server's assigned default when [managed mode](cli-auth.md#remote-managed-namespace-defaults) is enabled for this login.
3. `namespace` in the nearest project `.dreamrc`.
4. The active profile's global default.
5. The signed-in account's personal namespace.

Discovery starts in the current directory and walks toward the nearest `.git`
boundary or home directory. It uses the nearest project `.dreamrc` within that
boundary; a home `.dreamrc` is not the global namespace store. When local configuration is consulted, a discovered file
without `namespace` inherits the profile default, rather than searching another
ancestor file. Other `.dreamrc` consumers retain their own discovery rules. An explicit local
read without a project file reports how to create one. Malformed local YAML or
an invalid namespace reports an error; `--global` bypasses that file.

| Scope | Read | Write with `namespace use` or `namespace reset` |
| --- | --- | --- |
| Automatic | Local field when set, otherwise global/personal fallback | Existing project `.dreamrc`; otherwise active profile's global default |
| `--local` | Require a project file; inherit global/personal when its field is unset | Nearest project `.dreamrc`, or create at the nearest Git root/current directory |
| `--global` | Ignore project `.dreamrc` | Active profile's global default only |

```bash file="terminal"
dl namespace use fortyfive --local
dl namespace use acme-robotics --global
dl namespace status
dl namespace reset --local
dl --global hosts list
```

For ordinary resource commands, `--local`/`--global` must precede the command,
as in `dl --global hosts list`. Namespace commands and `auth status` also accept
the scope flag after the command.

Omit the name in an interactive terminal to choose from the membership-verified
picker. It writes directly to the same destination as a named selection. In
scripts or agents, provide a name explicitly. `namespace status` shows the effective source, selected config file and profile
default separately so you can distinguish repository scope from account
preferences.

Local writes preserve unrelated YAML fields and comments. Local reset removes
only `namespace`; the file remains usable by its other consumers. A committed or
copied `.dreamrc` intentionally selects that workspace when opened, without a
hidden binding file. The current identity and server still enforce resource
access, and namespace selection cannot grant membership. Login credentials and
saved profiles always remain global. See [Authentication](cli-auth.md) for commands and
SDK entry points.

## Cluster for Python functions

**CLI 0.209.0+, Python package `dreamlake-lakeshore` 0.6.4+.** The root `compute` field names the
connection that this project's Python [function runs](https://docs.dreamlake.ai/lakeshore/function-runs)
use, as `<namespace>/<connection>`:

```yaml file=".dreamrc"
compute: acme-robotics/production
```

`dl lakeshore use acme-robotics/production --local` checks your access and writes this line;
`dl lakeshore reset --local` removes it. An empty `compute:` is the same as none. The file is found
in the same way as for `namespace`, and the two fields do not depend on each other. See
[Choose the cluster](https://cli.dreamlake.ai/lakeshore-connections#choose-the-cluster-for-your-python-functions).

## Registration fields

| Field | Type / rule |
| --- | --- |
| `repo` | Optional repository declaration; `name` and `remote` required together. |
| `repo.name` | Nonempty registry name. |
| `repo.remote` | Credential-free HTTPS or SSH Git remote; pointer only. |
| `repo.snapshot.commit` | Full 40-hex commit or 64-hex capture digest. |
| `repo.snapshot.backend` | `s3` or `github`. |
| `repo.snapshot.archive_key` | Existing object key or pinned GitHub ref. |
| `repo.snapshot.storage_name` | Required S3 storage name. No credentials. |
| `udfs[]` | Definition list; names unique across UDFs and agents. |
| `udfs[].name` | Dotted registry name. |
| `udfs[].entrypoint` | Python `module:function`; declared, not imported during upload. |
| `udfs[].source` | Relative UTF-8 source file inside manifest root, at most 512 KiB. |
| `udfs[].projects` | Optional existing project slug list; stored affiliation. |
| `agents[]` | Agent definition list. |
| `agents[].name` | Dotted registry name. |
| `agents[].source` | Relative Markdown file with YAML frontmatter and prompt body. |
| `agents[].projects` | Existing project slugs; overrides frontmatter projects when supplied. |

See the [complete upload example](cli-runnable-upload.md) and [agent frontmatter](cli-agents.md).
The SDK compatibility change keeps `repo`, `udfs`, and `agents` out of launcher
kwargs. Older SDK versions may forward unknown root keys as extras; use a build
containing that change before combining execution and registration fields.

## Execution fields

The SDK config lookup is explicit path, `$DREAMRC`, nearest ancestor `.dreamrc`,
then home `.dreamrc`. The new registration command takes one explicit manifest
path, defaulting to `.dreamrc` in the current directory; it does not inherit a
home manifest.

A [function run](https://docs.dreamlake.ai/lakeshore/function-runs) reads a mode only when your
code asks for it: `@dls.udf(config=dls.load_config().mode("gpu"))`. The queue is always set in
`@dls.udf(queue="…")`.

| Field | Meaning |
| --- | --- |
| `default_mode` | Named default mode; SDK default `local`. |
| `modes`, legacy `mode` | Mapping of names to runtime configurations. |
| `providers` | Tagged launcher declarations: SSH, EC2, GCE, SLURM, Kube. Launcher-specific kwargs are open. |
| `queue` | Default queue of `dl launch`, which is [switched off](cli-snapshot-launch.md). Function runs do not read it. |
| `backend` | Runtime backend, e.g. local or fabric. |
| `server` | Execution endpoint. |
| `tags` | Placement/worker matching requirements. |
| `resources` | What the function needs, as a mapping, e.g. `{gpu: 1, cpu: 8, memory: 32GiB}`. |
| `env` | String environment mapping. No tokens or passwords: they are stored with the run and [other people can read them](https://docs.dreamlake.ai/lakeshore/function-runs#who-can-see-your-runs). |
| `timeout_s` | Time limit of a run, in seconds. |
| `provider` | Named provider reference. |
| `run_setup` | Ordered commands before every run, e.g. `pip install -q einops`. No tokens here either. |
| `dreamlake.remote` | Destination API for in-run artifacts. |
| `dreamlake.project` | Artifact project destination. |
| `extras` | Open provider/launcher kwargs. |

**Removed in `dreamlake-lakeshore` 0.6:** `runner`, `image`, `host_setup`, `docker` and `kube`.
Functions always run in a container that the platform manages. A submit and `dls.load_config()`
stop with an error that names the field; delete it. See
[what to use instead](https://docs.dreamlake.ai/lakeshore/function-runs#change-from-the-older-options).

Runtime fields may appear in a named mode or at the root per the existing SDK
contract. Provider-specific open fields cannot have a closed global enum;
validate them against their provider's schema. See the
[owning SDK config](https://github.com/dreamlake-ai/dreamlake-lakeshore/blob/main/dreamlake/lakeshore/config.py).

## Code capture fields

| Field | Default / meaning |
| --- | --- |
| `code.exclude` | Function runs only, without `mounts`: send the whole project except these patterns, e.g. `[/docs/, "*.ckpt"]`. |
| `code.mounts[]` | Required when `code` is supplied, unless `code.exclude` is used. |
| `code.mounts[].local_path` | Source file/directory, relative to `.dreamrc`; supported env/home expansion. |
| `code.mounts[].target` | Relative unpack destination; default depends on mount count/type. No meaning for function runs, where every folder keeps its original path. |
| `code.mounts[].pypath` | `false`; adds destination to PYTHONPATH. A function run needs it only for imports by a computed name. |
| `code.mounts[].files` | `worktree` or `tracked`. |
| `code.mounts[].exclude` | Exclusion patterns. |
| `code.mounts[].exclude_from` | Relative file containing exclusion patterns. |
| `code.mounts[].exclude_vcs` | `true`; omit VCS internals. |
| `code.mounts[].include` | Paths inside directory mounts; default `["."]`. This is file selection, not configuration imports. |
| `code.workdir` | Working directory inside mounts; default first mount target. |
| `code.max_archive_mb` | Compressed archive ceiling; default 100 MiB. |
| `excludes`, `also_excludes`, `max_archive_mb` | Legacy repository-archive controls used by the existing snapshot path; not substitutes for the `code` block. |

[Function runs](https://docs.dreamlake.ai/lakeshore/function-runs) and
[`dl snapshot`](cli-snapshot-launch.md) read the `code` block. A function run without it sends the
whole project. See the
[full capture bounds](https://github.com/dreamlake-ai/dreamlake-lakeshore/blob/main/docs/code-mounts.md).
Dataset dependencies use their own `datasets.yaml` list; automatic Source mounting
remains separate from manifest validation.

## Visualization and scenes

Charts and Source views use `.dashrc`. A `.dreamrc` still works there, and is read
first when a Source has both. Compute settings stay in `.dreamrc`.

A dataset visualization file uses `version: 1`, optional `name` and
`storage`, required `dataset`, and required `views`. It is validated by the
visualization package, not the execution SDK. Its complete schema is indexed in
[visualization configuration](cli-dreamrc-visualization.md).

Scene composition uses `dreamlake.layers.json`, independently from `.dreamrc`:
see [scene upload and composition](cli-scenes.md). Scene-layer references and XML
includes are not UDF config imports. Existing configurations remain valid.

## Imports, includes, and layers

No shared `.dreamrc` import/layer resolver is provided by the new registration
command. YAML anchors work within a file; they are not cross-file imports.
Do not claim scene composition semantics apply to execution or visualization.

Before adding a common resolver, specify layer order, map merges, list replacement
versus extension, field origins, include-relative paths, cycles, missing inputs,
and authorized remote references. Capture all inputs and resolved output with
hashes and provenance. Changes to an include after capture must not change an
old snapshot. Until then, unsupported composition keys must fail explicitly on
registration rather than silently disappearing.

<!-- generated from https://cli.dreamlake.ai/environments.md at 0.223.0 6f255798; do not edit -->

# Environments

The CLI can target multiple DreamLake deployments. It ships with two
**built-in** environments — `staging` and `prod` — so you never type their
URLs. Saved login profiles keep independent tokens and namespace defaults.
Switching profiles does not log you out of the others.

**CLI 0.139.0+:** a profile is a saved login, an environment is its deployment,
and a namespace is the resource scope. For example, a `work` profile can use
`prod` and default to `fortyfive`; `acme-robotics` can be another namespace
available to the same signed-in account. Selecting either namespace keeps
your identity and permissions unchanged. See [Authentication](cli-auth.md) for the
complete command guide.

## Log into a built-in environment

```bash file="terminal"
dl login --env staging
dl login --env prod
```

`dl login` prints the complete authorization link with the code in its
query parameters. Open that link to authorize without copying the code manually,
including when using `--no-browser` on a remote machine. The code is also shown
as a fallback if prompted.

No `--url` / `--bss` needed — the URLs are baked in. `dl login` with
no `--env` re-authenticates the active environment, and falls back to `prod`
when nothing is logged in yet.

## Saved profiles and environments

```bash file="terminal"
dl auth login --env prod --profile work
dl auth profiles list
dl auth switch work
dl auth status
```

Use separate profile names when saving multiple accounts on the same deployment.
`dl login` remains an alias for `dl auth login`. Existing environment names such
as `prod` and `staging` remain valid profile names, and the earlier commands
continue to work:

```bash file="terminal"
dl auth env list           # show logged-in envs (* = active)
dl auth env use prod       # switch — no URLs, no re-login
dl auth env remove staging # forget a saved env
```

> **Note:** These lived at `dl env ...` before v0.6; the top-level `env` command
> is a compatibility alias for `dl scene` (see [Scenes](cli-scenes.md)). For login switching,
> update scripts to `dl auth env ...`.

Every command then targets the active environment — **and so does the
Python SDK**: switching writes the token and server to `~/.dreamlake`,
the same files `dreamlake-py` resolves its connection from. One switch
moves both tools for subsequent connection resolution. Already-created SDK
clients should be recreated after a switch. `dl auth status` shows the saved
profile, effective connection, identity and default namespace separately.

The `*` in `auth env list` marks the environment your commands will *actually*
hit, not just the last one you selected — if a `DREAMLAKE_*` env var is
overriding the connection, or the files were edited by hand, the star
disappears and a memo explains why.

## Select the default CLI namespace

**CLI 0.140.0+:** save a repository default in `.dreamrc`, or a global default for
the current login profile:

```bash file="terminal"
dl namespace list
dl namespace use fortyfive --local
dl namespace status
dl hosts list
dl hosts list --namespace acme-robotics
dl namespace use acme-robotics --global
dl namespace reset --local
```

With an explicit namespace, `dl su` also saves the selection. Put its scope flag before `su`:

```bash cli-help="su"
dl --local su fortyfive
dl --global su acme-robotics
```

With `dl namespace use`, omitting the name opens a picker in an interactive terminal; scripts and agents
supply the name. Use the actual namespace name; `personal` is not a special
alias. Selection verifies membership using the current account, without changing
identity, permissions, resources or the GUI workspace.

An explicit `--namespace` or namespace-qualified target wins for that invocation.
If [managed mode](cli-auth.md#remote-managed-namespace-defaults) is on, the CLI checks
the remote policy next. With no managed assignment, the resolver uses the nearest project `.dreamrc` root
`namespace`, the profile's global default, then the personal namespace. Existing
commands that require an explicit namespace still require one.

Without scope flags, selection writes to an existing project `.dreamrc`, or the
global profile when no project file exists. `--local` creates the file at the
nearest Git root/current directory when needed. `--global` ignores local scope.
A local file without `namespace` inherits the global default on reads; automatic
writes still target that file. See [`.dreamrc`](cli-dreamrc.md#repository-namespace) for
discovery boundaries and reset behavior. Status reports the effective source, selected config file and profile default
separately.

Switching profiles restores each profile's global default but leaves repository
configuration unchanged. The global default is bound to the saved connection;
a repository's YAML selection is intentionally portable. Access is enforced by
every resource route, so revoked membership causes an access error rather than
a silent switch to another namespace. Credentials remain global.

**Python SDK 0.58.0+:** implicit namespace resolution reads the same project
`.dreamrc` and shared global defaults. Explicit namespace arguments still win.

The browser-compatible TypeScript client never reads local files: pass a namespace
to `createClient`, or select one through its verified namespace API. That default
belongs to the client instance. Node programs can explicitly use the separate
`/auth` module for local/global shared state. See [Authentication](cli-auth.md) for API
examples. Built-in agent `/su <namespace>` remains a separate conversation-scoped
selection.

## Custom / self-hosted environments

Define a custom environment once with its URLs, then switch by name forever:

```bash file="terminal"
dl login --env dev --url https://dev-api.example.com
dl auth env use dev
```

> **Warning:** The device-flow auth server must be the one your target API trusts. The
> built-ins set this automatically (staging uses `staging-auth.vuer.ai`,
> prod uses `auth.dreamlake.ai`). For a custom env on a non-default auth server,
> pass `--auth <url>`. A mismatch fails token exchange with
> `No matching key found in JWKS`.

Installed CLI versions and saved profiles that use `auth.vuer.ai` can continue to sign in. The verification page opens at `auth.dreamlake.ai`. Existing production tokens and profile files continue to work.

## Overrides and storage

Resolution order (high → low): **flag → env var → `~/.dreamlake` → prod**.
For one-off commands you can override the active env:

| Setting | Env var |
| --- | --- |
| Server URL | `DREAMLAKE_REMOTE` |
| Token | `DREAMLAKE_API_KEY` |
| Web app URL (receipt `open:` links) | `DREAMLAKE_WEB_URL` |

The saved login goes only to the server it was saved for. To use another server for
one command, give its token too:

```bash
DREAMLAKE_REMOTE=https://api.example.com DREAMLAKE_API_KEY=<its token> dl bundle list
```

Without that token the command stops before it sends anything, and says how to log in
there. After `dl login --env <name> --url <url>`, `dl auth env use <name>` switches
between servers.

The effective connection lives in two files shared with the Python SDK
(all `chmod 600`):

| File | Contents |
| --- | --- |
| `~/.dreamlake/tokens.json` | the active token (`dreamlake-token` slot) |
| `~/.dreamlake/config.json` | `remote_url`, cached personal `namespace`, optional connection-bound `default_namespace` and `default_compute`, `device_secret` |

`login`, `auth switch` and `auth env use` rewrite the active token, server and
global namespace selection from the same saved profile; they do not rewrite
repository `.dreamrc` files.

`~/.dreamlake/auth.yml` additionally caches saved profiles. The legacy `envs`
key is retained for compatibility; each entry can name its deployment and
store an independent namespace default and [cluster for Python
functions](https://cli.dreamlake.ai/lakeshore-connections#choose-the-cluster-for-your-python-functions). Switching restores the saved connection
without a new device-flow login:

```yaml file="auth.yml"
current: work
envs:
  staging: { server, auth, namespace, token }
  work: { server, auth, namespace, token, environment: prod, defaultNamespace: fortyfive, defaultCompute: acme-robotics/production }
```

## Receipt web links

Successful `scene`, `artifact`, `workflow` and `share` commands print an
`open:` URL into the web app. The CLI derives it from the active server
URL. For the known deployments:

| Deployment | API server | Web app |
| --- | --- | --- |
| prod | `api.dreamlake.ai` | `dreamlake.ai` |
| staging | `staging-api.dreamlake.ai` | `staging.dreamlake.ai` |

Any other server maps conservatively: a leading `api.` label is stripped
(`api.example.com` → `example.com`); everything else — localhost, a custom
deployment — is printed unchanged rather than guessed. Set
`DREAMLAKE_WEB_URL` to print a different web origin (a trailing slash is
trimmed); it beats every derivation above.

> **Note:** The automatic `staging-api.dreamlake.ai` → `staging.dreamlake.ai` mapping
> is introduced in CLI 0.37.1. On 0.37.0 and earlier, staging receipts print
> the API host instead — set `DREAMLAKE_WEB_URL=https://staging.dreamlake.ai`
> there; the override works in every released CLI.

## Shared login contract (v1)

Every DreamLake client that reuses this login (the DreamLake CLI, `ml-dash`
with `--backend native` or its managed mode, and the Python SDK)
follows the same rules on `~/.dreamlake`. Clients other than the SDK may
override the directory for tests only.

| File | Role |
| --- | --- |
| `auth.yml` | saved profiles under the compatibility `envs` key: connection, identity and optional `environment` / `defaultNamespace` / `defaultCompute` (YAML, `chmod 600`) |
| `tokens.json` + `config.json` | the *projection*: the one connection every reader uses (`dreamlake-token`; `remote_url`, `namespace`) |

- **Login** saves the login under its profile name in `auth.yml`, makes it
  `current`, and projects its connection. `--env` selects the deployment;
  `--profile` selects the saved login name.
- **Logout of a profile** (default: `current`) removes it from
  `auth.yml`. If the projection still holds that profile's server and
  token, the client projects the new `current` profile, or clears the
  projection when none is left. Clearing deletes the token slot,
  `remote_url`, `namespace`, `default_namespace` and `default_compute`, and keeps
  other keys such as `device_secret`. Other saved profiles are unchanged.
- **Orphan projection**: a logout with no saved environment clears a
  projection that another client wrote without saving it, so a logout always
  stays logged out.
- Nothing is revoked on the server; a token copied elsewhere stays valid
  until it expires.

```bash cli-help="logout"
dl logout --env staging
```

> **Note:** State previously lived at `~/.config/dreamlake`. The first run of a newer
> CLI moves it into `~/.dreamlake` automatically — logins survive, nothing
> to redo.

## Optional Nymph setup after login

The login consent and local overview require CLI **0.86.0 or newer** and the
companion Nymph **0.1.32 or newer**. These are source requirements; do not treat
an older installed release as supporting this flow.

After successful interactive device login, the CLI offers an optional background
service with a default **No** response:

```text
Enable Nymph background service?
Supports uploads, command execution and other tools; access permissions are managed separately. [y/N]
```

Enter, No and cancellation leave service and access settings unchanged. Token
login, noninteractive stdin/stdout and CI do not prompt. Use `login --no-nymph`
to skip the offer. Existing local instances are shown for review; login does not
register a second daemon or automatically migrate a legacy installation. To
convert one yourself, see [Convert a standard enrollment](#convert-a-standard-enrollment). Setup
failure does not undo successful authentication.

```bash cli-help="nymph"
dl nymph
dl nymph --json
```

`dl nymph`, `dl nymph access show` and `dl nymph config` only read files on this
computer. In CLI 0.167.0 and later they need no saved login, so they also
work on a host that was enrolled from another computer with
`dl hosts enroll --ssh --managed`. Without a login, the enrollment is chosen as
follows:

| On this computer | Result |
| --- | --- |
| `--name` is given | That enrollment. |
| One managed enrollment is recorded | That enrollment. |
| Several are recorded | They are listed, and the command asks for `--name`. |
| None is recorded | The command asks for `--name` or a login. |

With a login, the default stays `<personal namespace>/computers/<hostname>` when
that enrollment exists here or nothing is recorded; otherwise the rules above
apply. Commands that change something (`setup`, `access grant`, `access revoke`,
`config set`, `restart`) still need the saved login, and without `--name` they
act on that default name, so pass `--name` to change an enrollment the overview
selected on its own.

The overview keeps three things separate:

| Area | Authority |
| --- | --- |
| Configuration | The local `nymph.toml`: pacing and runtime settings |
| Access | A separate private `access.json`, bound to the control plane, namespace and machine |
| Runtime | Read-only local instance observations; missing observations remain unknown |

Since 0.88.1, managed Nymph commands accept trusted home-directory aliases, such
as `/home/bob` pointing to `/srv/shared/bob`. The CLI resolves the home
directory before locating the existing enrollment; it does not re-enroll the
machine or change its permissions. The home target must belong to the current
user, with trusted owners and no group/other-writable directories in either
path (root-owned sticky ancestors such as `/tmp` are allowed). Symlinks beneath
the resolved home, including linked settings files, remain rejected. Private
file ownership and permission checks still apply.

Fresh managed setup defaults both automatic upload and command execution access
to **denied**. Enabling the service does not grant either permission. Enrollment
still requires an authorized Lakeshore connection; this command does not create
a control plane or copy your personal login token into Nymph. A Nymph binary
without the separate-policy interface is refused before enrollment grants are
requested. Configure or upgrade Nymph first when that prerequisite is missing.

```bash cli-help="nymph setup"
dl nymph setup --name alice/computers/laptop --lakeshore-id CONNECTION_ID
# An organization enrollment, with web terminal and both grants, in one run.
dl nymph setup --name acme/lab/gpu-node-01 --web-terminal --allow upload,command-execution --yes
# Show what a conversion of the existing standard enrollment would act on.
dl nymph setup --name acme/lab/gpu-node-01 --migrate --dry-run
# Convert it in place and keep upload and command execution allowed.
dl nymph setup --name acme/lab/gpu-node-01 --migrate --allow upload,command-execution --yes
# A host that was moved or renamed on the server: name where it was first enrolled.
dl nymph setup --name acme/lab/gpu-node-04 --from-name alice/lab/gpu-node-04 --migrate --dry-run
```

### One-step managed setup

The options in this section, and the namespace and migration behavior below,
require CLI 0.163.0 or later.

| Option | Effect |
| --- | --- |
| `--web-terminal` | Turns on web terminal for this enrollment. It has the same requirements as [`dl hosts enroll --web-terminal`](https://cli.dreamlake.ai/host-enrollment#web-terminal). |
| `--no-web-terminal` | Turns web terminal off. |
| `--allow <tools>` | Grants `upload`, `command-execution` or `file-metadata` during setup. Separate tools with commas or repeat the option. |
| `--yes` | Approves the `--allow` grants without a prompt. |
| `--migrate` | Converts an existing standard enrollment into a managed one. See [Convert a standard enrollment](#convert-a-standard-enrollment). |
| `--from-name <name>` | With `--migrate`: the name the host was first enrolled under, when it was since moved or renamed on the server. |
| `--wait-seconds <seconds>` | With `--migrate`: how long to wait for the restarted service to be confirmed online (default 60). |
| `--dry-run` | Prints the plan as JSON. Nothing is contacted or changed. |

Consent stays explicit. Without `--allow`, a new managed enrollment denies every
tool. Without `--web-terminal`, a new enrollment has no web terminal. Setup asks
once before it applies `--allow`, with a default of No. A run without a terminal,
such as a script, needs `--yes`; otherwise setup stops before it changes anything.

Setup writes the policy before it starts the service and restarts the service
when the policy changed, so grants made with `--allow` need no separate
`dl nymph restart`. A grant made later with `dl nymph access grant` still needs
one.

Running setup again keeps what the enrollment already has:

- Consent already granted stays granted. Setup only adds the tools named in `--allow`.
- Web terminal stays as it is unless you pass `--web-terminal` or
  `--no-web-terminal`. An `[ssh]` table that enables it in `nymph.toml`,
  including one added by hand, is kept. Earlier releases removed it.
- A plain table that enrollment does not render, such as `[poll]`, is carried
  over as written. Earlier releases removed it. Setup stops before changing
  anything, and names the tables, when the file has array tables (`[[name]]`)
  or dotted tables (`[a.b]`) that it cannot carry over exactly.

### Enrollments in an organization namespace

`--name` accepts your own namespace and every organization you are a member of, for example
`acme/lab/gpu-node-01` while you are signed in as `alice`. You do not need to
select the namespace first: `dl su` and `dl namespace use` neither grant nor
restrict this. Without `--name`, the enrollment stays in your personal
namespace as `<personal namespace>/computers/<hostname>`.

For a namespace other than your personal one, setup asks the server whether
your login may manage hosts there. It asks before it creates an identity key,
a policy or a service. A refusal names the namespace and what to run:

```text
This login cannot manage hosts in namespace 'acme' (HTTP 403). List the namespaces it belongs to with dl namespace list and ask an owner of 'acme' to add you as a member (every member can add hosts), or enroll under your own namespace: dl nymph setup --name alice/lab/gpu-node-01
```

`dl nymph access`, `dl nymph config` and `dl nymph restart` change only files on
this computer and send no request. They work for an enrollment in any namespace
once setup has completed for it here.

Every `dl nymph` command that changes something still uses the saved personal
login of the selected profile. The read-only commands (`dl nymph`,
`dl nymph access show`, `dl nymph config`) need no login in a CLI newer than
0.164.0. A machine identity, another API origin or a token supplied through
`DREAMLAKE_IDENTITY`, `DREAMLAKE_REMOTE` or `DREAMLAKE_API_KEY` is refused, and
the message names those variables. Your login token is never copied into Nymph:
the service receives its own enrollment grant from the server.

### Convert a standard enrollment

A computer enrolled with `dl hosts enroll` has a standard enrollment: no
`access.json`, so `dl nymph access grant` has nothing to change. Without
`--migrate`, setup leaves such an enrollment untouched and names the command to
run. With `--migrate`, setup converts it in place.

```bash
# See what would be converted. This reads this computer only.
dl nymph setup --name acme/lab/gpu-node-01 --migrate --dry-run
# Convert, and keep upload and command execution allowed.
dl nymph setup --name acme/lab/gpu-node-01 --migrate --allow upload,command-execution --yes
```

A conversion makes no enrollment request. It changes three things on this
computer and nothing on the server:

- It writes `access.json` beside `nymph.toml`.
- It adds one first line to `nymph.toml`, `access_file = "<state directory>/access.json"`.
  Every other byte of the file stays as written, including tables that
  enrollment does not render, such as `[file_explorer]` or `[session_archives]`.
- It restarts the enrollment's existing user service once. The service
  definition is not rewritten.

The identity key, other files in the state directory, the enrollment grant,
relay SSH state, web terminal setting, Ripple choice, host ID, enrollment ID and
machine ID are not touched. `--web-terminal`, `--no-web-terminal` and
`--lakeshore-id` are refused together with `--migrate`.

> **Warning:** A managed policy denies what it does not allow. Without
> `--allow upload,command-execution`, the converted enrollment stops sending
> session metadata and metrics and turns off web terminal and remote commands
> until you grant them. Pass `--allow` to keep them on.

Run the conversion from a local terminal or an ordinary SSH session. A web
terminal, `dl ssh` or `dl hosts exec` session runs through the Nymph service
that the conversion restarts, so the restart ends that session before the
result is reported and before a failed restart can be rolled back.

Before anything is changed, setup checks the following and stops if one fails:

1. The server lists an enrollment under `--name` whose machine ID equals the
   one in this computer's `nymph.toml`. The server is only read.
2. The Nymph binary that the service runs accepts the converted file together
   with the new policy.

Setup then copies the previous `nymph.toml` to `backup-unmanaged-<time>` in the
state directory. If writing the files or restarting the service fails, setup
restores the previous `nymph.toml`, removes `access.json` and the new record,
restarts the service again and reports that the previous configuration was
restored. The backup directory stays for inspection.

#### A host that was moved or renamed

Moving or renaming a host on the server does not change the computer. Its state
directory and service stay keyed to the name it was first enrolled under. Name
the current server name with `--name` and the first name with `--from-name`:

```bash
dl nymph setup --name acme/lab/gpu-node-04 --from-name alice/lab/gpu-node-04 --migrate --dry-run
dl nymph setup --name acme/lab/gpu-node-04 --from-name alice/lab/gpu-node-04 --migrate \
  --allow upload,command-execution --yes
```

The state stays where it is. Setup does not move or rename the directory or the
service, because the service definition, `nymph.toml` and other services refer
to those paths. Instead, the record that `dl nymph` keeps for `--name` stores
the first name, and `dl nymph access`, `dl nymph config` and `dl nymph restart`
with the current `--name` follow it to that state. Use the current name from
then on. `dl nymph setup` without `--migrate` does not re-enroll such a host.

Without `--from-name`, setup looks only at the state keyed to `--name`. If that
has no enrollment, setup changes nothing and lists the names of the enrollments
it found on the computer. A directory keyed to `--name` that holds no
enrollment, for example a leftover identity key, is reported by `--dry-run` and
never used or changed.

#### What the dry run shows

`--migrate --dry-run` prints a JSON plan read from this computer. It contacts no
server and changes nothing.

| Field | Meaning |
| --- | --- |
| `stateName`, `stateDirectory` | The name the state is keyed to and its directory. |
| `service`, `serviceInstalled` | The user service that would be restarted. |
| `machineId`, `label` | Read from the existing `nymph.toml`. |
| `config.preservedSections` | Tables that enrollment does not render. They are kept as written. |
| `config.droppedSections` | Always empty. |
| `files` | Names of the files in the state directory. |
| `unusedState` | A directory keyed to `--name` that is not this enrollment. |
| `wouldBeRefused` | Present when the conversion would stop, with the reason. |
| `localEnrollments` | Labels and machine IDs of the enrollments found on this computer. |

Expected failures print one or two plain lines and exit nonzero. When the
server says a request must wait, such as `enrollment_busy`, the second line is
`Retry after: <time>`.

Configuration is managed independently of access:

```bash cli-help="nymph config"
dl nymph config --name alice/computers/laptop
```

```bash cli-help="nymph config set"
dl nymph config set --name alice/computers/laptop --file-access connection
dl nymph config set --name alice/computers/laptop --poll-seconds 30 --max-invocations 4
```

Use CLI **0.86.1+** when selecting a named enrollment. It honors `--name` on
parent or final commands and rejects conflicting selections before any mutation.
CLI 0.86.0 could silently use the default profile for subcommand operations even
when a name was provided; upgrade before managing multiple enrollments.

Configuration edits validate with the installed Nymph parser before committing.
They do not change `access.json`. Select a managed enrollment by its full name
when the automatic `namespace/computers/hostname` name does not apply.

```bash cli-help="nymph access show"
dl nymph access show --name alice/computers/laptop
```

```bash cli-help="nymph access grant"
dl nymph access grant file-metadata --name alice/computers/laptop
dl nymph access grant upload --name alice/computers/laptop
dl nymph access grant command-execution --name alice/computers/laptop
```

With CLI **0.145.1+** and Nymph **0.1.71+**, `file-metadata` controls Files
metadata access independently of automatic uploads. The overview shows the
effective Files permission: older policies without an explicit value inherit
`upload`; an explicit denial overrides that fallback. Existing upload and
session-metadata choices are preserved when editing another permission.
Files also requires enabled exports and the host's existing filesystem permissions.

Each grant has its own default-No confirmation. For automation, `--yes` explicitly
approves only that one permission. Revoke independently:

```bash cli-help="nymph access revoke"
dl nymph access revoke file-metadata --name alice/computers/laptop
dl nymph access revoke upload --name alice/computers/laptop
dl nymph access revoke command-execution --name alice/computers/laptop
```

Changes are saved locally and take effect after restarting that enrollment;
configuration inspection is not evidence of a running process applying them.

```bash cli-help="nymph restart"
dl nymph restart --name alice/computers/laptop
```

The daemon fails closed on missing, malformed, foreign-scope or non-private managed
policies. Upload access controls Nymph's automatic session metadata, compute metrics
and experiment reporting; it does not enable a transcript archive by itself.
Command access covers remote jobs, exec, setup scripts, SSH and remote updates,
including their requested outputs. Server-side authorization is additionally
required: local consent cannot grant access to another account or bypass an API
ACL. Already-running commands finish under the prior startup snapshot until the
restart/drain completes.

Command access does not cover [function runs](https://docs.dreamlake.ai/lakeshore/function-runs)
(Nymph 0.1.89+). They run only in containers. The machine needs upload access for them,
function runs must be turned on there, and an owner must have made the machine a
[compute node](https://cli.dreamlake.ai/queues#choose-which-machines-run-functions).

Independent transcript archive services retain their own configuration and
credentials. The overview labels that boundary; changing Nymph consent does not
silently alter an existing archive collector. Legacy installations with no managed
access file retain their current behavior and are displayed as **unmanaged /
unknown**, not as newly consented or denied.

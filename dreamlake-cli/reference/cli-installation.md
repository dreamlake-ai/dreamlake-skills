<!-- generated from https://cli.dreamlake.ai/installation.md at 0.213.0 61dfc02e; do not edit -->

# Installation

The CLI is a single native binary. There is no runtime to install first,
and it keeps itself up to date. The same command also installs DreamBot
(`dreambot`), which signs in with your CLI login; see
[DreamBot](#dreambot) below, or add `--cli-only` to install the CLI alone.

**macOS, Linux, WSL:**

```bash file="terminal"
curl -fsSL https://dl.dreamlake.ai/install.sh | bash
```

**Windows (PowerShell):**

```powershell file="terminal"
irm https://dl.dreamlake.ai/install.ps1 | iex
```

From CMD, wrap it: `powershell -NoProfile -Command "irm https://dl.dreamlake.ai/install.ps1 | iex"`

Open a new terminal and confirm:

```bash file="terminal"
dl --version
```

## DreamBot

> **Note:** The installers published with this CLI version install DreamBot by default.
> Installers from earlier CLI releases install only the CLI and reject
> `--cli-only`; `DREAMLAKE_INSTALL_CLI_ONLY=1` works with both.

By default the installer places the CLI (`dl`, `dreamlake`) and then DreamBot
(`dreambot`) into `~/.local/bin`. DreamBot is a native binary too: it needs
no Node or other runtime.

- **One login.** DreamBot uses your DreamLake CLI login and profiles; there is
  no separate DreamBot account. Run `dl login`, then `dreambot`. When you are
  not signed in, interactive `dreambot` offers to run `dl login --env prod`;
  `dreambot -p` (for coding agents) never prompts and reports a sign-in
  error instead. DreamBot needs CLI 0.140.0 or later.
- **Coding-agent mode.** Production supports `dreambot -p` for coding
  agents: tasks, `--read-only` lookups and `--report`. It needs the released
  DreamBot 0.1.0 or newer. The installer leaves existing development builds
  and links in place, and a development build can also print 0.1.0. If
  `dreambot --help` does not mention `dreambot -p`, check which `dreambot`
  comes first on your `PATH`. A DreamBot or DreamLake service that does not
  accept a request answers `delegate_tasks_unsupported` or
  `report_unsupported`, and nothing is sent. See
  [Call DreamBot from Claude Code, Codex and agy](https://docs.dreamlake.ai/agents/dreambot-local-agents).
- **CLI only.** Add `--cli-only` (PowerShell: `-CliOnly`, or set
  `DREAMLAKE_INSTALL_CLI_ONLY=1`) to skip DreamBot. The installer remembers
  the choice in `~/.dreamlake/cli-only`, so later updates do not add DreamBot
  either; running the default install command again removes that file:

  ```bash file="terminal"
  curl -fsSL https://dl.dreamlake.ai/install.sh | bash -s -- --cli-only
  ```

  ```powershell file="terminal"
  & ([scriptblock]::Create((irm https://dl.dreamlake.ai/install.ps1))) -CliOnly
  ```

  Installers before CLI 0.212.0 did not record this choice, so an update adds
  DreamBot to those installs as well. To prevent it, create the empty file
  `~/.dreamlake/cli-only` before you update.

- **Add DreamBot later.** Run the default install command again. An
  installed CLI is kept exactly as it is — its version, channel, and pin do
  not change. A target (`stable`, `latest`, or a version), `--cli-only`, or
  `--with-nymph` reinstalls the CLI as before.
- **Added by CLI updates when missing.** With CLI 0.212.0 or later, when
  DreamBot is not installed at all, `dl self-update` installs it — also when
  the CLI is already up to date or pinned — and so does the background
  updater, from the first command run after any CLI update (including an
  update made by an older CLI). It installs the newest DreamBot on the CLI's
  saved channel (`latest` or `stable`), verified against the release's
  SHA-256, and never changes the CLI's version, channel or pin. It is skipped
  for CLI-only installs (above), when any `dreambot` already exists (in
  `~/.local/bin`, anywhere on `PATH`, or a DreamBot install record), for npm
  installs, and with `DREAMLAKE_DISABLE_UPDATES`; the background part also
  respects `DREAMLAKE_DISABLE_AUTOUPDATER` and pins. A leftover that does not
  run (a broken `~/.local/bin/dreambot`, or an install record without it) is
  never overwritten: `dl self-update` and `dl self-update --status` say how to
  repair it. If installing fails, the CLI update still succeeds; the
  background tries again after 1, 4, 24 and 24 hours and then stops until
  `dl self-update`. On Windows only `dl self-update` installs it; other
  commands print `Add it with: dl self-update`.
  If you remove DreamBot after an update added it, the background does not put
  it back. To keep `dl self-update` from doing so as well, create the empty file
  `~/.dreamlake/cli-only`.
- **Separate updates.** Once installed, DreamBot has its own versions,
  release channel, and updates: `dreambot --version`,
  `dreambot self-update [latest|stable|VERSION]`,
  `dreambot self-update --rollback`, and `dreambot self-update --status`.
  `dl self-update` never upgrades, downgrades or removes an installed
  DreamBot, and DreamBot never changes the CLI. A channel passed to the
  installer (`stable`, `latest`) also applies to DreamBot; a CLI version
  number does not.
- **Existing `dreambot`.** If `~/.local/bin/dreambot` exists and was not
  created by the installer (a development link or wrapper, for example), it
  is left unchanged and the installer explains how to switch over.
- **Failures keep the CLI.** If the CLI installs but DreamBot does not (no
  build for the platform, a download or checksum failure, or an existing
  `dreambot`), the CLI and your login are unaffected; the installer prints the
  reason and the fix and exits with status 3. Rerun it to retry, or use
  `--cli-only`.
- Builds: macOS (Apple Silicon and Intel), Linux x86-64 and arm64 (glibc and
  musl), and Windows x64. Windows on Arm installs the x64 build. On musl Linux
  (such as Alpine), DreamBot needs `libstdc++` and `libgcc`
  (`apk add libstdc++ libgcc`).

## Installing Nymph with the CLI

> **Note:** `--with-nymph` requires CLI 0.134.0 or later. Earlier releases reject the flag.

By default the installer does not install Nymph. Add `--with-nymph` to also
install the Nymph binary into `~/.local/bin` as the current user:

```bash file="terminal"
curl -fsSL https://dl.dreamlake.ai/install.sh | bash -s -- --with-nymph
curl -fsSL https://dl.dreamlake.ai/install.sh | bash -s -- 0.130.0 --with-nymph
```

An installed or downloaded binary accepts the same flag: `dl install --with-nymph`.

- If a `nymph` executable is already on PATH or in `~/.local/bin`, it is reused
  as-is and not upgraded.
- Otherwise the CLI runs Nymph's official installer
  (`https://dreamlake.ai/dreamlake/nymph/install.sh`) in a temporary directory
  under `~/.local/bin`, then adds `nymph` without replacing a file another
  process created in the meantime. It never uses `sudo`.
- Nymph is not configured, started, or enrolled, and no login is required. To
  enable the background service later, run `dl login`, then `dl nymph setup`.
- The CLI version, channel, pin, and update behavior are the same as without
  the flag. `dl self-update` never installs or upgrades Nymph.
- Supported: macOS on Apple Silicon and glibc Linux x86-64 / arm64, including
  WSL. Intel macOS, musl Linux (such as Alpine), and native Windows report an
  error before anything is installed; install without the flag to get the CLI
  only.
- If the CLI installs but Nymph fails, the command exits non-zero with the
  reason. Re-run the same command to retry.

## The `dl` and `dlb` commands

Starting with CLI 0.110.0, both native installers and the npm package provide
`dl` alongside the compatibility command `dreamlake`. Use `dl` in new commands,
scripts, and agent instructions. They run the same CLI with the same arguments,
exit status, credentials, settings, and help. For example, `dl login` and
`dl memos list` are equivalent to their `dreamlake` forms. Starting with
CLI 0.112.0, help and documentation use the preferred `dl` name.

The bundle shortcut `dlb` runs the same commands as `dl bundle`. For example,
`dlb init --root` is equivalent to `dl bundle init --root`.

These commands are executables on PATH. Bash, Zsh, Fish, sh/dash, PowerShell,
CMD, and scripts can use them without loading a shell alias. They need the
same bin directory on PATH. On POSIX, `dl` and `dlb` link to `dreamlake`,
so they follow upgrades, pins, and downgrades automatically. On Windows,
`dl.exe` and `dlb.exe` are managed copies refreshed with the main executable.

For an existing native installation, the first invocation of CLI 0.112.0 or later
creates a missing `dl` automatically, even when an older updater installed it.
For example, update with `dreamlake self-update`, then run `dreamlake --version`
once before switching to `dl`. No reinstall or PATH-edit flag is needed.
This local setup does not download anything, change your selected version or
pin, or edit shell configuration. It also works with background updates disabled.
Subsequent installs and updates maintain the managed commands.

The native installer preserves unrelated `dl` and `dlb` files, directories,
symlinks, and executables and reports conflicts. If you want the conflicting
name for DreamLake, rename the other command and re-run the installer. A shell
alias or function can also take precedence; the child installer cannot inspect
these. Use your shell's command lookup (`type -a dl` in Bash/Zsh,
`type dl` in Fish, `Get-Command dl -All` in PowerShell, or `where dl` in CMD)
and check `dl --version`. For a `dlb` conflict, look up `dlb` instead and
check `dlb --help`. Alias conflicts leave the main executable available.

Shells can complete the command name from PATH. DreamLake currently ships no
argument-completion scripts for these commands. Any user-maintained `dreamlake`
completion needs an additional binding for `dl`.

Package names, configuration paths, environment variables, and service names
keep their existing DreamLake identifiers. For process management, prefer
`kill <PID>` after identifying the intended process. Do not change `pkill`,
`pgrep`, or `killall` patterns merely because command examples now use `dl`:
the process name depends on the platform and how the executable was launched.
For example, Linux can show `dl` when invoked through that alias, and Windows
runs `dl.exe`. Match the observed process instead of assuming either name.

## npm

```bash file="terminal"
npm install -g @dreamlake/dreamlake-cli
dl --version
```

npm creates `dreamlake`, `dl`, and `dlb` using its usual bin links (command shims on Windows),
including local installs through `node_modules/.bin` and `npm exec --package
@dreamlake/dreamlake-cli -- dl --help`. The global npm bin directory must be on
PATH. Updates use `npm install -g @dreamlake/dreamlake-cli@latest`; removal uses
`npm uninstall -g @dreamlake/dreamlake-cli`, which removes its owned entries.
Automatic native updates remain disabled for the npm installation; use npm
to update it.

npm owns conflict handling: an unrelated file at the same bin path normally
causes `EEXIST`; resolve that conflict instead of using `--force`. Commands
elsewhere on PATH and shell aliases/functions still follow shell precedence.
No npm install scripts or shell startup edits are needed for `dl`.

The npm package never installs Nymph and has no install lifecycle scripts.
`dl install --with-nymph` run from an npm copy creates a separate native CLI
install under `~/.local` and installs Nymph there too. Run it only when you want
that native install.

## Product analytics

CLI 0.56.0 and later support quiet, optional usage measurement through the
DreamLake API. No command arguments or contents are collected. Set
`DREAMLAKE_TELEMETRY=0` before running the CLI or save the preference with
`dl telemetry disable --quiet`. See [product analytics](cli-analytics.md) for
collected fields and delivery limits.

## What it installs

Everything lands under `$HOME` — no `sudo`, nothing system-wide:

| Path | Contents |
|---|---|
| `~/.local/share/dreamlake/versions/<version>` | the binary for each installed version |
| `~/.local/bin/dreamlake` | symlink to the active version (`dreamlake.exe`, a copy, on Windows) |
| `~/.local/bin/dl` | symlink to `dreamlake` (`dl.exe`, a managed copy, on Windows); omitted if a foreign command conflicts |
| `~/.local/bin/dlb` | bundle shortcut (symlink on POSIX, managed `dlb.exe` copy on Windows); omitted if a foreign command conflicts |
| `~/.dreamlake/settings.yml` | release channel, and a version pin if set |
| `~/.dreamlake/cli-only` | only for a CLI-only install: updates do not add DreamBot |
| `~/.local/state/dreamlake/update.json` | when the last update check ran, and the last attempt to add DreamBot |

(`~/.dreamlake` also holds your logins — `tokens.json`, `config.json`, and
the per-environment cache `auth.yml`, all chmod 600 and shared with the
Python SDK — but those are written by `dl login`, not the installer.)

Every download is checked against the SHA-256 in the release manifest before
writing anything executable. `XDG_DATA_HOME` and `XDG_STATE_HOME`, when absolute,
move the version store and update state respectively; the launcher stays at
`~/.local/bin/dreamlake`, `~/.local/bin/dl`, and `~/.local/bin/dlb`.

## Shell PATH setup

> **Note:** The expanded shell setup and opt-out controls below require CLI 0.107.2
> or later. CLI 0.107.1 and earlier configure only one startup file and do not support
> `--no-modify-path` or `DREAMLAKE_INSTALL_NO_MODIFY_PATH`.

The installer configures the shell named by `$SHELL`, even when the bootstrap
runs through `curl ... | bash`. It prints each file it updates or finds already
configured, and a command to apply PATH in your current shell. No prompt or
terminal is required. Only explicit `dl install` configures PATH;
`self-update`, including background updates, leaves shell files alone.

| Shell | Startup files configured | Applies to |
| --- | --- | --- |
| Bash | `~/.bashrc` plus the first existing `~/.bash_profile`, `~/.bash_login`, or `~/.profile`; creates `~/.profile` if none exists | Interactive shells and login shells |
| Zsh | `$ZDOTDIR/.zprofile` and `$ZDOTDIR/.zshrc`, using `$HOME` when `ZDOTDIR` is unset | Login shells and interactive shells |
| Fish | `$XDG_CONFIG_HOME/fish/conf.d/dreamlake-path.fish`, using `~/.config` when XDG is unset or relative | Shells that load Fish configuration |
| sh / dash | `~/.profile` | Login shells only |
| Other or unset `$SHELL` | No automatic edits | Manual setup required |

Export an absolute `ZDOTDIR` before installing if you use a custom location;
the installer does not execute `.zshenv` to discover it. Relative `ZDOTDIR` is
reported for manual setup. Fish's `config.fish` and universal variables are
left unchanged. On Windows the native installer updates the current user's
registry PATH; open a new terminal afterward.

Each shell block checks PATH before adding `~/.local/bin`, so repeated installs
and sourcing do not add duplicate entries. Setup still runs when the installer
already inherited that directory in PATH: that does not prove future shells are
configured. Existing user content and file permissions are preserved. The
installer upgrades its exact old unguarded export; customized DreamLake blocks,
symlinked startup files, special files, and files it cannot safely read or write
are left unchanged with manual guidance. An unavailable shell configuration does
not undo a successful binary installation.

To leave shell files and user PATH unchanged, use either control below. These
work without prompting in both terminals and unattended provisioning; they do
not remove configuration from an earlier install.

```bash file="terminal"
curl -fsSL https://dl.dreamlake.ai/install.sh | bash -s -- --no-modify-path
curl -fsSL https://dl.dreamlake.ai/install.sh | DREAMLAKE_INSTALL_NO_MODIFY_PATH=1 bash
```

An installed or downloaded binary accepts the same flag:

```bash cli-help="install" file="terminal"
# Reinstall and configure the shell selected by SHELL.
dl install
# Install a channel without editing shell startup files or user PATH.
dl install stable --no-modify-path
# Also install the Nymph binary when missing; Nymph is not configured or started.
dl install --with-nymph
```

The installer cannot change its parent shell's environment. Open a new terminal
that reads the configured files, or apply PATH in the current shell:

```bash file="Bash / Zsh / sh / dash"
case ":$PATH:" in
    *":$HOME/.local/bin:"*) ;;
    *) export PATH="$HOME/.local/bin${PATH:+:$PATH}" ;;
esac
```

```fish file="Fish"
contains -- "$HOME/.local/bin" $PATH; or set -gx PATH "$HOME/.local/bin" $PATH
```

### SSH commands and other noninteractive shells

Startup-file edits do not guarantee PATH in a noninteractive SSH command,
service, cron job, or shell started with startup files disabled. Bash and Zsh
load different files for login and interactive modes; `sh -lc` uses sh's login
configuration, not Zsh's `.zprofile` or `.zshrc`. Later user configuration can
also replace PATH. Use the full binary path or set PATH explicitly in that
command's environment:

```bash file="remote POSIX shell"
"$HOME/.local/bin/dreamlake" --version
PATH="$HOME/.local/bin:$PATH" dl --version
```

For example, a macOS account using Zsh may run `dl` successfully in a new
terminal while `sh -lc 'dl --version'` still cannot find it. Use
`sh -lc '"$HOME/.local/bin/dreamlake" --version'` for that environment. No global
shell configuration or SSH daemon settings are changed.

> **Note:** macOS 13+ (Apple Silicon and Intel), Linux x86-64 / arm64 on both glibc and
> musl, and Windows 10+ x86-64 / arm64. 32-bit Windows is not supported.

## Updates

At most once every four hours, a command may start a short detached
background process that installs any newer release; it takes effect on your
next command.

```bash file="terminal"
dl self-update                  # update now; also installs DreamBot if missing
dl self-update 0.3.0            # pin to an exact version
dl self-update channel stable   # switch channel (also unpins)
dl self-update --status         # version, channel, pin, last check, DreamBot
```

Installing an exact version **pins** it — auto-update stays paused until you
pick a channel again. Without that, the updater would quietly move you off
the version you asked for.

> **Warning:** The install lives under that machine's `~/.local/share/dreamlake`, so every
> computer you use updates on its own schedule. A feature that works on one
> machine and prints an older error on another usually means the second one
> hasn't picked up the release yet: run `dl --version` there, then
> `dl self-update`.

On macOS, every update check (background or `dl self-update`) also
removes the leftover nymph restart job from the October 2026 fleet upgrade, if
present: a submitted `ai.dreamlake.refresh.*` launchd job running
`~/.local/share/dreamlake/fleet-upgrades/<id>/restart.py`, which restarted
nymph every ~15 seconds. No other job is touched.

On Windows there is no background updater at all: Windows locks a running
`.exe`, so updates are always an explicit `dl self-update`.

After an update, installed agent skills are checked against the new bundled
reference. If a local copy differs, the CLI reminds you with its path and an
update command. Skills are never overwritten automatically. See
[skill update reminders](cli-skills.md#reminders-after-updating) for scope and behavior.

> **Note:** `dl update` edits bindrs, datasets, and projects. Updating the CLI
> itself is `dl self-update`.

Channels: `latest` (default) ships every release; `stable` moves only when a
release is promoted with `publish-release.sh --stable`. Set
`DREAMLAKE_DISABLE_AUTOUPDATER=1` to stop background checks while leaving
`self-update` and `install` working, or `DREAMLAKE_DISABLE_UPDATES=1` to
block every path that would change your version.

## Diagnosing

```bash file="terminal"
dl doctor
```

Prints the running executable, the version the launcher points at, your
channel, and the last auto-update result. No network calls.

If `dreamlake` is not found, run `"$HOME/.local/bin/dreamlake" doctor` to
inspect the installed launcher and the current process's PATH. Follow the
[shell PATH setup](#shell-path-setup) instructions above; a startup file may
have been skipped or may not apply to the shell you are running.

## From source

For working on the CLI itself:

```bash file="terminal"
git clone https://github.com/dreamlake-ai/dreamlake-cli.git
cd dreamlake-cli
pnpm install
pnpm cli --help          # runs src/ through tsx, no build step
pnpm link --global      # optional: expose dreamlake, dl, and dlb for development
```

## Uninstall

Remove `dl` and `dlb` only if they belong to DreamLake. Preserve conflicting
commands the installer left untouched. On macOS/Linux/WSL:

```bash file="terminal"
for name in dl dlb; do
    launcher="$HOME/.local/bin/$name"
    if [ -L "$launcher" ] && [ "$(readlink "$launcher")" = dreamlake ]; then
        rm "$launcher"
    fi
done
rm -f  ~/.local/bin/dreamlake
rm -rf ~/.local/share/dreamlake ~/.local/state/dreamlake ~/.dreamlake
```

On Windows, close running CLI processes, then remove `dreamlake.exe` and the
DreamLake-owned `dl.exe` and `dlb.exe` from `$HOME\.local\bin`, plus the
DreamLake data and state directories listed above. Preserve any executable the
installer reported as a conflict. For npm installs use the npm uninstall command above;
for a source link use `pnpm remove --global @dreamlake/dreamlake-cli`.

(`~/.dreamlake` holds saved logins, settings, and resumable-upload state —
note the Python SDK reads its credentials from there too.) On a machine
that ran a ≤ 0.4.x CLI, add `rm -rf ~/.config/dreamlake` for its old
location. For every version, remove the `# added by the dreamlake installer`
blocks from the startup files listed above, or remove Fish's
`conf.d/dreamlake-path.fish` if it contains only the installer block. Keep any
user additions and other tools' PATH setup. On Windows remove the installer
entry from your user PATH if no other program uses it.

Removing the CLI leaves Nymph alone. A `~/.local/bin/nymph` placed by
`--with-nymph` is a separate program. Remove it yourself only if no Nymph
service you set up still uses it.

## Next

- [Quick start](cli-quick-start.md) — log in and move a file end-to-end.
- [Environments](cli-environments.md) — point the CLI at staging or prod.

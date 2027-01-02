<!-- generated from https://cli.dreamlake.ai/plugins.md at 0.227.0 ed45b83b; do not edit -->

# Official plugins

Install only the tools you use. The CLI includes the command names, help and a
verification key. Each tool has its own executable and release schedule.

| Purpose | Install | Run | Published platforms |
| --- | --- | --- | --- |
| Offer compute | `dl install --plugin nymph` | [`dl nymph`](https://cli.dreamlake.ai/nymph) | Apple Silicon, Linux glibc x64 and arm64 |
| Sync local conversations | `dl install --plugin ss` | [`dl ss` or `dl session-sync`](cli-session-sync.md) | macOS and Linux glibc, x64 and arm64 |
| Use the assistant | `dl install --plugin dreambot` | [`dl dreambot` or `dreambot`](https://cli.dreamlake.ai/installation#dreambot) | macOS and Linux x64 and arm64, including musl, Windows x64 |

On Windows, use a supported glibc Linux distribution inside WSL for compute
and session sync. Run the Linux CLI as the owner of the files. Nymph needs
a working systemd user manager. Installing a tool does not sign you in,
configure sources, register a computer or start a service.

## Check what you have

```bash cli-help="plugin"
dl plugin list
dl plugin info ss --json
dl plugin version nymph
dl plugin doctor --json
```

These checks run locally. `available` means the name is in the catalog,
`installed` means the CLI manages a verified release, and `external` means it
found an independent executable. Discovery never runs a foreign program to
learn its version. Inspect its path before running it. A broken link, wrong
owner or integrity failure needs attention even if the program exists.

`dl login`, help, CLI upgrades and skill installation never add missing
plugins. Without a tool, a normal command such as `dl ss scan` prints
installation instructions. `dl ss setup` and `dl nymph setup` can offer to
install first. Review setup separately. Use `dl plugin install` when the
only action you want is a download.

## Install and select a version

```bash cli-help="plugin install"
dl plugin install session-sync
dl plugin install ss --version 0.1.0
dl plugin install nymph --version 0.1.108
dl plugin install dreambot --channel stable
```

`ss` selects the same plugin as `session-sync`. The shortcut `dl install
--plugin NAME` accepts `--yes` and `--json`. To select an exact release use
`dl plugin install NAME --version X.Y.Z`. This pins the selection and can
also restore an older compatible release. Without a pin, the initial
channel is `latest`. Repeating install keeps an existing selection.

The CLI checks the official manifest signature, name, channel or version,
platform and CLI compatibility. It verifies the length and SHA-256 digest
of the executable before activation. A failed download or verification
leaves the previous selection in place. Only one writer can change a
plugin at a time. Inspect `~/.dreamlake/plugins/NAME/manifest.json` and
`versions/` for the local selection and retained versions. Launchers live
in `~/.local/bin`. Never modify the signed files to fix a validation error.

## Update independently

```bash cli-help="plugin update"
dl plugin update ss
dl plugin update ss --channel stable
dl plugin update --all --json
```

A pin stays in effect until you select a channel or another exact release.
`--all` updates only installed, unpinned, CLI-managed tools. Check each
result. A channel cannot silently select an older version. Running processes
keep their current executable. Wait for idle jobs or transfers, then restart
only the affected service and verify its status. Close a running Windows
launcher if Windows prevents replacement.

## Remove one tool

```bash cli-help="plugin uninstall"
dl plugin uninstall ss
```

Stop the tool first. Normal removal preserves local configuration, migration
backups and progress. `--purge` also asks Session Sync to remove its own local
configuration, state and logs. Revoke unwanted credentials **before** purging.
Purge does not remove original sessions, cloud content, machine identity,
standalone assistant settings or unrelated tools. Unregistering a node is
a separate, permanent operation. To undo an uninstall, reinstall the same
tool and verify its state before restarting it.

## Troubleshooting

- **External tool.** Use its own updater or package manager. The CLI will
  not move, replace, pin or remove it. Check `command -v` or `Get-Command`
  and `dl plugin info NAME --json` if different shells disagree.
- **Directory access.** An upgrade can preserve group-writable directories
  from an older Linux install. Verify the path and owner before changing
  permissions. Follow the [directory checks in the migration guide](https://docs.dreamlake.ai/session-sync/migration#if-a-directory-permission-check-fails)
  and keep shared directories unchanged.
- **Unsupported build.** Check OS, architecture and libc. Run `dl --version`.
  Update the CLI if the signed release requires a newer version.
- **Verification or lock error.** Keep the active version. Finish any other
  installation, check ownership and permissions, then run `dl plugin doctor`.
  Retry from the official channel. Never skip verification.
- **Upgrading an existing system.** Start with the
  [migration guide](https://docs.dreamlake.ai/session-sync/migration).

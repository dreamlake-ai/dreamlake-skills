# Authorize a local source

```bash
dl --version
dl plugin info ss --json
dl auth status
dl ss setup --help
```

1. Verify the original user, selected personal login and intended server.
   Use the setup action of `dreamlake-cli` for a missing CLI or login. If
   the user requested installation, follow [Install and select a version](../reference/cli-plugins.md#install-and-select-a-version).
   Preserve an external install. Use [scan](scan.md) for an inventory request.
2. Check existing sources and the previous collector. When replacing a
   Nymph collector, use [migrate](migrate.md) before setting up anything.
3. Match the provider home, namespace, content, history and background
   choice to the request. Review [what reaches DreamLake](../reference/cli-session-sync.md#what-reaches-dreamlake)
   and [privacy and revocation](../reference/docs-session-sync.md#privacy-and-revocation).
   Check whether a running watcher would start sending immediately.
4. Follow [Authorize a source](../reference/cli-session-sync.md#authorize-a-source).
   Run `dl ss setup` interactively or use only the options the user
   approved for automation. When content or history is unclear, resolve
   it before confirming. Never infer full consent from plugin installation.
5. Verify the saved scope and service state. Run `dl ss sync --dry-run --json`
   for an approved preview. Leave the watcher off unless requested. Use
   [sync](sync.md) for an authorized transfer.

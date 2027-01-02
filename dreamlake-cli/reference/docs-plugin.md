<!-- generated from https://docs.dreamlake.ai/plugin.md at 0.1.469 2409760e7; do not edit -->

# Agent plugin

Install the DreamLake plugin once, sign in, and your agent can read and edit your memos, find past sessions and work with your projects. Then just ask.

| App | What you get |
| --- | --- |
| Claude Code, Codex | DreamLake tools and skills. Skills also run the DreamLake CLI. |
| Claude (web and desktop app) | DreamLake tools and skills |
| ChatGPT | DreamLake tools |

## Claude Code

```bash
claude plugin install dreamlake --marketplace dreamlake-ai/dreamlake-plugins
claude mcp login plugin:dreamlake:dreamlake
```

The second command opens a DreamLake sign-in page. Then start Claude Code and ask:

> Show my latest memos.

## Codex

```bash
codex plugin marketplace add dreamlake-ai/dreamlake-plugins
codex plugin add dreamlake@dreamlake
codex mcp login dreamlake
```

The last command opens a DreamLake sign-in page. Then start Codex and ask for your memos.

## Claude (web and desktop app)

1. Click **Plugins** in the sidebar.
2. Click **Add**, choose **Add marketplace**, and enter `dreamlake-ai/dreamlake-plugins`.
3. Under **From your marketplaces**, click **+** next to **DreamLake**.
4. Connect its **DreamLake** connector and sign in.

On Team and Enterprise plans, an Owner first adds `https://mcp.dreamlake.ai/mcp` as a connector.

## ChatGPT

- **Desktop app:** run the Codex commands above, then quit and reopen ChatGPT.
- **Web:** add DreamLake as a custom MCP server; see [MCP](https://docs.dreamlake.ai/mcp).
- **Business and Enterprise:** an admin imports `https://github.com/dreamlake-ai/dreamlake-plugins` in the Admin Console under **Plugins**, **Add**, **Import marketplace**.

## Add the DreamLake CLI

Uploads, downloads and other CLI tasks need the DreamLake CLI on your computer. Ask the agent to set it up, or run:

```bash
curl -fsSL https://dl.dreamlake.ai/install.sh | bash
dl login
```

On Windows, see [Installation](https://cli.dreamlake.ai/installation).

### Let Codex reach DreamLake

Codex runs commands in a sandbox without network, so `dl` can't reach DreamLake. Start Codex without the sandbox:

```bash
codex --dangerously-bypass-approvals-and-sandbox
```

## If something doesn't work

Ask the agent: “Set up DreamLake.” It checks what is missing and walks you through it.

- **The agent can't reach DreamLake.** Run the sign-in command for your app again.
- **`dl` is not found right after installing.** Open a new terminal.
- **Codex can't reach `api.dreamlake.ai`.** [Let Codex reach DreamLake](#let-codex-reach-dreamlake).
- **Claude shows “Not available to org members”.** Ask an Owner to add the connector.

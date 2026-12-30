---
name: dreamlake-agents
description: Create and maintain DreamLake agent definitions, review which tools an agent needs or why one failed or is missing, link agents and saved sessions to project folders and Bindrs, use discovered resource APIs, arrange open Thread windows, run authorized remote commands or interactive shells through the built-in agent, read or reduce its Assistant connections (Slack DM routing, @mention history, DreamLake data, app access and tool policies), read or act in a connected app such as Gmail or Slack with dl apps, and delegate a task or lookup to the user's own DreamBot from a local coding agent with dreambot -p. Agent definitions are distinct from live sessions; runner and machine setup belongs to other skills.
---

# DreamLake agents

For work in a DreamLake Project, first use the project-discovery action of
`dreamlake-cli` to check root and current folder guidance and relevant links.

For saved layouts, cloud backups and sharing, see [DreamLake Threads](actions/resource-api.md).

Use this skill to author an agent, arrange an open Thread window, or manage a
DreamLake resource through the built-in agent. Verify the installed client's help
and the deployed tool catalog before using a new capability; a skill update does
not deploy the product.

| Request | Action |
| --- | --- |
| Save or manage link files | Use the saved-urls action of `dreamlake-links` |
| Find, add or remove links between saved sessions or agent definitions and project folders or Bindrs | [Organize sessions and agents](actions/associations.md) |
| Define, edit or link an agent, attach instructions and optional skills | [Author an agent](actions/author.md) |
| Upload an agent directory (README, prompt entry, skills) or compare its versions | [Upload and review an agent directory](actions/package.md) |
| Decide which tools an agent needs from its past chats, or why a tool failed or is missing | [Review an agent's tools](actions/review-tools.md) |
| Publish a draft or activate an older agent release | [Agent releases](actions/releases.md) |
| Run a command or interactive shell on an enrolled host from the built-in agent | [Remote execution](actions/remote-execution.md) |
| Discover and execute an operation on a DreamLake resource | [Use resource APIs](actions/resource-api.md) |
| Arrange an open Thread window through live layout tools, or test their availability | [Live Thread layout control](actions/live-thread-layout.md) |
| Read Assistant connections (Slack DM routing, @mention history, DreamLake data, app access, tool policies), make a requested reduction, or hand an owner decision to the owner | [Assistant connections](actions/assistant-connections.md) |
| Read or act in the user's connected Gmail, Slack or other app with `dl apps`, or explain an app action that failed, is uncertain or needs a reconnect | [Connected apps](actions/connected-apps.md) |
| From Claude Code, Codex or agy: hand the user's own DreamBot a task or read-only lookup with `dreambot -p`, follow it up, wait, cancel, or post a requested Slack completion report | [Delegate to DreamBot](actions/delegate-to-dreambot.md) |

For setup or login, use the setup action of `dreamlake-cli`. Use SDKs when the
user asks for an integration or the documented CLI does not support the task.
A missing capability must be reported; never invent a route, tool or flag.

## Canonical source

Product facts are in [agent authoring](reference/docs-agents-authoring.md), [the resource tools reference](reference/docs-agents-resource-tools.md),
[Live Thread layout control](reference/docs-agents-live-thread-layout.md),
[Assistant connections for agents](reference/docs-agents-assistant-connections.md),
[agent commands](reference/cli-agents.md), [agent apps](reference/cli-apps.md), [connected agent apps](https://docs.dreamlake.ai/agents/apps) and
[the runnable API](reference/cli-runnable-api.md). These pages are fetched from
docs.dreamlake.ai and cli.dreamlake.ai; never hand-edit `reference/`.

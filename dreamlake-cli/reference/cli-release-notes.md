<!-- generated from https://cli.dreamlake.ai/release-notes.md at 0.229.0 ddaf09d2; do not edit -->

# Release notes

## 0.229.0 — Say which Project a session works under

- A repository can name its Project with `under: project:<namespace>/<project>` in `.dreamrc`.
  [`dl workflow attach`](https://cli.dreamlake.ai/workflows/live#show-an-agent-session-while-it-works) then prints a line with the
  path and the link for the agent to show. `--under` comes before the file.
- `attach` uses the effective CLI namespace when you omit `--namespace`.
- The [agent instructions](https://cli.dreamlake.ai/agent-rules) that `dl init` adds now ask Claude Code and Codex to do this at the
  start of a session. `dl workflow attach --remind` prints the same reminder for a `SessionStart` hook.
- This needs `pip install -U dreamlake` with version 0.82.1 or newer. Sources and Dash paths are not
  supported yet. In its default sandbox, Codex can ask you before it runs the command with network access.

## 0.228.0 — Show an agent session while it works

- [`dl workflow attach`](https://cli.dreamlake.ai/workflows/live#show-an-agent-session-while-it-works) shows a Claude Code or Codex
  session on a canvas while it works. An agent can attach its own session with `attach current`. Use
  `dl workflow find` to look for a session, `status` to see whether it still reports, and `detach` to stop.
- Nothing is sent before a person agrees with `dl workflow allow`. `dl workflow disallow` takes this back and
  stops all reporters of this computer for that namespace.
- This needs `pip install -U dreamlake` with version 0.82.0 or newer. It is tested on Linux. macOS is not
  tested, and Windows is not supported.
- The owner of a runner can run [slash commands](cli-sessions-control.md#slash-commands-in-the-chat-pilot) of Codex
  and Claude Code in interactive chat. This pilot is off by default.
- A runner for interactive chat can [wait without a claim](cli-sessions-control.md#idle-wait-pilot) while there is no
  work, so a lost answer does not end it. This pilot is off by default.

## 0.227.0 — Ask a person to review a result

- Use [`dl workflow live review`](https://cli.dreamlake.ai/workflows/live#request-an-output-review) or
  `agent.review` in TypeScript to ask for a decision on an output. Wait for the
  answer or read it later. A timeout leaves the request open.
- A person with write access can approve the result on the canvas or reject it
  with a comment. Pass the approved output to the next agent. If it needs work,
  show the new version as a separate output.

## 0.226.0 — Score a policy on a robot task with one command

- `dl bundle run` takes a robot task from a bundle and a policy from your computer, runs new starts on
  your team's compute, and shows one score and a page with every start. It needs
  [uv](https://docs.astral.sh/uv/getting-started/installation/), and no simulator on your computer.
  `dl bundle result` waits for the score later or from another computer, and `dl bundle cancel` stops
  the evaluation. See [Score a policy on a robot task](https://cli.dreamlake.ai/bundles/evaluate).
- `dl source upload` sends and compares up to eight files at a time, which is much faster for many small
  files.
- `dl bundle visibility` shows and sets who can open a bundle or a single entry, also an entry of a
  private bundle. See [Set who can open a bundle or an entry](https://cli.dreamlake.ai/bundles/reference#set-who-can-open-a-bundle-or-an-entry).
- A static page can read [private bundles](cli-artifacts.md#let-readers-use-private-bundles) at one exact version,
  and `dl artifact bundle-access` chooses which readers may open them.
- Interactive chat can offer the provider's own terminal interface and new conversations at full access.
  Both are off until you [turn them on](cli-sessions-control.md#full-access-and-the-native-console) for a runner.
- A live workflow can record a [function call](https://cli.dreamlake.ai/workflows/live#record-a-function), with its bundle, its
  method and one image as the result.
- A new [interactive chat](cli-sessions-control.md) reserves its session before the first message is sent, and
  Claude Code may hold itself to its stricter `default` mode. `dl sessions serve --sandbox-host` accepts
  host enrollments that list `lanes`. An older CLI cannot open the state of a runner that this version has
  used for interactive chat.

## 0.225.1 — Agent guidance for optional tools

- The [bundled CLI skill](cli-skills.md) now guides agents through plugin ownership
  checks and links to saved sessions without uploading local conversations.
- The catalog includes `dreamlake-session-sync`. Install it with
  `dl skill install dreamlake-session-sync` for setup, source management,
  sync checks and [migration](https://docs.dreamlake.ai/session-sync/migration).
  Installing the skill leaves plugin installation and upload consent separate.

## 0.225.0 — Optional tools and local session sync

- The installers and CLI updater handle the CLI alone. Add [official plugins](cli-plugins.md)
  explicitly. Existing standalone DreamBot and Nymph installations keep their ownership.
- Login no longer offers compute setup. New [Nymph](https://cli.dreamlake.ai/nymph) enrollments start with
  Coding Agent history collection off.
- [Session Sync](https://cli.dreamlake.ai/session-sync) supports local Codex and Claude Code directories,
  separate grants, full or metadata-only sync, background collection and rollback.
  Follow the [migration guide](https://docs.dreamlake.ai/session-sync/migration)
  for an existing collector. Remote `dl sessions sync` still discovers metadata.
- Memo and Artifact links send metadata only. An older
  `DREAMLAKE_CONVERSATION_FILE` setting is ignored. For an approved file,
  use [explicit upload](cli-sessions.md#optional-conversation-upload-0790).

## 0.224.0 — Evidence for reviewing an agent's tools

- `dl agents suggest-tools --evidence <file>` saves the instructions, chats and tool descriptions behind the advice in a private file, for a person or a coding agent to review. See [Suggest tools from past chats](cli-agents.md#suggest-tools-from-past-chats).

## 0.223.0 — Stages of one session

- TypeScript agents accept `stageOf` to group successive objectives of one session. See [Stages of one session](https://cli.dreamlake.ai/workflows/live#stages-of-one-session).
- `dl agents suggest-tools <agent>` compares an agent's tool list with your recent chats and the agent's instructions, and says what to add or check. It saves only with `--apply`. See [Suggest tools from past chats](cli-agents.md#suggest-tools-from-past-chats).

## 0.222.0 — Chat with one of your agents

- `dl agents chat --agent <name>` chats with an agent from your namespace instead of the built-in one, like picking it with `/agent` in the browser. `dl sessions chat` has the same option. See [Chat with the built-in agent](cli-agents.md#chat-with-the-built-in-agent).
- If the agent is missing or unavailable, the command says why and sends no message. Agents that require arguments are not supported yet.

## 0.221.0 — Live workflows

- [Live commands](cli-workflows.md#live-workflows) stream changes to a canvas. Watch a session in the terminal or export its history.
- Preview a local Claude Code or Codex run with `dl workflow recover show --dry-run` before sending it.
- TypeScript programs can use `@dreamlake/dreamlake-cli/workflow` or `client.workflow(namespace)` in the API.

## 0.220.0 — Preview and run a frozen Dash grid

- Use `dl dash grid register --dry-run` to preview a grid from a trusted research-template checkout. Register the frozen rows and inspect them with `dl dash grid read`.
- Select a row with `dl dash grid tui` or `dl dash grid run --slug`. With a saved submission receipt, use `dl dash grid reconnect` to verify the same attempt. This first version requires a direct CPU host and shared storage. See [Registered Dash grids](cli-experiments.md#registered-dash-grids).

## 0.219.0 — A busy server is asked again, and missing output is explained

- `dl run` and `dl runnable run` send a submission again when the server was busy, with the same request ID, for about a minute at most. Before, they failed with HTTP 409. The message for every other HTTP 409 now says what is wrong, such as a host that is not online.
- When a host does not send the output of runs, `dl run` and `dl runs logs` say so and name the setting. Before, they printed nothing. See [Runs](https://cli.dreamlake.ai/runs#when-a-host-sends-no-output).

## 0.218.0 — Copy Memos across workspaces

- `dl memos copy MEMO_ID --namespace alice --to acme` creates a private, unfiled copy of the saved text, attachments and cover. The original keeps its own ID, history and shares.
- On supported servers, `dl memos transfer` preserves visibility, links and project access. The review tells you when a destination Owner must accept the project grants. See [Memo transfers](cli-notes-transfers.md).

## 0.217.0 — Find what you asked in a session

- Use `dl sessions search "swap the solver" --semantic --user-only --archived include` to search your questions without matching assistant replies. The filter uses the recorded speaker, so it can include pasted text. Older servers that cannot confirm the filter return an error.

## 0.216.3 — Complete output through a pipe, and the right bundle size

- A large result that `dl` sends to another program, as in `dl bundle info REF --json | jq`, now arrives complete. Before, the end could be missing, and the exit code was still 0.
- For this, `dl` waits at exit until the other program has read everything or closed the pipe. A script that waits for `dl` to end before it reads the output can hang on a result over about 64 KB. Read while `dl` runs; in Python, use `communicate()`, not `wait()`. Windows does not change.
- `dl bundle info REF@N` shows the size, file count and entries of version N. Before, it showed those of the latest version.

## 0.216.2 — Antigravity (AGY): a refused message no longer locks the runner

- When `dl sessions serve --agy` refuses a message before it starts AGY, only that message fails or is cancelled, and the runner goes on or stops cleanly. Before, it stopped and could not use its state folder again. This happened when a message arrived while the runner was stopping, was cancelled early, or had too little time left, when the folder could not be opened, and when the built-in agent asked for something that the runner does not allow. A chat whose first message is refused needs a new chat. [AGY runner](cli-sessions-control.md#canonical-agy-runner-cli-02028)

## 0.216.1 — A worker can finish its work before it stops

- On Linux, when the service of an enrolled host stops or restarts, commands and tracked runs that Nymph waits for can finish. Before, they ended at once. Nymph waits up to 60 seconds by default, and the service gives it 90 seconds.
- **A Linux host that is already enrolled gets this only when you enroll it again**; that restarts Nymph once. `dl hosts upgrade` does not change it. For a worker of an Ssh provider, run `dl provider disconnect` and then `dl provider connect`.
- A program that you left running in the background on the host, for example with `nohup`, is now ended without a warning after Nymph has stopped. Before, it got SIGTERM first.
- `dl nymph restart` waits up to 120 seconds on Linux for the restart. Before, it was 30.
- macOS does not change. The enrollment example for macOS no longer names an old Nymph version.

## 0.216.0 — Antigravity (AGY): newer versions, and saved sessions

- `dl sessions serve --agy` accepts AGY 1.6.3 or newer on Linux x64. Before, it accepted only one build of 1.6.3. It checks the installed AGY when it starts, and again when AGY has updated itself. [AGY runner](cli-sessions-control.md#canonical-agy-runner-cli-02028)
- When the first message of a chat fails before AGY opens a session, for example because AGY is not signed in, the runner goes on with the next message. Before, it stopped and could not use its state folder again.
- The runner finds a sign-in that you made over SSH, when `SSH_TTY`, `SSH_CLIENT` or `SSH_CONNECTION` is set for it.
- When AGY has no model to use, the turn fails before the prompt is sent.
- `dl sessions register --provider agy` saves an AGY session that you started yourself. It is private unless you choose otherwise, and Memo and Artifact writes from inside that session link to it. DreamLake cannot open it, send it messages or store its transcript. This needs the matching DreamLake server. [Sessions](cli-sessions.md)

## 0.215.4 — Neutral addresses in the examples

- Neutral addresses and machine names in the help, the docs and the AWS template.
- The AWS template still refuses the protected workspace instance. It now compares a digest of the instance ID.

## 0.215.3 — Memo saves with changes far apart

- Saving a memo no longer fails when its changes are far apart.

## 0.215.2 — Neutral examples in the help

- Neutral example names in the help and the docs.

## 0.215.1 — Neutral examples

- Neutral example names in an error message of the TypeScript client.

## 0.215.0 — A saved login stays with its server

- The login that `dl login` saves is sent only to the server it was saved for. With `--remote`, `--url` or `DREAMLAKE_REMOTE` set to another server, a command stops before it asks that server, and says how to log in there. `--token` and `DREAMLAKE_API_KEY` work for any server, as before. [Overrides and storage](cli-environments.md#overrides-and-storage)

## 0.214.0 — Access rules, and more that every member may do

- `dl org rule` limits who may add hosts, launch machines, or change and run CI/CD, for an organization, one provider or one GitHub repository. Without a rule every member may. `dl org rule set` names teams and people, and prints the old and the new rule. TypeScript: `dl.accessRules(org)`. [Access rules](cli-organizations.md#access-rules)
- When a rule stops you, every command shows the server's sentence, which says who may.
- Members no longer need an owner to launch machines on a provider, to connect GitHub and run CI/CD, to rename a bundle, to create a team, to change an organization's name and description, or to accept a shared project. Help, hints and these pages now say so. [Permissions](cli-organizations.md#permissions)
- When DreamLake does not answer for a moment (HTTP 502, 503 or 504), most commands and the TypeScript client ask twice more, but only for reads. If that fails too, they say "DreamLake did not answer, try again". A write is not sent again.
- `dl bundle --help` lists the files of a robot task and says that `vuer-lab evaluate` runs it. `--kind` lists the entry kinds. `dl benchmarks` says which releases `show` and `run` accept.
- The DreamLake GPU label in the examples is `dreamlake-gpu-rtx5090`. [CI/CD with GitHub Actions](https://cli.dreamlake.ai/cicd)
- These changes need the matching DreamLake server.

## 0.213.0 — API tokens, trusted GitHub repositories, and `dl cicd`

- **Changed:** `dl cict` is now `dl cicd`, and `dl.cict(ns)`, `dl.cictPlatformAdmin` and the `Cict…` types are `dl.cicd(ns)`, `dl.cicdPlatformAdmin` and `Cicd…`. The old names are gone; update your scripts. [CI/CD with GitHub Actions](https://cli.dreamlake.ai/cicd)
- `dl tokens create` makes a named token for a script: limited to the bundles and Dash projects you name (or `--full`), always expiring, and revocable with `dl tokens revoke`. Use it as `DREAMLAKE_API_KEY`. TypeScript: `dl.tokens`. [API tokens](cli-auth.md#api-tokens)
- `dl cicd github trust` lets the workflows of a GitHub repository sign in without a stored key. In the job, `dl login --github <namespace>` signs in the later steps for a short time, and sets `DREAMLAKE_DASH` when the job may write to exactly one Dash project. TypeScript: `dl.cicd(ns).trusts`. [Trusted repositories](https://cli.dreamlake.ai/cicd#trusted-repositories)
- `dl profile` says when an API token was refused or the server could not be reached, and saved sessions hide API tokens that appear in their text.
- `dl codex` now saves a session that started subagents. Before, it counted their files as separate sessions and saved none. When it cannot save one, the command it prints keeps the namespace and stays private. [Start Codex under DreamLake](cli-sessions.md)
- The token and CI/CD commands need the matching DreamLake server.

## 0.212.0 — Updates add a missing DreamBot

- `dl self-update` now installs DreamBot (`dreambot`) when it is missing. After an automatic update, your next `dl` command installs it in the background. An existing `dreambot` is never replaced, and adding DreamBot itself does not change the CLI version, channel, pin or login. [How updates add DreamBot](cli-installation.md#dreambot)
- **If you installed with `--cli-only` before this release,** the installer did not record that choice, so an update installs DreamBot. To prevent it, create the empty file `~/.dreamlake/cli-only` before you update. From this release on, the installers record the choice for you.
- On Windows, only `dl self-update` installs DreamBot. Other commands tell you how to add it.
- `dl sessions upload-conversation` accepts Codex subagent exports and files up to 256 MiB, and says why a file is refused, with a `code` and `hint` in `--json`. A subagent's upload leaves out the history copied from its parent. [Conversation upload](cli-sessions.md#optional-conversation-upload-0790)
- Session registration retries when another update is in progress.
- New installs and `dreambot self-update` get DreamBot 0.1.3. When `dreambot -p` loses the answer to a request, it now keeps the request ID and tries once more without starting the task twice. If the outcome is still unknown, it reports `outcome_unknown` and the command to run next. To get it on a computer that already has DreamBot, run `dreambot self-update`.

## 0.211.0 — Share a compute connection

- `dl lakeshore share <connection> --with <namespace>` lets everybody in another organization, or one person, run Python functions through a management connection, without joining the organization that owns it. They see only their own runs. `dl lakeshore shares` shows with whom it is shared, and `dl lakeshore unshare` ends a share. Only owners can use these commands. Share only with people whom you trust to run code on your machines. [Share with another namespace](https://cli.dreamlake.ai/lakeshore-connections#share-with-another-namespace)
- `dl lakeshore list --shared` shows what other namespaces share with yours, and how to choose it. The TypeScript client has the same operations: `lakeshores(ns).share`, `shares`, `unshare` and `listShared`.
- Sharing needs the matching DreamLake server; an older one is reported as such, and nothing is changed.

## 0.210.1 — Bring project guidance into new agent setups

- [`dl init`](cli-skills.md) now includes the updated DreamLake CLI skill. It guides agents to check project and folder instructions, find [linked sessions and agents](cli-projects.md#link-sessions-and-agents-to-folders-and-bindrs), and [resume existing tasks](cli-tasks.md#pick-up-a-task).
- To refresh an existing setup, use [`dl skill update`](cli-skills.md). Review the reported local edits before replacing any files.

## 0.210.0 — Link saved sessions and agents to folders and Bindrs

- Use [`dl associations`](cli-projects.md#link-sessions-and-agents-to-folders-and-bindrs) or the TypeScript client's `associations` methods to add, find or remove references. You can list either side without launching an agent, sharing a transcript or granting terminal access. These commands require the matching server.
- [`dl agents list --project`](cli-agents.md#project-affiliation) now finds built-in agents filed in the project, including nested folders, and keeps external agents' declared project affiliations.
- [`dl tasks --help`](cli-tasks.md#pick-up-a-task) now shows how to find existing work in a project, read its notes and events, and hand it off with evidence.

## 0.209.0 — Choose the cluster for Python functions

- `dl lakeshore use <namespace>/<connection>` chooses the cluster that runs your Python functions, for one project or for all your projects. `dl lakeshore status` shows which one is used and why, and `dl lakeshore reset` removes the choice. Your default namespace and the place of your files do not change. [Choose the cluster](https://cli.dreamlake.ai/lakeshore-connections#choose-the-cluster-for-your-python-functions)
- The choice needs the Python package `dreamlake-lakeshore` 0.6.4 or newer. An older version does not know it and uses your default namespace.
- When `dl` changes a setting in `.dreamrc`, it now leaves the rest of the file as it is, comments and blank lines included. Only a file with an unusual layout, for example one written in braces, is still formatted anew. A file that is not UTF-8 text is not changed; save it as UTF-8 first. [The `.dreamrc` file](cli-dreamrc.md)

## 0.208.0 — Saved-session conflict guidance

- When optional saved-session registration fails after content is saved, the warning preserves recognized conflict codes and distinguishes existing-session linking from a metadata retry. Cross-namespace conflicts do not create a session copy, change visibility or replay saved content. Error-body reads remain bounded by the existing registration deadline. [Session affiliation and recovery](cli-sessions.md)
- Includes the previously merged internal verified clean-relay staging over pinned commits. Public clean launch remains disabled; staging tests do not qualify a real provider or activate a new runtime path. [Internal clean integration](cli-sessions-control.md#inactive-clean-commit-integration)

This is a release candidate. Required source and native packaging checks, production publication, fresh installed readback and matching live docs publication are separate gates. The bundled skills pin remains `v2026.12.25.1`.

## 0.207.0 — Resource listing and bounded SDK runs

- `dl sandboxes resources list` and TypeScript `sandboxes(ns).listResources()` observe one bounded directory page. Continue with the returned opaque cursor and exact directory identity; changed directories refuse the old cursor. Matching backend and consented host support is required. [List one directory page](https://cli.dreamlake.ai/sandboxes#list-one-directory-page)
- TypeScript `processes(sandboxId).run()` starts literal argv once and observes sequential log pages within explicit time, page and output limits. It does not write or close stdin, cancel the process, or retry a start. Partial progress and uncertain outcomes remain explicit. [Bounded SDK runs](https://cli.dreamlake.ai/sandboxes#run-literal-argv-with-bounded-output)
- Includes the internal DSH v2 child-aware reader and journal reconciliation. Both public launch pins remain unset; this does not activate DSH or qualify a real provider. Generated installed-consumer evidence is separate from public-package and live-provider qualification. [Internal managed caller](cli-sessions-control.md#internal-dsh-managed-caller-unreleased-disabled)

CLI 0.207.0 is published from source `8e549856`. Fresh isolated native and npm installations passed on Linux x64, and all eight platform binaries matched their published hashes; this does not claim execution on all eight platforms. All 1,047 shipped SDK files matched the reviewed build, including 1,044 compiled JavaScript/declaration files. Embedded skills passed 170 file readbacks across the native and npm distributions.

The public installed TypeScript SDK passed 64 bounded-run cases and 208 directory-list cases on each of Node and Bun: 272 distinct cases, 544 executions. These generated loopback checks do not establish live TypeScript host or provider qualification. Matching backend and consented host support remain required; docs publication is a separate step.

## 0.206.0 — Pipe input and EOF

- The TypeScript SDK adds `processes(sandboxId).writeStdin()` and `closeStdin()` for an existing ordinary pipe process. Write sends canonical base64 bytes; close queues EOF after preceding acknowledged writes. Neither method targets a PTY or creates a process. [Write bytes and close stdin](https://cli.dreamlake.ai/sandboxes#write-bytes-and-close-ordinary-stdin)
- Each call sends one POST with a caller-supplied stable operation ID. An acknowledgement means queued, not consumed or durably delivered. The SDK does not retry; after an unknown outcome, do not resend with a new identity. Exact replay depends on the original daemon retaining the operation.
- Matching backend and host support is required. CLI 0.206.0 is published and its fresh native/npm installation is verified. The installed TypeScript API passed the shared 84-case stdin corpus on Node and Bun; all 1,044 compiled files matched the reviewed build. No new CLI command or provider capability is enabled.

The backend rollout is verified. A separate selected-host test using Python 0.70.7 consumed exactly 259 bytes, replayed an acknowledged write without adding duplicates, closed EOF and completed cleanup. That is Python live-host evidence, not a live test of the TypeScript SDK. The later bounded `run()` helper is not included in CLI 0.206.0.

## 0.205.0 — Compute nodes

- `dl queues worker-compute <prefix> <worker-id> --enable` makes a worker's machine a compute node: a machine that serves function runs. `--disable` takes it back; runs that are already on the machine go on. Without an option the command shows the state, and why a compute node gets no function runs at the moment. [Choose which machines run functions](https://cli.dreamlake.ai/queues#choose-which-machines-run-functions)
- `dl queues workers` has a column `compute_node`, and the TypeScript SDK has `setWorkerComputeNode`.
- Changing the switch needs `lakeshore:use` on the connection. A Lakeshore service or DreamLake server that does not know compute nodes is reported as such, and nothing is changed there.
- `dl sandboxes resources reference` returns the reference of a path relative to the sandbox cwd, and `dl sandboxes resources read` reads one byte range with it, as base64. These are bounded observations of existing consented exports, for a server with the resource routes; a reference grants no access. [Observe resource references and byte ranges](https://cli.dreamlake.ai/sandboxes#observe-resource-references-and-byte-ranges)

- Includes ordinary trusted-repository Claude binding through the same canonical chat and common execution sandbox. Admission remains off and the production qualification table is empty; no real executable is qualified or provider activated. [Local canonical sandbox](cli-sessions-control.md#ordinary-local-canonical-sandbox-source-only)
- Fixes idle shutdown for ordinary local and clean runners: SIGINT/SIGTERM joins an issued claim, then retires only after a known empty reply and acknowledged, released work. A late command or uncertain reply retains the lock without execution, retirement or retry. [Shutdown limits](cli-sessions-control.md#ordinary-local-canonical-sandbox-source-only)

Generated installed npm/native fixtures exercised the corrected shutdown and same-chat two-turn path with a private fixture executable. This is not real-provider qualification or fresh public-package installation evidence; matching package and live-docs readbacks remain separate.

## 0.204.1 — Bounded SDK log iteration (release candidate)

- The TypeScript SDK's `processes.streamLogs()` reads log pages on demand with a total observation budget, page limit and explicit end reason. It preserves binary and PTY chunks, drains retained terminal output, and stops on gaps or unavailable output without resetting the cursor.
- This candidate corrects the initial implementation included in the 0.204.0 source: an earlier request timeout or caller cancellation remains an error when joined cleanup later crosses the total budget. Only the iterator's own deadline ends with `deadline`; it does not mean the remote process completed.
- Aborting observes and joins the local read; it does not cancel the remote process. A supplied transport that ignores abort may outlast the budget. There is no prefetch or automatic retry. See [the TypeScript API](https://cli.dreamlake.ai/dev/typescript-api#bounded-log-iteration-02041-candidate).

CLI 0.203.2 does not include this iterator. These are candidate-version facts, not a claim that 0.204.1 is publicly available. Native/npm publication, installed SDK checks and live docs remain separate release steps; this release does not establish Python, Go, Rust or live-host parity.

## 0.204.0 — Members can start function runs

- `dl lakeshore update <connection> --members-may-run on` lets the members of an organization start Python functions on a management connection. It is off by default, only owners can change it, and `off` takes it back. Members can cancel their own runs also after that.
- `dl lakeshore show` prints the setting where it can be on; `--json` has `membersMayRun`.
- A server that does not know the setting is reported as such, and nothing is changed there.

Members need `dreamlake-lakeshore` 0.6.2 or newer to start runs.

## 0.203.2 — Registration diagnostics and inactive clean integration

- Target relays retain a closed registration failure phase and code while registration is unobserved. A later exact GET that confirms registration clears the obsolete diagnostic. This adds no registration retry, event replay, lease extension or new recovery action; unknown transport outcomes remain unknown.
- The package contains an internal, generated-test-only clean-commit runner integration. It stages a trusted exact commit into a private directory, binds the observed cwd through the existing canonical chat and common execution sandbox, and retains durable launch and settlement identities. It adds no public command or advertised clean capability. [Clean integration and limits](cli-sessions-control.md#inactive-clean-commit-integration)
- Source-only cleanliness excludes dirty and untracked source files. It does not provide a clean HOME/configuration, a new provider account or OS/container isolation. Unknown work retains its journal and lock; an expired lease is not proof that the process stopped.

Registration diagnostics and clean integration passed generated composition controls. Native/npm publication, fresh installed readback and live docs deployment remain separate release gates. Public clean and Claude context-fork activation remain off; real-provider clean qualification is still open. The bundled skill pin is unchanged.

## 0.203.1 — Wait for any command

- `dl sessions control wait-any` and the SDK's `sessions(ns).commands.waitAny()` observe 1–16 command IDs in one bounded request. They return the first observed terminal or unresolved lease state, or a timeout observation, without resending commands or falling back to serial waits. A matching server is required; older servers refuse the request. [Wait for any command](cli-sessions-control.md#wait-for-any-command-cli-02031)
- Ctrl-C stops and joins the observation's transport; it does not cancel the commands. Ledger state does not prove delivery, process exit or descendant cleanup.
- An internal clean-workspace helper can stage a trusted exact Git commit into a new private directory, excluding dirty and untracked files and refusing symlinks, gitlinks and unsafe repository metadata. It is not wired to a public command or runner capability and does not establish clean HOME, provider authentication or OS isolation.

Closed-runner continuation remains available from CLI 0.203.0 with its existing explicit recovery and uncertainty limits. Claude context-fork activation remains off. Native/npm publication, fresh installed readback and live docs deployment are separate release checks.

## 0.203.0 — Optional provenance for Memos and artifacts

- Provenance is optional context, never a publishing requirement. `dl artifact push` no longer stops when the source is missing, when an older server does not report artifact source support, or when the checkout origin differs from the saved repository. It keeps the saved association, warns once and sends no mismatched source. If the server refuses the repository fields, the version is registered without them. [Artifact source](cli-artifacts.md#artifact-source-optional-provenance)
- Pushes send `repoCommit` (the checkout `HEAD`) when it comes from the same repository as the sent or saved source, so servers that keep per-version provenance record the exact commit. `dl artifact meta set --clear-repo-url` removes the artifact-level association again.
- Inside a GitHub checkout, `dl memos create` and Memo body writes send the repository, directory and `HEAD` commit (`X-DreamLake-Source-Repo`, `X-DreamLake-Source-Path`, `X-DreamLake-Source-Commit`). Servers without Memo source support ignore them. `dl memos create` accepts `--repo-url` and `--repo-path`. Set `DREAMLAKE_SOURCE_DETECTION=0` to turn automatic detection off. [Memo source](https://cli.dreamlake.ai/notes/source)
- `dl sessions search "QUESTION" --semantic` finds saved sessions by meaning. Each result shows its relevance, best passage and a link that opens the session with that passage highlighted; `--json` lists every passage with its own link. A keyword search with no results suggests this form. The TypeScript SDK adds `sessions().semanticSearch()`. [Search by meaning](cli-sessions.md#search-by-meaning-02030)
- New `dl memos source MEMO` shows, sets (`--repo-url`, `--repo-path`, optional `--commit`) or clears (`--clear`) a Memo's source through the metadata route. `dl memos list` shows a `SOURCE` column when a Memo has one, and `--json` includes `source`. The TypeScript SDK adds `memo.setSource()` and `MemoRow.source`.

## 0.202.11 — App write outcomes

- `dl apps prepare` and `dl apps confirm` say what happened to a write: carried out, not carried out (with the reason and next step) or unknown. An expired Gmail sign-in tells you to reconnect; a rate limit tells you to wait. When the outcome is unknown, the command says so and tells you to check the receipt before you try again. [Outcomes](https://cli.dreamlake.ai/apps#outcomes)
- **Changed exit status:** `dl apps prepare` now exits with 1 when the returned `state` is anything other than `completed` or `prepared`. Earlier versions exited with 0 for every returned receipt.
- Help and docs now say that `prepare` runs the write at once when the tool is set to always allow, and that `check` doesn't prove that the app still accepts the sign-in.
- The package also contains the runner code for Claude context forks. It is not activated, and `dl sessions serve` does not advertise it. [Status](cli-sessions-control.md#claude-context-forks-source-implementation-not-activated)

Gmail refusals and lost responses were tested with simulated answers, not a live account. The bundled skill pin is unchanged.

## 0.202.10 — DreamBot 0.1.2

- New installs and `dreambot self-update` get DreamBot 0.1.2. It tells DreamBot which entry (the terminal, `dreambot -p` or `--read-only`) and which caller (you, Claude Code, Codex or agy) each session and message came from. This is for analytics only and grants nothing. Set `DREAMBOT_CALLER` when one agent starts another. [DreamBot](cli-installation.md#dreambot)
- `dl launch` and `dl runnable execute` say what to use instead when the service refuses a host launch, and their help says that host launches are being switched off. Commands that wait for a run stop when it is `lost`.
- `dl sessions recover-runner` recovers one idle target runner, once, into a new private state directory. It runs only when you call it, keeps the old directory and lock, and never resends an uncertain request. It has not yet been qualified against a retained live runner. [Recovery and limits](cli-sessions-control.md#first-idle-target-runner-recovery-cli-020210)

## 0.202.9 — User-local target provider discovery

- Retained target workers search absolute `PATH` entries first, then the current user’s absolute `HOME/.local/bin` for the selected Claude or Codex executable. This supports conventional user installations when a noninteractive host connection omits that directory from `PATH`.
- Probe and turn use the same resolver. It requires an executable regular file, ignores relative search paths, and does not source shell startup files, scan provider version directories, install a provider or change global configuration.
- A probe still reports `auth: not_checked`; finding the executable proves neither sign-in nor model availability. Existing failed or unknown setup records are retained without automatic probe or create retries.

Generated provider fixtures cover PATH precedence and the fallback through probe and turn. Previously installed worker versions keep their existing behavior until a caller explicitly selects a reviewed new worker release. Backend setup asset selection, real-provider acceptance and AGY/DSH activation remain separate. See [retained worker discovery](https://cli.dreamlake.ai/sandboxes#retained-workers-and-target-execution-cli-02023).

## 0.202.8 — Canonical AGY runner opt-in

- `dl sessions serve --agy` adds an exclusive, off-by-default runner mode for an AGY thread in the same canonical chat. It requires an explicit namespace, private absolute state directory, trusted local repository and an existing full-access permission ceiling; it never raises that ceiling automatically.
- Support selection accepts the reviewed Linux x64 AGY 1.6.3 executable and uses the current Unix user's ordinary signed-in profile. The CLI does not install AGY, sign in or copy credentials. Matching backend, Studio and GUI admission gates are enabled separately.
- Durable command records preserve opaque native identity, event acknowledgements and unknown outcomes. Unknown registration, delivery or finish is quarantined without automatic mutation retries. Lower permission modes are refused; cooperative writer ownership does not provide OS isolation.

Generated ACP and actual local Studio/backend/Mongo composition fixtures passed on the accepted runtime source. Support selection and these fixtures do not establish live provider authentication or a published canonical AGY turn. Output remains bounded to 4095 worker events plus end, 256 KiB of text and 64 tools; fragmented output can reach the event limit first. DSH activation remains off, the native Toolbox qualification table remains empty, and the bundled skill pin is unchanged. See [AGY setup and limits](cli-sessions-control.md#canonical-agy-runner-cli-02028).

## 0.202.7 — Claude child activity

- Supported Claude task lifecycle events now appear as one `claude_native_child` activity in the existing chat thread. The root native session, task ID and run ID determine its stable identity; repeated notifications do not add duplicate activity rows.
- Child lifecycle metadata stays separate from the parent Agent/Task tool call. Child text, arguments, results, summaries and private history are not forwarded. A native child does not create a canonical reply thread or establish a complete native child tree.
- Missing or malformed lifecycle identity, unsupported status, or an unfinished child cannot manufacture successful completion. Codex child lifecycle mapping remains unsupported.

Generated parser, runner, real backend/Mongo/Studio carrier and browser-component fixtures passed. One selected-host Claude qualification observed a matching task start/completion and joined its owned process group; it did not prove published end-to-end canonical delivery. Published native/npm and selected-host chat acceptance are separate release gates. Internal AGY and DSH integration remains off, and the native Toolbox qualification table remains empty. See [Claude child activity](cli-sessions-control.md#claude-child-activity-cli-02027).

## 0.202.6 — Sandbox terminal processes

- `dl sandboxes processes start` accepts paired `--terminal-cols` and `--terminal-rows` to request a PTY with an explicit initial size. Arguments remain literal; the caller chooses the executable and any `TERM` value. Existing pipe requests and older responses that omit terminal metadata remain supported.
- `dl sandboxes processes terminal write` sends 1–16384 bytes as canonical standard base64. `terminal resize` changes the current size. Both require the sandbox generation and a caller-chosen operation ID, validate before namespace lookup and send one request without automatic retries.
- `accepted` reports admission, not that the process consumed input or reacted to a resize. After a possibly delivered request, failure remains outcome unknown. Retain its identity; do not retry with a new ID. Current size changes do not rewrite the process's initial dimensions.
- PTY output uses the `pty` stream derived from the backend's validated immutable terminal tuple. Input and resize share bounded retained operation IDs; cancellation remains available at saturation. There is no implicit EOF, interactive attachment or stdin forwarding.

The matching backend must finish its reviewed rollout before these commands are used. Source and generated-fixture validation do not establish selected-host PTY acceptance, common-chat terminal rendering, provider authentication or replacement-writer behavior. The native Toolbox qualification table remains empty, and the embedded skill pin is unchanged. See [terminal commands and limits](https://cli.dreamlake.ai/sandboxes#run-on-a-terminal).

## 0.202.5 — Target relay opt-in and npm cancellation

- `dl sessions serve --target-worker-relay` lets a host-bound runner relay target commands to a retained worker. It is off by default and requires `--sandbox-host` and a private, absolute `--state-dir`. Target commands keep their existing conversation and thread identity and never fall back to local execution.
- The relay saves command records before dispatch. After an unknown result, it stops and retains those records; a later start observes the exact command with GET requests instead of repeating its start. The internal target transport is not exported from the SDK root.
- The npm launcher forwards `SIGTERM`, `SIGHUP` and non-terminal `SIGINT` to its owned native child, then waits for the child and its output to close and preserves its exit status. The existing password file-descriptor checks remain. An `EACCES` retry happens only when the child is known not to have started.
- Foreground terminal Ctrl-C keeps its existing behavior. Direct-PID `SIGINT` with terminal descriptors remains unsupported: the launcher cannot distinguish it from a signal already delivered to the foreground process group.

The published native Linux worker 0.202.3 was verified separately from its npm launcher, whose cancellation failure remains part of that older release's history. This release repairs the npm wrapper; it does not establish provider authentication or end-to-end target execution. A retained installation with `workerProtocol: null` and a probe with `auth: not_checked` are not sign-in evidence. Automatic shared setup and real-provider acceptance remain separate work.

The native Toolbox qualification table remains **empty**, so `--native-toolbox` refuses and no Toolbox capability is advertised. The bundled skill pin is unchanged. See [target relay setup and limits](cli-sessions-control.md#opt-in-to-the-target-relay), [retained workers](https://cli.dreamlake.ai/sandboxes#retained-workers-and-target-execution-cli-02023), and [target SDK records](https://cli.dreamlake.ai/dev/typescript-api#run-bound-native-tools-and-target-records-cli-02023).

## 0.202.4 — Policy entries in bundles

Use `kind: "policy"` to describe a component that chooses actions. A policy can depend on a `sim` entry in the same bundle or a pinned version of another bundle. Update older clients before publishing these manifests. The entry kind does not grant permission to run a policy or change file access.

## 0.202.3 — Retained workers and gated native tools

- The native CLI includes an internal installer for an immutable worker at an exact version, platform and checksum. It preserves the normal launcher and shell configuration. The installation receipt still reports `workerProtocol: null`; a separate no-model probe checks the local worker/provider interface and reports `auth: not_checked`.
- Native and npm packages dispatch the closed worker and probe selectors before normal account/settings startup. Native binaries now use an explicit entry module; Windows installation and command-alias checks passed after earlier CI exposed missing dispatch. npm cannot be retained as a native worker.
- The SDK adds run-bound native Toolbox methods and target environment/command records. `--native-toolbox` requires private state and a release-qualified provider/version table. **That table is empty**, so the flag refuses and no Toolbox capability is advertised. Unknown calls are observed by exact identity, never resolved by repeating an invoke POST.
- Public target execution remains refused before local preparation or provider work. The runner does not advertise target relay support or invent completion after a target or malformed claim. Automatic target setup and real target execution still require their separately supported server and caller paths.

Generated fixtures exercised the repository’s compiled JavaScript entry and retained Linux binary against a pinned backend parser. The published retained Linux worker separately passed all 12 native cases, including probe, new/continued turns, cancellation and output limits. The generated, published npm launcher is a different entry: its cancellation case failed because stopping the wrapper did not stop its native child. That correction remains open; the full 25-case published-package check has not passed. These are generated-provider compatibility checks, not real provider sign-in or remote execution acceptance. Provider completion, unresolved tool effects and unclosed local work retain their separate accounting.

The embedded skill remains v2026.12.23.1. No provider authentication, global configuration or machine provisioning is performed by this release. See [runner limits](cli-sessions-control.md#native-toolbox-and-retained-target-workers-cli-02023), [retained workers](https://cli.dreamlake.ai/sandboxes#retained-workers-and-target-execution-cli-02023) and the [SDK contract](https://cli.dreamlake.ai/dev/typescript-api#run-bound-native-tools-and-target-records-cli-02023).

## 0.202.2 — Guarded setup for an enrolled runner host

- `dl sessions serve --state-dir ABS --sandbox-host namespace/group/host` uses the selected host's existing local Nymph enrollment to bind a runner before it accepts work. It requires the matching server protocol and your personal runner namespace; it does not enroll a machine or change provider authentication.
- Setup saves each registration and proof intent before sending. A confirmed clean retirement permits restart with the same runner identity and an archived prior generation. Unknown outcomes remain recorded and are never automatically replayed or repaired by choosing another identity.
- The TypeScript API adds `sessions(ns).runners.sandboxBindingCapabilities`, `get`, `sandboxRegister` and `retire`. These perform remote protocol operations only; they do not read a local key or start a runner.
- The signer accepts the supported file-explorer and session-archive enrollment tables while preserving strict authority and filesystem checks.
- Quoted session-search phrases now match whitespace runs, including line breaks (#921).

Two setup generations passed on one selected Linux host using the reviewed candidate: same runner and context, distinct bindings, exact predecessor/archive checks and confirmed offline retirement. Both handled zero provider commands. An earlier generation-two HTTP 409 remains unexplained and its unknown local record is retained; the fresh result does not erase that failure.

This adds no OS isolation, remote process placement, target-worker installation or general provider readiness. An existing supported enrollment and private runner state are required. The embedded skill remains v2026.12.23.1; DSH support remains internal and unused. See [host-bound setup](cli-sessions-control.md#bind-this-runner-to-its-enrolled-host) and the [guarded API](https://cli.dreamlake.ai/dev/typescript-api#guarded-runner-setup-api).

## 0.202.1 — Runner-to-host sandbox bindings

- `dl sandboxes bindings create`, `prove`, `read` and `revoke` manage a record that ties one session runner to one exact host enrollment (#919). The TypeScript API adds the matching `sandboxes(runnerNs).bindings.create`, `prove`, `get` and `revoke`.
- `--namespace` is required and names the runner owner's personal namespace; your active login is not used in its place. The host's namespace is a separate value, `--host-namespace-id`.
- You choose the `--request-id` for `create`, and the command prints it before it sends the request. Each command sends one request and never retries.
- A change is reported as `refused` only when the server's answer rules out that it was applied. Any other failure after sending is `unknown`: keep the request ID and its input, or the binding ID, and read the current state before you send anything else.

Limits:

- These commands sign nothing, and no signer is configured for you. You submit a signature that a separately configured signer already made.
- Rotated host keys do not work yet. The first deployed server version checks a signature against the host's original enrollment key.
- A complete signed binding on a live server is not yet verified. A binding adds no isolation and does not choose where a sandbox runs.

This needs a server that has the sandbox binding routes. See [Bind a runner to a host](https://cli.dreamlake.ai/sandboxes#bind-a-runner-to-a-host) and the [TypeScript API](https://cli.dreamlake.ai/dev/typescript-api#runner-bindings). The other sandbox and process commands shipped in 0.202.0. The embedded skill remains v2026.12.23.1.

Also in this release: internal DSH journal support for capturing, handing off and committing output in bounded steps (#916, #917, #918). Nothing uses it yet, and it adds no DSH command, runtime or runner capability.

## 0.202.0 — Match snippets in session search

- `dl sessions search` and `dl sessions list --query` print up to 3 short excerpts under each result row, so you can see where the words matched in the uploaded conversation text. Every occurrence of each search term is bold when the output is a terminal; piped output and `NO_COLOR` stay plain, and `FORCE_COLOR` turns bold on. A leading or trailing `…` marks an excerpt cut from longer text.
- `--json` returns the server's `match` object on each session unchanged. Rows without a match print as before.

This needs a server that returns match snippets. The embedded skill is pinned to [v2026.12.23.1](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.12.23.1).

Also in this release:

- Sandbox and literal-argv process API in the SDK and CLI (#907).
- DSH replay keeps attempt outcomes and uncertainty (#908).
- DSH no longer sends its plugin inventory in model requests (#910).
- Internal DSH waits for human input are bounded (#912).
- Owned DSH attempt history is projected into public event candidates (#913).
- skills.lock is bumped to v2026.12.23.1 (#914).
- Internal DSH journal operations are serialized, and turn-start claims are kept (#915).

## 0.201.3 — Separate runner state and standalone Codex sessions

- `dl sessions serve --state-dir <directory>` runs a separate runner with its own private identity and command journal. The path must be absolute, and one runner at a time holds the directory's lock. Without the flag, the runner keeps using `~/.dreamlake`.
- Malformed or incomplete state, such as a journal without its identity file, is refused before the runner registers and is left unchanged. After a crash the lock stays: check that the old runner has ended, then delete `session-runner.lock` yourself. Keep the other files.
- `dl sessions serve --codex-standalone` launches Codex tmux sessions with `--no-daemon`, so each runs in its own managed pane instead of the shared Codex app-server. It needs tmux and a Codex CLI that supports `codex resume --no-daemon`. Live sessions launched without the flag are refused, not replaced. The default is unchanged.
- On Linux with tmux, `--codex-standalone` provides the hosting that `--native-inbox` needs. It does not make a session ready by itself: the existing permission checks still apply, sessions bound to a native chat are still refused, and a new or relaunched session needs one ordinary turn first.

See [Separate runner state](cli-sessions-control.md#separate-runner-state) and [Codex outside the shared app-server](cli-sessions-control.md#codex-outside-the-shared-app-server). The embedded skill remains v2026.12.16.

## 0.201.2 — Codex native inbox

- `dl sessions control send <session-id> "message" --native-inbox` queues a message in the inbox of a live Codex session with `codex queue`, instead of typing it into tmux or running a headless turn. A busy session takes it later; an idle live session may start a turn at once.
- A `completed` receipt means Codex acknowledged the message, not that it was read or answered. An unclear outcome is reported as `uncertain`, and the message is never sent again automatically; check the conversation before you resend.
- The runner must be on Linux with tmux, and Codex must run the thread inside the session's managed tmux pane. Threads hosted by the shared Codex app-server, sessions bound to a native chat, and permission policies the runner cannot verify are refused before anything is queued. `--resume` is refused for now.
- The TypeScript API adds `nativeInbox` to the `send` command input and `codexQueueVersion` to runner capabilities.

This needs a server that accepts native inbox commands. See [Codex native inbox](cli-sessions-control.md#codex-native-inbox) for the full conditions. The embedded skill remains v2026.12.16.

## 0.201.1 — Bundle layers and preview rendering

Unpublished; these changes are included in 0.201.2.

- `dl scene compose` works with `bundle:` layers. It needs Python SDK 0.70.2 or newer; with an older SDK it stops before any download and prints the upgrade command. A layer `src` that selects a backend (`#entry:backend`) is refused.
- `dl bundle preview --render` and `dl bundle push` render thumbnails for MJCF `robot` and `scene` entries. The format is read from the model file, and a skipped entry names its real format.

## 0.201.0 — Saved environments and native chat runner

- `dl sessions environments` creates, lists, reads, updates, archives and launches saved execution environments. Launch names an exact environment revision and a stable request ID; uncertain replies retain those identities for inspection.
- The TypeScript API adds `sessions(namespace).environments` and the matching environment read/write/launch methods.
- `dl sessions serve` can carry Claude CLI and Codex CLI turns into canonical web chat. It advertises native chat support only after the local provider CLI passes the required stream-format probe. Public output contains assistant text, tool names/status and terminal state; provider reasoning, tool arguments and raw output stay out of chat events.
- Native event receipts are ordered and durable. A lost lease or ambiguous restart does not start another provider process; unresolved runner state requires inspection.

These features require the matching server environment/command APIs and canonical native chat gateway. Provider installation, existing authentication, and repository access must already be available to the selected runner. No Claude SDK or Codex app-server is used. See [Session control](cli-sessions-control.md). The embedded skill remains v2026.12.16.

## 0.199.0 — Memo search by meaning and title prefix

- `dl memos search QUERY --semantic` ranks the memos you can read by how well they answer the query and prints each one's best-matching section, line range, relevance and passage. `--folder` limits it to one `project/folder` subtree; `--limit` is 1–50 (default 10). Memos not yet indexed that contain the query literally are listed after the table.
- `dl memos search PREFIX --prefix` finds memos by title, slug or title-word prefix; `--include-archived` and `--limit` (1–50, default 20) apply.
- `dl sessions --prefix TEXT` lists your saved sessions by title prefix, honoring `--namespace`, `--archived include`, `--page-size` (1–50) and `--json`.
- The TypeScript API adds `memos(ns).semanticSearch()`, `searchMemosSemantic()` and `searchNamespacePrefix()`.

These modes need a server that provides `GET /memos/semantic-search` and `GET /namespace-search/prefix`. See [Create and find memos](cli-notes-getting-started.md) and [Terminal sessions](cli-sessions.md). This release keeps the embedded skill at v2026.12.16.

## 0.198.0 — USD references and Bundle validation

- `dl bundle usd-ref` prints a USDA reference token from an installed numeric pin. Use `--release` for the layout of a pulled dependency.
- `dl bundle check --strict-usd` requires OpenUSD and checks the stage, payloads and referenced files. The default smoke check is unchanged.
- `dl bundle push` and `--dry-run` report oversized stored manifests before upload and suggest how to split them.

See the [Bundle CLI reference](https://cli.dreamlake.ai/bundles/reference). This release keeps the embedded skill at v2026.12.16.

## 0.197.0 — Runnable execution binding API

The TypeScript API adds `runnables(namespace).executionBindings(runnable)`, `executionBinding(runnable, digest)` and `registerExecution(runnable, {binding, executionDigest?})`. These use the existing authenticated registry and preserve immutable binding records. Listing is limited to the newest 200 records; exact reads accept a full execution digest. Registration stores prepared binding metadata without uploading code or starting an attempt. [Runnable API](cli-runnable-api.md)

Python SDK 0.70.0 provides matching list/read/register methods. Partner run-only grants and customer execution are separate capabilities. This release retains the existing embedded skill; the revised inspection procedure will ship separately after its acceptance checks.

## 0.196.0 — Artifact search

`dl artifact search [query]` finds artifacts by a case-insensitive substring of the title, artifact ID or a tag, one page at a time, through the server's `GET /artifacts/search`. It takes `--namespace`, `--scope namespace|me` (`me`: yours plus shared with you), `--kind`, `--sort`, `--limit`, `--cursor`, `--deleted` (the Trash, members only) and `--json`, and prints the cursor for the next page after a full page. The TypeScript SDK adds `artifacts(ns).search()`. `dl artifact list` is unchanged. [Artifacts](cli-artifacts.md)

## 0.195.0 — Benchmark release names (breaking)

`dl benchmarks list` now lists benchmark releases and `dl benchmarks resolve REF` resolves one to its snapshot and hashes. `dl benchmarks benchmarks list` and `resolve` remain as aliases with identical output. The registry-distribution listing that `dl benchmarks list` printed through 0.194.0 is now `dl benchmarks distributions list`, with the same options, JSON fields, output and exit status; scripts that read distributions must switch to it and restart pagination. `dl benchmarks run` and `dl benchmarks jobs` now report an unreachable worker in one line naming its address instead of printing a stack. [Migration table](https://cli.dreamlake.ai/benchmarks#migrate-from-cli-01940-and-earlier) · [Harbor Framework CLI](https://cli.dreamlake.ai/harbor)

## 0.194.0 — Unified Memo search (breaking)

`dl memos search`, `dl memos grep`, `dl agents memos` and the TypeScript SDK search through the unified `GET /memos/search`. The removed search routes are not used, so this version requires a server that serves `/memos/search`. `memos(ns).search` and `memos.search({namespace, q})` require a nonblank query and refuse a nonzero offset together with a cursor; `memos(ns).list()` takes no query; `searchAllMemos` searches every readable namespace and returns typed groups and coverage. [Create and find memos](cli-notes-getting-started.md) · [TypeScript API](https://cli.dreamlake.ai/dev/typescript-api)

## 0.193.0 — Runnable names and agent references

Use `dl runnable rename old-name new-name` to keep the same ID and history. Retire a runnable with `dl runnable update new-name --retire` and bring it back with `--restore`. Declaration files now accept a name without a module. [Runnable API](cli-runnable-api.md)

Run `dl agents memos <agent-id>` to find visible memos that link to an agent. [Agent references](cli-agents.md#find-memos-linking-an-agent)

## 0.192.0 — DreamBot 0.1.1

New installs and `dreambot self-update` get DreamBot 0.1.1. The default Manual setting now sends new Slack reports immediately, including from older clients. Auto sends immediately only to listed destinations. Existing pending reports still require approval. [DreamBot](cli-installation.md#dreambot)

## 0.191.0 — DreamBot in the installers

The installers now install DreamBot (`dreambot`) after the CLI. DreamBot signs in with your CLI login and updates separately with `dreambot self-update`. Add `--cli-only` (PowerShell: `-CliOnly`, or set `DREAMLAKE_INSTALL_CLI_ONLY=1`) to install only the CLI. Rerun the default command to add DreamBot later; an installed CLI keeps its version and pin. If DreamBot cannot be installed, the CLI stays and the installer exits with status 3. `irm … | iex` no longer closes the PowerShell window, and `install.ps1` accepts running with no target under PowerShell 7.7. `dl hosts enroll --install-cli` installs only the CLI. `dreambot -p` works where the DreamBot and DreamLake services support it, as production now does. Elsewhere it answers with an error and sends nothing. [DreamBot](cli-installation.md#dreambot)

`dl bundle install` checks the locked installer and the restored file list and hashes against the published snapshot before any hook runs. [Install](https://cli.dreamlake.ai/bundles/lifecycle#install)

## 0.190.0 — Artifact tags

Use `dl artifact push --tags docs,guide` or `dl artifact meta set <id> --tags docs,guide` to replace an artifact’s tags. Omit tag options to keep the current list; use `--clear-tags` to remove it. Tags appear in `artifact list` and `artifact meta show`. Changes require namespace management access and a server that acknowledges the tag update. Metadata-only changes preserve the artifact version. [Artifact tags](cli-artifacts.md#artifact-tags)

## 0.189.0 — Local CLI errors and Nymph session warnings

Run [`dl telemetry errors`](cli-analytics.md#local-error-history) to see recent failures and session warnings. Use `--json` to match sent completions by UUID. With analytics enabled, parser errors and failures while signed out stay local. Session and SSH failures now include more specific codes. On Linux, `--nymph` reads classified session warnings from the systemd user journal without uploading them.

Bundle pushes now explain when a bundle is in the Trash or has been permanently deleted.

## 0.188.1 — Offline artifact source reference

The embedded CLI skill now documents the required Git remote and project-relative source directory. Read the reference offline with `dl skill read dreamlake-cli --local --file reference/cli-artifacts.md`. [Artifact source association](cli-artifacts.md#artifact-source-optional-provenance)

## 0.188.0 — Artifact source association

Every artifact published with `dl artifact push` records a Git remote and a source directory relative to the repository root. Push from the editable source directory to infer both from the checkout. For staged builds, supply `--repo-url` and `--repo-path` together. Use `.` for the repository root. Read both fields with `dl artifact meta show <id> --json`, and use `dl artifact meta set` to repair older associations without publishing another version. [Artifact source association](cli-artifacts.md#artifact-source-optional-provenance)

## 0.187.0 — Rename a bundle

Namespace admins can use [`dl bundle rename`](https://cli.dreamlake.ai/bundles/reference#rename-a-bundle)
to change a bundle's name within its namespace. Existing pins keep working
through the old name. Use the new name for future pushes. If a bundle or alias
already holds the requested name, the command reports a conflict and leaves
both bundles unchanged.

## 0.186.1 — Usage JSON period and bundled skill

[`dl usage`](cli-usage.md#paging-and-json) `--json` adds `period`: the days asked
for, with `to` the last day included, in every view. `dl usage tokens` notes
when its total differs from the summary's: it also counts tokens that Codex and
Claude clients reported for uploaded sessions. The summary's not-charged transfer
note now also shows zero-priced traffic.

The bundled `dreamlake-cli` skill is the dreamlake-skills release
[v2026.12.15.2](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.12.15.2).
It routes usage and billing questions to `dl usage`.

## 0.186.0 — Usage and billing

[`dl usage`](cli-usage.md) reads a namespace's usage and billing from the terminal.
It shows GPU, tokens, storage and transfer by resource. The namespace owner also
sees what was charged to credits, what was not, and the prepaid balance.
Subcommands list GPU runs, model calls and storage or transfer lines.
Members see quantities only. `--json` prints the API data for scripts.

The bundled `dreamlake-cli` skill is the dreamlake-skills release
[v2026.12.15.1](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.12.15.1).
The docs now link Harbor and Evaluations identifiers to the
[shared reference guide](cli-notes-rich-content.md#task-agent-benchmark-and-evaluation-references). They also show how to copy exact
chat and Memo resource references.

## 0.185.0 — Host browser

[Browse hosts](https://cli.dreamlake.ai/host-enrollment#list-and-inspect-hosts) by namespace, group
or exact name with `dl hosts list [prefix]`. Use `--plain` to print a page or
`--json` to export it. Wildcard status shows an enrollment table on a terminal.
Piped wildcard JSON and full inventory exports keep their existing formats.

## 0.184.0

[`dl project upload`](https://cli.dreamlake.ai/project-upload) preserves subdirectories and checks for
conflicts before uploading. Use `--dry-run` to preview the paths. The closest
matching directory wins. Within it, `.dlignore` takes priority over `.ignore`,
then `.gitignore`.

`dl harbor` launches the separately installed Harbor Framework CLI and preserves its arguments, terminal streams and exit status. Users upgrading from the 0.183.0 alias can run existing DreamLake commands under `dl benchmarks`. [Harbor setup and examples](https://cli.dreamlake.ai/harbor) · [DreamLake command reference](https://cli.dreamlake.ai/benchmarks/commands)

## 0.183.0 — Benchmarks command group

Use `dl benchmarks runs profiles --namespace fortyfive` to discover available execution profiles. All evaluation commands now appear under `dl benchmarks` in help. Existing scripts using `dl harbor` still resolve to the same operations. [Benchmark commands](https://cli.dreamlake.ai/benchmarks)

## 0.182.0 — Pinned Harbor evaluation targets

Use `dl harbor runs profiles` to see the revisions accepted by a profile. When the profile requires a pinned revision, pass it to `dl harbor runs submit --target-revision <revision>`. The TypeScript SDK accepts the same value as `targetRevision`. [Harbor commands](https://cli.dreamlake.ai/harbor)

## 0.181.0 — Assistant connections settings

Read and change your Assistant connections settings with `dl apps status` and `dl apps set`. These cover Slack DM routing, @mention history, DreamBot's DreamLake data, and each app's access and tool policy. `set` plans changes by default. With `--apply`, it applies reductions directly. Changes that widen access, and any change to DreamLake data, return a private web review link instead. `dl apps review` prints the link for each section. Requires a server with the Assistant connections API. The TypeScript SDK adds `client.assistantConnections`. [Apps](https://cli.dreamlake.ai/apps)

## 0.178.0 — Evaluation data queries

The TypeScript Harbor client supports cohort comparison, trends, runs, terminal metrics and recorded journal samples. Results carry typed coverage and nullable observations. [Request guide](https://cli.dreamlake.ai/harbor)

## 0.177.1 — CLI help and guides

Updated command help and examples for namespace selection, organization membership, and resource management. The workflow guide now describes which clients accept presentation clips.

## 0.177.0 — Harbor evaluation commands

Resolve official task pins, submit and watch worker jobs, retry terminal rollouts, download their artifacts, and query authorized trial snapshots with `dl harbor`. The TypeScript SDK supports explicit worker and archived-Source transports. [Harbor commands](https://cli.dreamlake.ai/harbor)

## 0.176.0 — Shared workflow ribbon clips

Workflow push accepts optional presentation clips with positions and named edge membership. The CLI checks each edge reference before upload. [Workflow guide](cli-workflows.md)

## 0.175.0 — Queue ordering

Choose FIFO, priority, FILO or Boltzmann scheduling with `dl queues create --kind`. Boltzmann queues accept a positive `--temperature`. See [Queues](https://cli.dreamlake.ai/queues).

## 0.174.0 — Artifact GitHub repository associations

Associate a GitHub repository while publishing with `dl artifact push --repo-url`.
For an existing Artifact, use `dl artifact meta set <id> --repo-url <url>`
to add or replace the link without uploading content or creating a new version.
`meta show` displays it; `meta set --clear-repo-url` removes it.
Uploads that omit the repository option preserve the existing association.
The Artifact overflow menu opens the repository. See [Artifacts](cli-artifacts.md).

## 0.173.1 — Source downloads retry a busy Source

`dl source download` and `dl source fetch` retry, for up to about five
seconds, when the server answers that the request may be retried, such as a
`409 SOURCE_OPERATION_IN_PROGRESS` while other downloads or an upload are
working on the same Source. Before, one file of a recursive download could
fail now and then. See [Sources](cli-sources.md).

## 0.173.0 — GPU time used and billed

DreamLake GPU bills each job at least 60 seconds on every GPU. Where that
minimum makes the billed time more than the time used, `dl cict runs show`,
`dl cict usage` (totals, by person, by workflow and `--jobs`),
`dl cict platform show` and `dl cict platform admin list` print both, as in
`10 GPU s (billed 60 GPU s)`. Other output is unchanged. The TypeScript types
add `billedGpuSeconds` (and `monthBilledGpuSeconds`). See
[DreamLake GPU usage](https://cli.dreamlake.ai/cicd).

## 0.170.0 — Mount Source folders in Projects and Bindrs

Use `dl project attach --type source` with `--parent` for a Project folder
or `--bindr` for a Bindr. Add `--source-path datasets/train` to open a
directory within the Source. Use `dl project sources` with the same
destination to see what is mounted. The TypeScript SDK exposes
`projects(namespace).mountSource()` and `listSources()`. See
[Mount and list Sources](cli-projects.md#mount-and-list-sources).

## 0.169.0 — Memo invitations that end

Give an invited person access until a date with
`dl memos share invite <memo> <email> --access-expires 30d` (also `never`, or
an ISO date up to one year away). The invitation cannot be accepted after that
date. Change or remove an accepted invitee's end date with
`dl memos share access-expires <memo> <user-id> <when>`; `never` removes it.
`share access` shows `INVITE ENDS` and `share invitations` shows `ACCESS ENDS`.
Only the invited access ends: access through the link is not affected. The SDK
adds `share().invite(email, {accessExpiresAt})` and
`share().inviteExpires(userId, date | null)`. See
[Sharing](cli-notes-sharing.md#invite-people-by-email).

## 0.168.0 — Search a pinned Bundle index

Use `dl bundle search --bundle namespace/name@N` to search one published asset
index at snapshot `N`. The terminal picker accepts the same scope. Copy the
returned ref, or `hits[].indexedRef` from JSON, into `dl bundle pull` or
`dl bundle add`. See [Bundle search](https://cli.dreamlake.ai/bundles/reference#read).

Codex and Claude transcript uploads also send what marks an interrupted model
call: Claude's `stop_reason` and its "request interrupted" marker (as a flag,
without text), and Codex's aborted-turn event. DreamLake then shows such a
call's usage as partial or unknown instead of counting short or missing numbers
as complete. No message text is sent. See [sessions](cli-sessions.md).

## 0.167.0 — Enrollment prerequisites and local Nymph status

Use `dl hosts enroll --dry-run --check-target` to read a target's
prerequisites before enrolling. Add `--enable-linger` to turn on user
lingering during enrollment and `--install-cli` to install the DreamLake CLI on
an SSH target. A failed CLI installation keeps the enrollment and exits non-zero.

`--ssh` accepts an IPv6 address with a zone ID, such as
`user@fe80::1%en7`. Receipts and dry runs state whether web terminal is on.

`dl nymph`, `dl nymph access show` and `dl nymph config` read local state
without a saved login. Usage errors print one line, and `dl exec` points to
`--` when a command's options are read as its own.

## 0.166.0 — Memo invitations and link end dates

Invite one person to a memo with `dl memos share invite <memo> <email> --role read`.
It prints an invitation link to send yourself; only that address, signed in and
verified, can accept it. `share invitations`, `share withdraw` and `share role`
manage invitations and invited people, and `share access` shows whether each
person came through an invitation, the link, or both.

Give a memo's signed-in link an end date with `share create --expires 3d`
(`never`, a duration or an ISO-8601 date, at most a year away), and replace a
leaked link with `share rotate`, optionally `--remove-link-accepted`. Removing
a person now keeps them out even if they still hold the link. The SDK adds the
matching `share()` methods. See [Invite people by email](cli-notes-sharing.md#invite-people-by-email)
and [Link end date and reset](cli-notes-sharing.md#link-end-date-and-reset).

## 0.165.0 — Share one artifact version

Use `dl artifact share create <id> --version 2` to share a link that opens
version 2 while recipients can still browse the history. Add `--no-switch` to
lock recipients to that version, even after later pushes; without
`--version`, a locked link follows the latest version. Sharing the same
setting again returns the same link.

`dl artifact share list` shows the artifact's link and every locked link, and
`dl artifact share revoke <id> --link <link-id>` revokes one locked link.
The SDK adds `artifacts(ns).share(id).links()`, `.lock(version)` and
`.revokeLink(linkId)`. See [Share one version](cli-artifacts.md#share-one-version).

## 0.163.0 — Managed enrollment in one step

Use `dl hosts enroll --managed` to enroll a computer with a local access
policy over `--ssh` or `--local`. Add `--allow upload,command-execution` to
grant consent during enrollment and `--web-terminal` to enable web terminal.
`dl nymph setup` accepts the same options on the host.

Use `--migrate` to convert an existing standard enrollment in place. It keeps
the identity key, Host ID, enrollment ID and every table in `nymph.toml`. Add
`--from-name` for a Host that was moved after its local state was created.
Preview the conversion with `--dry-run`.

`dl nymph setup --name` accepts an enrollment in any namespace where your
login can manage hosts. Enrollment conflicts name their cause and show the
retry time when the server provides one.

## 0.161.0 — Transfer an enrolled Computer

Use `dl hosts transfer --dry-run` to review both owners, the Host and future
session namespaces, and the execution connections used by each enrollment.
Send the offer and use `dl hosts receive` as the new owner to review and accept it.
Recipients can use their own authorized connection to the same enrolled worker.
Sessions recorded before the handoff keep their original owner and namespace.

## 0.160.0 — Bundle layout guidance

Local bundle checks and push dry runs flag common authoring and staging
mistakes. A full checkout published under a new identity prompts you to credit
the upstream release. The TypeScript SDK documents the staged root-relative
paths for a [flat asset zoo](https://docs.dreamlake.ai/bundles/publish#flatten-an-asset-zoo-into-the-bundle-root).

## 0.159.0 — Find bundles from the terminal

Use `dl bundle search --robots arm` or `--scenes` to narrow the keyword
results. Search shows a short summary with each entry. Use
`dl bundle browse --robots arm` to pick a result and print its exact ref.
Semantic search across bundles is under construction.

## 0.158.0 — Local bundle development and shared releases

Use `dl bundle init` to create a Python bundle project. Put entry definitions
in the `entries` map of `bundle.json`. Run `dl bundle build` to prepare assets
with the optional author hook and stage a wheel built by uv.

Use `dl bundle push --partial --base <version>` to update selected entries
in a shared bundle. The dry run reports file changes and rejects updates
that would change an untouched entry's effective hash.

Use `dl bundle link <ref> <directory>` to work against a prepared local copy
while keeping the published pin. Run `dl bundle unlink <ref>` to restore the
published files. See the [bundle lifecycle](https://cli.dreamlake.ai/bundles/lifecycle).

## 0.157.0 — Bundle project dependencies and Python backends

Use `dl bundle add` to record, lock, and download a dependency. Restore a
checkout with `dl bundle sync`. Use `dl bundle update` with an exact
release, `--latest`, or `--stable`. A task ref can select a backend such as
`#pick-block:mjlab`. The lock records the selected components, and
`dl bundle diff --lockfile` gives Git a readable view of the changes.
Run `dl bundle install` to install a locked local project explicitly.
See [bundle lifecycle](https://cli.dreamlake.ai/bundles/lifecycle).

## 0.155.0 — Token usage with transcript uploads

Codex and Claude transcript uploads (`dl sessions upload-conversation`, the
`dl codex`/`dl claude` upload on exit and runner `sync`) now also send the
transcript's token usage records: call ids, model names, timestamps and token
counts, never message text. DreamLake counts each model call once, so the saved
session shows its input, cached, output and reasoning tokens; re-uploads and
resumed sessions are not counted twice. A server that does not accept usage
records receives the conversation alone. See [sessions](cli-sessions.md).

## 0.154.1 — Clean SSH relay close

`dl hosts ssh`, `dl hosts exec` and `dl hosts tmux` now end the Nymph relay
connection with a FIN and a clean close when the session ends normally,
including on `--timeout` and Ctrl-C. Lakeshore therefore records why the
session ended (`client_closed`/`completed`) instead of `relay_disconnected`.
A broken relay connection still counts as a disconnect. Command behavior and
exit codes are unchanged.

## 0.152.0 — Machine service account unbind

Use `dl service-accounts show` to review the binding and its grants, then
`dl service-accounts unbind` to detach that binding and remove its own-host
grant. The enrollment and machine key remain available for personal connections.
See [service accounts](https://cli.dreamlake.ai/service-accounts#detach-a-machine-account).

## 0.151.1 — Remote execution skill propagation

Embeds the CLI skill and catalog from `v2026.11.27.1`, with references refreshed
from the released remote execution documentation. The matching agent skill
includes exec/SSH selection, streaming and async recovery, permissions and limits.

## 0.151.0 — Built-in agent remote execution

`dl agents chat --host-execution` opts into authorized remote command and SSH
shell tools on a deployment that provides them. Text mode streams exact UTF-8
output to stdout/stderr; JSON mode retains the structured events. Execution
handles support streaming yields and asynchronous continuation through the
built-in agent. Existing host access and agent-definition tool permissions apply.

See [agent remote execution](cli-agents.md#remote-execution-in-agent-chat) for recovery and limits.

## 0.146.5 — Unlisted Projects and CI/CT dispatch

- Create or update Projects with `--visibility unlisted`. Anyone with the link can
  read an unlisted Project without signing in; it stays out of public profiles
  and search. Mounted resources keep their own access settings.
- Restricted Projects remain private. Set visibility back to private to revoke
  anonymous Project access.

- `dl cict dispatch NS --repo owner/repo --workflow cict.yml [--ref branch]
  [--input name=value]…` runs a workflow (`workflow_dispatch`) through the
  namespace's GitHub App installation; `dl cict dispatches NS` lists what was
  run and whether it started. SDK: `dl.cict(ns).dispatch(...)`,
  `dispatches()` and `dispatchBranches()`. Needs a server with manual dispatch.
- `dl cict runs show` names the DreamLake user for a run started this way.

## 0.146.4 — Personal session presentation guidance

Updates the pinned public skills release to
[v2026.11.24.1](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.24.1).
The embedded CLI skill carries refreshed published references; installing
`dreamlake-session-archives` resolves its complete dependency closure with the
personal-name, list-placement, revision-guarded Undo and archive verification
procedures. Guidance distinguishes retained native bytes from readable messages
and opaque inter-agent payloads, and preserves provider/component boundaries.
This release does not add SDK presentation methods, enable unsupported provider
body capture, or upgrade a running Nymph daemon.

## 0.146.3 — DreamLake Account sign-in

New production logins open `auth.dreamlake.ai`. Installed CLI versions and saved profiles can still use `auth.vuer.ai`. Their device requests continue on the original host, and the browser opens DreamLake Account for approval. Existing DreamLake tokens and namespace settings continue to work. The account site may ask you to sign in again on its new domain.

## 0.146.2 — Native session relationship guidance

The embedded `dreamlake-cli` skill now includes the native session relationship
reference from product docs 0.1.223 and its inspection procedure. The public
skill pin is
[v2026.11.23.4](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.23.4),
preserving the Memo SVG and account/namespace guidance. The CLI embeds
`dreamlake-cli`; the full `dreamlake-session-archives` procedure and its required
skills are installed from the public release.

The guide distinguishes verified spawn, fork and component membership for Codex,
Claude, Kimi Code and DeepSeek Harness. Signed metadata reporting requires Nymph
0.1.73 or later, the source's explicit metadata permission and its applied binding.
A CLI upgrade alone does not activate collection or change archive upload policy.
This release adds guidance, with no new lineage CLI command or SDK method.

## 0.146.0 — File Repos in Projects

Use `dl project attach --type repo` to file a same-namespace Repo in a Project.
The default folder is `sources/`. Select the node to browse snapshots in the
Project tab. The Repo keeps its namespace read permissions.

## 0.145.1 — Separate Files metadata consent

`dl nymph access grant file-metadata` and `revoke file-metadata` manage Files
metadata consent independently of upload consent on Nymph 0.1.71 or later.
The overview displays the effective permission, including the upload fallback
for older policies. Changes require restarting the selected enrollment.

Nymph policy inspection accepts known optional boolean permissions and preserves
them when editing another permission. Invalid or unknown fields remain rejected,
and initial managed setup still requires deny-all access.

## 0.145.0 — Named host archiving and parallel upgrades

`dl hosts archive`, `restore`, and `lifecycle` accept exact full host names,
including offline and archived records. Request IDs and expected revisions remain
explicit; errors retain the resolved Host ID for safe retries.

Fleet upgrades and rollbacks process five hosts concurrently by default, stop
starting new hosts after five failures, and show live per-host remote status.
Interactive terminals provide a paginated view; redirected output streams progress
to stderr. Linux verification checks the running executable and refuses service
overrides that would restart a different binary.

This release also includes `dl viewer ref/open` and viewer directives in bundle
entry output. The bundled skill remains pinned to published `v2026.11.23.1`.

## 0.138.0 — Worker downloads for targeted UDFs

`dl runnable bind --target` uploads its code archive directly to a private
DreamLake Source. The server sends a ticket with the job. The assigned worker
redeems it for a short-lived download URL and verifies the archive SHA-256
before execution. Compressed archives up to and including 64 MiB are supported.

Use this CLI with worker SDK `dreamlake-lakeshore>=0.5.3` and a backend serving
the configured-snapshot upload route.

## 0.137.1 — Refreshed tmux skill references

The embedded `dreamlake-cli` skill now includes the published `tmux new`,
`open`, `list` and `resolve` command reference from CLI 0.137.0. The pinned
public skill release
[v2026.11.20.7](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.20.7)
also provides the named-tmux task procedure in `dreamlake-lakeshore` and the
Memo directive guidance in `dreamlake-memos`. Installing Lakeshore includes
both of its required skills. The CLI embeds `dreamlake-cli`; the other skills
are installed from the public release. The pin requires CLI 0.137.0 or later.

## 0.137.0 — Named tmux terminals

`dl tmux new [name] --host HOST` explicitly creates a fresh session;
`open REFERENCE` attaches only, while `list --host HOST` and `resolve REFERENCE`
read cached metadata. The command palette and `:tmux[new ...]` action directives
share the same action grammar. Durable references bind the exact enrollment,
tmux server and session name. A conflicting name never attaches, and uncertain
creation is recovered with the same lowercase request UUID.

The TypeScript API exposes `tmux.create`, `operation`, `resolve`, `list` and
`attachTicket`. Requires a compatible backend, terminal gateway and enrolled
Nymph; a CLI upgrade alone does not provide the host capability. Existing
`dl tmux HOST` SSH behavior remains available. See
[Named tmux references and creation](https://cli.dreamlake.ai/host-enrollment#named-tmux-references-and-creation).

Memo implementation locals, table headings and user guidance now use canonical
Memo terminology. Existing Note compatibility APIs, aliases, flags, payload keys
and routes remain supported.

The embedded skill is pinned to
[v2026.11.20.6](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.20.6).
A subsequent skills release will fetch these published CLI docs.

## 0.136.0 — CI/CT without baseline comparisons

CI/CT now shows every job the same way — status, machine, duration, cost and
evidence — and no longer compares runs or reads a result format. The embedded
`dreamlake-cli` skill and `dl init` ship skills
[v2026.11.20.3](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.20.3).

- **Removed:** `dl cict runs compare`, the SDK's `cict().runs.comparison` and
  the `CictComparison` / `CictBaseline` types, and the `baseline` line of
  `dl cict runs show`. On an older CLI, `dl cict runs compare` now fails with
  `CI/CT request failed (HTTP 410): comparison_removed`; update the CLI. This
  CLI also prints the server's explanation after the error code.
- **Changed:** `dl cict runs show --result` (always `result.json`) is now
  `--file <path>`: any JSON file the run declared as evidence, such as
  `--file metrics.json`; there is no `--result` alias. With `--json` the output
  is `{ run, file, content }` (was `{ run, result }`). Non-JSON or oversized
  (over 8 MiB, counted as the file is read) files fail with a message naming
  the file, and a bad path fails before any request. SDK
  `runs.result(id, { file })` is unchanged.

## 0.135.2 — Bundled skills v2026.11.20.2

The embedded `dreamlake-cli` skill and `dl init` now ship skills
[v2026.11.20.2](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.20.2).
Its bound-execution procedure targets a worker that already claims the queue
and never pins a multi-queue worker just to run a bound UDF; its references
come from these 0.135.1 docs. It also includes v2026.11.20.1's shared-preview
references. No command changes.

## 0.135.1 — Bound executions on Source-staged snapshots and unpinned workers

- `dl runnable execute --target` and `execution-receipt --target` now stop
  waiting when the control plane reports an attempt `killed` or `timeout`
  (as well as the older `cancelled`/`timed_out`), and report that state with
  the stored receipt, or none. Before, such an attempt was reported only when
  the wait ran out, as still running.
- [Bound execution](cli-bound-execution.md) documents what the DreamLake server now
  accepts, with no CLI or SDK upgrade needed: a `--target` worker that is
  unpinned, claims jobs and declares the queue (never `default`); snapshots
  staged in your private DreamLake Source in namespaces that stage launch code
  there (only the binder can execute them); keeping the project in a snapshot
  subdirectory with `--project`; and preparing the locked runtime under the
  root the worker daemon sees.

## 0.135.0 — Agent session metadata on new enrollments

A brand-new `dl hosts enroll` (`--local` or `--ssh`) or `dl nymph setup` now
writes `[sessions] enabled = true`, so Nymph lists your local agent sessions in
DreamLake. It sends metadata only, never transcripts or prompt text. Managed
setups send no session metadata until `dl nymph access grant upload`. Only the production
control plane has a default destination, and only a signed, confirmed enrollment
sends anything. Existing enrollments keep their current `[sessions]` choice when
re-enrolled. When enrollment cannot preserve those settings exactly, or would
replace a local access policy, it stops without changing anything. See
[Agent session metadata](https://cli.dreamlake.ai/host-enrollment#agent-session-metadata).

### DreamLake GPU prices, holds and charges

- `dl cict show` prints each machine type's price per GPU-hour and, with
  prepaid billing on, what this month was charged; otherwise what the GPU time
  is worth (not charged). `dl cict usage` shows the same for the month and
  each job, or `charge pending` until Slurm reports.
- `dl cict runs show` adds a `cost` line for a DreamLake GPU job: the credit it
  holds while it runs, then what it was charged, or why it was not charged.
  Billing runs on sandboxes for now: no real money moves.
- Held jobs name the reason, such as `insufficient_credit`,
  `billing_budget_exceeded`, `billing_setup_required` or `machine_unpriced`,
  with what to do. See [CI/CT](https://cli.dreamlake.ai/cicd).
- `dl cict platform admin machine <type> --price <credits>` sets a machine
  type's price per GPU-hour (one credit is $0.005). It accepts only a plain
  number; `--price 0` makes it free and `--price none` clears it. A job keeps
  the price it started at.

### Bundled skills

The embedded `dreamlake-cli` skill and the bundled catalog are pinned to
dreamlake-skills
[v2026.11.19.5](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.19.5).
It adds team administration and guest invitations, and Artifact guidance now
prefers explicit authored covers and verifies shared previews. The Artifacts
page likewise prefers uploaded covers, with the cloud cover as a fallback.

## 0.134.0 — Optional Nymph install

Native installs accept an explicit `--with-nymph` flag, through both
`install.sh` and `dl install`. It installs the Nymph binary into
`~/.local/bin` with Nymph's official installer, or reuses an existing one
without upgrading it. Nymph is not configured, started or enrolled, and no
login is needed. Without the flag, only the CLI is installed. Supported on
Apple Silicon macOS and glibc Linux, including WSL; Intel macOS, musl Linux and
native Windows get a clear error. npm installs never install Nymph. See
[Installing Nymph with the CLI](cli-installation.md#installing-nymph-with-the-cli).

### Team roles, archive, guests and slug renames

- **Roles:** `dl team member add|role --role` accepts `owner`, `admin`, `maintainer`
  and `member`. A new team's creator becomes its `OWNER`. Teams with only
  maintainers keep working as before.
- **Archive:** `dl team archive` and `dl team restore` archive a team without
  losing its members, grants or invitations; while archived it grants no
  access. `dl team list --archived` lists archived teams.
- **Renames:** `dl team update --slug` renames a team. The old slug stays
  reserved for that team and still finds it in `dl team` commands.
- **Your permissions:** `dl team show` prints the current slug, earlier slugs,
  your role and what you can do on the team.
- **Guests:** `dl team guest invite|list|revoke` invites an outside
  collaborator to one team without organization membership.
  - DreamLake sends no email; `invite` prints the join link the server
    returns (`/teams/invitations/<invitation id>`) for you to share.
  - Only the invited, verified email's account can accept, through that link
    or `dl team guest inbox`, `accept` and `decline`.
  - Guests get the team and the Projects shared with it, never SSH, web
    terminal or host sessions through team grants. This holds even if they
    later join the organization while still a guest; other access they hold
    is unchanged.
- **TypeScript:** `client.teams` has the same operations, and
  `TeamFeatureUnsupportedError` reports a server without them.

Requires the matching team API. See [Teams](cli-teams.md).

## 0.133.1 — Relationship skill procedures

The bundled `dreamlake-cli` skill now uses DreamLake skills `v2026.11.19`,
including procedures for resource relationships, activity history and saved-session
associations. The matching Memo, Artifact and Annotation skills route related-work
requests to their existing actions. References use published CLI 0.133.0 and
product docs 0.1.185; session privacy, registration and opt-in export recovery
procedures are preserved. See [Skills](cli-skills.md) and
[Resource relationships and history](cli-sessions.md#resource-relationships-and-history).

## 0.133.0 — Resource relationships and history

`dl resources link|unlink|relationships` records and reads explicit links between
Memos, artifacts and annotations using stable catalog IDs. `resources history`
reads best-effort server activity, and `resources sessions` lists saved sessions.
Relationship and history cursors are explicit; commands do not automatically page.
`sessions link|unlink --annotation` records saved-session associations. The
TypeScript client exposes the same operations through `client.resources`.
Requires the matching resource-relationships API. See [Resource relationships
and history](cli-sessions.md#resource-relationships-and-history).

Ordinary Artifact and Annotation CLI requests now forward available optional
session context for activity attribution. Context does not authenticate requests,
grant access or upload terminal output. Activity retains 90 days of observed
read/view/edit events; links do not fabricate events or constitute a complete audit.

The embedded skill remains pinned to the published
[v2026.11.18.1 skills release](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.18.1).
The updated relationship task guides follow separately after these docs publish.

## 0.132.1 — Bundled skills v2026.11.17.2

The embedded `dreamlake-cli` skill and bundled catalog now pin
[v2026.11.17.2](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.17.2).
It adds the host-sharing procedures for CLI 0.132.0: granting a team connection
access to a host enrollment, and filing a Host in a Project, optionally tagged into a Bindr
(`dl project attach --type host --bindr`), as placement only. References are
refreshed from CLI docs 0.132.0 and product docs 0.1.174. The skill's minimum
CLI is 0.132.0. Existing skill installation, update and local-edit conflict
handling are unchanged.

## 0.132.0 — Team host connection grants and Hosts in Projects

Requires a DreamLake server with team host grants and Host filing. Against an older server, `--team` and `--type host` are refused and `hosts access list` reports team grants as unsupported; existing `--user` grants and other attach types are unchanged.

- `dl hosts access grant HOST --enrollment ID --team SLUG` lets every current direct member of one team in the Host's organization connect to one enrollment, all as its Unix account; team maintainers decide who that is, and members of parent or child teams are not included. Exactly one of `--user` or `--team` is required. Requires the team-grant backend; an older server rejects `--team` with `invalid_host_access_grant`. See [Team grants](https://cli.dreamlake.ai/host-enrollment#team-grants).
- `dl hosts access list` asks for every grantee kind and shows a KIND column (`user` or `team`). `--json` adds `teamGrants`, `teams` and `teamGrantsSupported`. Against a server without team grants it says so rather than claiming only you can connect.
- `dl hosts access revoke` takes person or team grant IDs and reports connections that stayed open because their user still holds another current grant (`stillAuthorizedConnections`). A grantee's `dl hosts status` names the teams their access comes through.
- `dl project attach|detach --type host` files a Host you own in a Project, or unfiles it. Filing is placement only: organization members who can read the Project see the Host's name and owner, and no Project role grants SSH or any other host access. Attach help no longer says every attached resource's access is inherited by Project grantees. See [Hosts in Projects](cli-projects.md#hosts-in-projects).
- `dl project attach --bindr NAME_OR_ID` also adds the filed node to a Bindr in the same Project, for every type except `source`. If adding it fails, the filing is kept and the command exits 1 with the `nodeId`; run the same command again to finish.
- `dl hosts move` previews and receipts show `Project placements: N will be removed` when the Host is filed in Projects (optional `projectPlacements: {count, policy: "unfile"}`; TypeScript `HostMoveProjectPlacements`). A whole-Project move is refused while a Host is filed in it; unfile Hosts first.
- `dl hosts access grant --team` treats a receipt naming a different team as an unknown outcome. The TypeScript `grantAccess` refuses a non-string `grantee` or `team` beside the other instead of ignoring it.
- TypeScript: `hosts(ns).allAccessGrants(id)` (`HostAccessGrantsAll`, `HostTeamGrantsUnsupportedError`), `grantAccess(id, { enrollmentId, team })` (`HostTeamAccessGrantResult`), `HostAccessRevokeResult.stillAuthorizedConnections`, `HostSharedAccess` grant `via`/`team`, and `ProjectAttachmentType` including `host`. Existing `accessGrants`, `grantAccess(id, { enrollmentId, grantee })` and their types are unchanged.

## 0.131.0 — Memo and Bindr workflows

Bindrs support child creation and reparenting with `--parent`, returning to the
root with `--top-level`, and exact folder membership with `--add-folder` or
`--add`. Memo selectors resolve existing readable filings in other projects and
authorized retained filings owned by another workspace; ambiguous source
filings require `--from-project`. `list bindr --json` now emits JSON with the
flag before or after the subcommand. See [Bindrs](cli-projects.md#bindrs).

Transfer errors retain structured blocker details. Matching servers identify
blocking service-account grants and include those grants in admin project
inspection. A blocked legacy `memos move` preview gives the separate transfer
preview command. Existing transfer capability and recipient-acceptance gates
still apply; no access grants are removed to force a transfer.

The bundled skill and catalog pin the published
[v2026.11.16.2 skills release](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.16.2),
including whole-agent release guidance and references from CLI 0.130.0 and
product docs 0.1.170.

This release also includes `dl launch SCRIPT --mount [namespace/]prefix` from
the merged mounted-launch work. It submits through a management connection's
stored credential, with a stable invocation ID for recovery. Requires the
matching backend. `dl launch` has since been switched off: see
[Change from `dl launch`](cli-snapshot-launch.md#change-from-dl-launch).

## 0.130.0 — Whole-agent releases

`dl runnable definition list|show|publish|activate` and the matching TypeScript
SDK methods publish the saved agent draft as an immutable complete definition,
inspect its README and prompt, and activate an earlier release while preserving
the draft. Writes require the reviewed `updatedAt`; stale writes fail without
automatic retries. Built-in agent selection supports published and draft views
and carries an explicit definition version into execution. Requires the
definition-version backend. See [Whole-agent versions](cli-runnable-api.md#whole-agent-versions).

## 0.129.0 — Independent SSH timeout policies

`dl ssh` and `dl tmux` honor the host’s negotiated inactivity limit and adapt keyboard-activity reports for shorter limits. Nymph 0.1.42+ uses `max_duration_s` for total lifetime and `idle_timeout_s` for inactivity; protocol grace stays internal. See [Keyboard-idle disconnect](https://cli.dreamlake.ai/host-enrollment#keyboard-idle-disconnect).

## 0.128.2 — Bundled skills v2026.11.16

The embedded `dreamlake-cli` skill and bundled catalog now pin
[v2026.11.16](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.16).
This release adds the host connection-sharing procedure: the `dreamlake-cli` skill routes
sharing a host's connection access to `dreamlake-lakeshore`, which covers
`dl hosts access list|grant|revoke` (CLI 0.128.0+). References are refreshed from CLI docs 0.128.0
and product docs 0.1.166. Existing skill installation, update and local-edit conflict handling
remain unchanged.

## 0.128.1 — Backend-owned memo ancestry and dotted tags

- The matching backend update selects causal ancestry when a checkpoint omits its parent, including before checkpoints from existing `memos revise` clients. Explicit roots and parent choices remain supported; existing saved versions are unchanged. Dotted numeric tags retain any number of parts and leading zeros, with UI support for using the tag as the displayed version label.

## 0.128.0 — Share connection access to a host

- `dl hosts access grant HOST --enrollment ID --user USERNAME` lets one member of an organization namespace connect to one enrollment of a Host you own. They connect as that enrollment's Unix user and share its files, processes, credentials and OS permissions; DreamLake creates no OS user. Both flags are required; nothing is guessed. `dl hosts access list HOST` shows grants, and `dl hosts access revoke HOST GRANT` revokes one. Revoking denies new connections at once and reports how many open connections it closed. Any it could not confirm closed are reported with the time they end on their own; the command then exits 1, and running it again tries to close them again. A grant or revoke without a clear answer is reported as unknown and is never retried automatically. See [Share connection access](https://cli.dreamlake.ai/host-enrollment#share-connection-access).
- A Host reached through a grant shows `shared` in an ACCESS column of `dl hosts list` (also `{access}`) and an `Access:` line in `dl hosts status`, taken from the server's `access.kind` marker. Owner output is unchanged.
- TypeScript: `hosts(ns).accessGrants(id)`, `grantAccess(id, { enrollmentId, grantee })` and `revokeAccess(id, grantId)`, with exported `HostAccessGrantList`, `HostAccessGrantResult`, `HostAccessRevokeResult` and `HostSharedAccess`.

## 0.127.0 — SSH sessions end after 30 minutes without keyboard input

- `dl ssh` and `dl tmux` disconnect 30 minutes after the last keystroke or paste, print `dl: disconnected after 30 minutes without keyboard input.` and exit 124. Remote output, mouse, focus, terminal replies, resizes and keepalives never keep a session open; while you type, it renews on the same connection without reconnecting. Hosts, backends or installs that cannot do this keep a fixed 30-minute session and say so. `--duration` asks for a fixed lifetime; `--timeout` stays an absolute limit; `dl exec` is unchanged. See [Keyboard-idle disconnect](https://cli.dreamlake.ai/host-enrollment#keyboard-idle-disconnect).
- After any SSH session ends, the terminal is restored and modes a remote program left on are switched off, so an abrupt disconnect no longer prints mouse movement as text such as `35;1;36M`. A session the server already ended no longer warns that cleanup could not be confirmed.
- `dl hosts upgrade` now reaches Nymph running under a lingering systemd user manager on Linux; it previously stopped with `systemd_user_unavailable` because relay sessions have no `XDG_RUNTIME_DIR`.

## 0.126.1 — CI/CT status names person-only steps

- `dl cict status` also lists person-only steps that can happen alongside the next one (for example asking for DreamLake GPU while the GitHub App is installed), and the ready line names every runs-on label.

## 0.126.0 — CI/CT setup status

- `dl cict status NS` shows where a namespace stands on CI/CT (GitHub, DreamLake GPU, your own machines), which steps are done and the next one with its page, command and API call; `--json` for agents. TypeScript: `dl.cict(ns).onboarding()`.

## 0.125.4 — Source, Folder and Bindr visibility

Sources, Folders and Bindrs support Private, Unlisted and Public visibility.
Unlisted items remain readable through their direct links and are excluded
from public discovery. Visibility commands and TypeScript methods use the
observed revision to reject stale changes. Existing unset Folder and Bindr
settings retain inherited visibility; their parent Project and independent
resource permissions remain separate.

## 0.125.3 — Bundled skills v2026.11.14.1

The embedded `dreamlake-cli` skill and bundled catalog now pin
[v2026.11.14.1](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.14.1).
This includes the Project address procedure and refreshed references from CLI
docs 0.125.2 and product docs 0.1.161. Existing skill installation, update and
local-edit conflict handling remain unchanged.

## 0.125.2 — Canonical Memo references

Memo creation JSON and TypeScript handles include `directive` with the returned
immutable ID. Text output includes the same ready-to-insert `:memo[full-id]`.
An unconfirmed ID stops before a body write; inspect existing Memos before
retrying. Titles and slugs never replace reference IDs. Saved legacy references
remain readable.

## 0.125.1 — Bundled skills v2026.11.13.1

- The embedded `dreamlake-cli` skill and the bundled skills catalog are pinned to dreamlake-skills [v2026.11.13.1](https://github.com/dreamlake-ai/dreamlake-skills/releases/tag/v2026.11.13.1). Its `dreamlake-experiments` skill covers experiment evaluation and analysis (Python SDK `dreamlake` 0.51.0); `dl skill install dreamlake-experiments` or `dl skill update` installs it.
- Docs: the experiment guide names the tested Python 3.13 environment for planned sweeps.

## 0.125.0 — CI/CT usage by person, per-job machine specs

- `dl cict usage` adds GPU time by the GitHub user who triggered each job; `--jobs` lists the jobs newest first, `--sender LOGIN` narrows them and `--limit` caps them. The TypeScript `usage(month, { sender, limit })` returns `bySender`, `runs` and `runsTotal`.
- `dl cict platform admin list --month YYYY-MM` shows that month and the platform total.
- Machine types are what one job gets: `platform show`, `admin list` and `admin machine` print `per job: 1x RTX 5090 · 8 CPU · 32 GB · 02:00:00`. That spec is read from the provider's launch layer, so `admin machine` drops `--gpus`, `--gpu`, `--cpus`, `--mem-gib` and `--time-limit`. The new `dl cict platform admin providers` lists the platform namespace's Slurm providers and what one job gets on each.

## 0.124.0 — DreamLake GPU authorizer

- `dl cict platform show` names who authorizes DreamLake GPU result writes and says when they can no longer write; jobs then wait, shown as `held: re-authorize` in `runs list` and "waiting for re-authorization" in `runs show`. `dl cict platform source NS --source <current Source>` re-authorizes. `platform admin list` flags namespaces that need it.

## 0.123.0 — CI/CT commands

- `dl cict` manages CI/CT through GitHub Actions:
  - `github connect/installations`;
  - `pools list/create/update/delete/targets`;
  - `runs list/show/compare`, where `compare` gives case-by-case regressions against the default-branch baseline;
  - DreamLake GPU: `platform show/start/source` and `usage`;
  - `platform admin list/allow/pause/limit/machine` for platform namespace admins.
- The TypeScript API adds `dl.cict(namespace)` and `dl.cictPlatformAdmin`. See [CI/CT with GitHub Actions](https://cli.dreamlake.ai/cicd).
- `memos revise` preserves authored wording as pending redlines, protects native resource references, publishes edit intent, and verifies reviewed before/after versions with durable recovery receipts.

## 0.122.0 — Annotation URL rename

- `dl annotation list/get/update/rename` and the TypeScript `client.annotations(namespace)` client read metadata and change titles or canonical URL slugs.
- Slug updates preserve immutable identity, data/history and old links. Namespace management permission and observed ID/slug/revision guards prevent collisions and stale concurrent writes.
- Servers without the new capability reject a rename before any write. See [Annotations](https://cli.dreamlake.ai/annotations).

## 0.119.2 — Exact host terminal targets

- `dl exec`, `dl ssh` and `dl tmux` look up SSH targets for the selected host
  (and `--enrollment`, when given) instead of reading the namespace's whole
  terminal catalog, so other hosts, including archived ones, never block a
  connection. Archived hosts remain reachable by full name or ID. Host,
  enrollment, delegation and host-key checks are unchanged.
- Terminal API failures name their code, for example
  `HTTP 503: terminal_inventory_limit` or `HTTP 409: terminal_not_ready`, with
  recovery text for both.
- Bundle DreamLake skills `v2026.11.11`, which adds experiment task routing and
  USD preview and scene collection guidance since 0.119.1; no CLI behavior
  change.

## 0.119.1 — Source workspace skill

- Bundle DreamLake skills `v2026.11.10.4`. Fresh `dl init` installations include
  the guarded Source text-edit procedure and the published workspace-file guide.
  The procedure requires an explicit Source, preserves revision checks and keeps
  Project edits and associations separate from Source edits.

## 0.119.0 — Agent chat and Source text workspaces

- Chat with the server-owned built-in agent through `dl agent chat`, with streamed
  receipts, conversation continuation and explicit opt-in writes.
- List, read, create and edit managed Source text using `dl source files` and the
  exported TypeScript file adapter. Edits use revision guards and literal
  replacement; Project associations do not select a writable Source.

## 0.118.1 — Native file upload fix

- Fix native run and project file uploads, including whole-run `.dash` uploads, sending an empty file when the source is a disk-backed Blob under Bun. Multipart requests now stream the original file bytes and preserve filenames, MIME types, size and checksum.
- The existing native packaging check now uploads a disk-backed binary through a real HTTP receiver before a release can pass CI.

## 0.118.0 — Native experiment parity

- Transfer complete experiment runs with `dl experiments upload|download` in the
  interoperable `.dash` format, preserving paths, metadata, Bindrs and protection.
  Downloads verify files before replacing an existing local run; failed transfers
  retain recovery state and the previous copy.
- Manage native writer registration, inspection, rotation and retirement through
  `dl experiments writers`; submit and inspect project-bound compute jobs through
  `dl experiments jobs` and the TypeScript API.
- Preserve Unicode, double quotes and literal percent sequences in native run and
  project file uploads, including content replacement. The existing exported
  FormData builder remains available for compatibility.

## 0.117.0 — Restricted Project sharing and terminal permissions

`dl project permissions` selects an organization and Project, explains effective
human access, and previews user/team grants, revocations and Workspace/Restricted
changes before confirmation. `project audience --json` returns the same complete,
bounded snapshot. `project access --mode restricted --visibility private` removes
the organization-member READ baseline; explicit grants and owner recovery remain.
Restricted creation is atomic and requires advertised backend support. Unsupported
contracts and uncertain receipts stop without automatic retries. TypeScript gains
matching access, audience and restricted-creation APIs. Independent attached-resource
shares remain separate. See [Project permissions](cli-projects.md#interactive-permissions).

## 0.116.0 — Persistent remote tmux shells

`dl tmux HOST` and `dl hosts tmux HOST` create or attach to the remote tmux
session `dl-session`. Use `--sess NAME` or `--session NAME` for another name.
The host remains explicit, and the command reuses the existing authenticated,
host-key-pinned SSH relay. Detach with Ctrl-B, then D; reconnect with the same
command. Remote tmux and an interactive local terminal are required. Missing
tmux reports how to open a plain shell with `dl ssh HOST`.
See [persistent tmux shells](https://cli.dreamlake.ai/host-enrollment#persistent-tmux-shells).

## 0.115.0 — Exact Codex root binding

Saved Codex sessions retain their explicit `codexHome` when reopened. The CLI
requires the session and launch descriptor to agree on the canonical remote root;
omitted roots keep legacy behavior. The TypeScript SDK exposes `Session.codexHome`
and accepts it in `terminal(namespace).create()`. This requires the companion
API/gateway root-binding release. No new flags or terminal interaction are added.
See [Codex root binding](cli-sessions.md#codex-root-binding-01150).

## 0.114.0 — Session aliases and search

Use `dl sess`, `dl session`, or `dl sessions`, and `--sess` or `--session`.
`dl sess search "release"` shares the existing list filters and pagination.
`--search-in title|all` and the TypeScript `searchIn` field select title-only or
broad search; title-only search requires the companion API release. Searches
retain existing access checks and never launch a session.

CLI output and SDK types preserve observation timestamps, the last observed
state, and outstanding attention when current state becomes unknown.
See [session commands and search](cli-sessions.md#command-aliases-and-search-01140).

## 0.113.0 — Memo cover images

`dl memos cover` (`title-image` alias) inspects, uploads, replaces and removes
header images without editing the memo body. TypeScript handles expose
`metadata()` and `setCover({fileId})`; namespace APIs expose `setCover(id, fileId)`.
Use an existing attachment ID or null to clear. Permission checks and explicit
acknowledgements prevent unsupported writes from being reported as saved.

## 0.112.1 — Bundled dl command guidance

Bundles skills `v2026.11.09.2` with procedures that prefer `dl` and retain
`dreamlake` for missing-command or conflict recovery. The embedded references
come from the published CLI 0.112.0 and product-docs 0.1.134 releases. Existing
installed skills can be refreshed with `dl skill update`; local edits remain
protected by the installer checks.

Automatic native alias setup is unchanged. Process management uses the observed
process name, which can be `dl` when launched through the alias; prefer
`kill <PID>`. See [installation](cli-installation.md#the-dl-and-dlb-commands).

## 0.112.0 — Use dl everywhere

`dl` is now the preferred command in help, examples, and command hints.
`dreamlake` remains supported with the same arguments, settings and credentials.
Package names, installed paths, environment variables and service identifiers
retain their existing names. Process matching depends on the executable invocation.

Existing native installations create a missing `dl` on the first invocation of
this version, including installations upgraded by an older binary. This local
setup verifies the managed installation, preserves unrelated commands, and does
not download anything, change a version pin, or edit PATH. It works with updates
disabled. Windows accepts both short and long paths to the same verified launcher.
See [installation](cli-installation.md#the-dl-and-dlb-commands) for conflicts and compatibility.

## 0.111.2 — Bundled collaboration visibility guidance

Bundles skills `v2026.11.09.1` with the published Memo presence, selection
and revision-diff references. The separately installable `dreamlake-memos`
skill routes observation requests through explicit availability checks and
source-bound selection handling. Latest-only artifact sharing guidance remains
included. See [collaboration](cli-notes-collaboration.md#observe-a-human-selection).

## 0.111.1 — Bundled latest-only sharing guidance

Bundles skills `v2026.11.09`, including latest-only artifact sharing guidance
and the published CLI/TypeScript API references. The separately installable
`dreamlake-artifacts` skill covers customer sharing, SDK readback and verification.
The controls introduced in 0.110.1 and the Memo selection features in 0.111.0
remain available. See [Artifact sharing](cli-artifacts.md#share-only-the-most-recent-version).

## 0.111.0 — Observe human Memo selections

`memos presence --selections` requests a source-bound selection snapshot without
joining. The TypeScript namespace and handle APIs accept `{selections: true}`.
Availability states distinguish inactive rooms, unsupported older servers and
failed observations from an available empty roster. Selection offsets use
Unicode code points at the returned source hash; recent edits still use revision
diffs rather than inferred human authorship. See [collaboration](cli-notes-collaboration.md#observe-a-human-selection).

## 0.110.1 — Latest-only artifact sharing

`artifact share latest-only <id> on|off` changes recipient version access without
uploading content or changing the link. `share create` and `artifact push` accept
`--latest-only` and `--no-latest-only`; omission preserves the policy.
`share get` reports `shareLatestOnly`. The TypeScript API adds
`artifacts(namespace).share(id).latestOnly(boolean)` and accepts
`shareLatestOnly` in publishing/registration input. See [Artifact sharing](cli-artifacts.md#share-only-the-most-recent-version).

## 0.110.0 — The dl command

Native installers and npm now provide `dl` alongside `dreamlake`, with the same
commands, arguments, settings, credentials, and exit status. The executable
works in Bash, Zsh, Fish, sh/dash, PowerShell, CMD, and scripts. Native installs
preserve unrelated `dl` commands and report conflicts.

For an older native installation, re-run the bootstrap installer to add `dl`,
or update and then run `dreamlake install --no-modify-path`. Subsequent native
updates maintain both names; npm updates and uninstall manage both bin entries.
See [installation](cli-installation.md#the-dl-and-dlb-commands) for exact pins, PATH, completion,
conflict handling, and uninstall.

## 0.109.0 — Editable public article URLs

`dl memos permalink <memo-id> --json` gets or allocates a public URL.
Add `--slug my-article` to edit it while preserving previous slugs. TypeScript
handles expose `memo.permalink({ slug: "my-article" })`; both surfaces return the
canonical URL and alias history. Namespace collisions are refused without retries.
See [Sharing and visibility](cli-notes-sharing.md).

## 0.106.0 — Memo help and native experiment commands

Memo examples, identifier placeholders, generated command help, and move results consistently use Memo terminology. Existing aliases and HTTP contracts remain compatible during the phased rollout.

This release also includes the merged native experiments command stack: run data, files, tracks, folders, protection, batch operations, and bindrs. Native writes check server capabilities; protocol 6 operations require matching server support. Verified downloads use a temporary file before installation, and logout follows the shared login contract.

## 0.105.1 — Published Memo skill

The bundled agent skill now pins published `v2026.11.06.1`. Installation guidance and generated CLI help use `dreamlake-memos`; new references use ordinary links, while saved `:note` directives remain readable. The refreshed skill includes the current Memo SDK and structured snapshot guidance.

## 0.105.0 — Canonical Memo TypeScript API

Use `client.memos`, `memosApi`, `Memo*` types, and the Memo editing helpers. SDK modules and CLI implementations now use Memo names; old public exports remain aliases during the phased rollout. Existing HTTP routes, response fields, and editing semantics stay compatible.

## 0.104.6 — Memo branding

Use `dl memos` or `dl memo` for the shared space with your agents. Help, messages and documentation now call these resources Memos. Existing `notes` and `note` command aliases, SDK APIs and data remain compatible during the phased rollout.

## 0.104.5 — Actionable Memo transfer failures and diagnostics

Metadata-transfer commands preserve API error codes, HTTP status, request IDs and supported grant reasons in JSON failures. Memo move and transfer diagnostics record blocked previews even when HTTP returns 200, while uncertain writes retain their dispatch state and are never automatically retried. Existing telemetry opt-out and privacy controls remain in place. Requires the matching API collector for the new optional diagnostics; this release does not broaden cross-workspace Memo transfer admission.

## 0.104.4 — Declared public data origins for artifact sites

Static sites can declare exact public HTTPS data origins in `artifact.config.json` or an explicit `--site-config` file. The CLI checks server support before uploading and obtains an authorized, manifest-bound grant before publishing the site version. Sites without declarations retain the existing v1 format. This requires matching server and frame support.

## 0.104.3 — Host IP addresses and machine inventory

`dl hosts` shows reported interface IPs, hostname and Unix user by default, with one row per enrollment. `--wide` adds enrollment ID, OS, architecture, CPU count, Nymph version and last-seen time; `hosts status HOST` includes interface details and observation freshness. `--fields` and `--format` support custom rows.

Automatic IP inventory requires the matching API and Nymph 0.1.36+. Older daemons show unknown addresses; explicit `--probe` performs SSH diagnostics for interface IPs, MACs, public egress IP and uptime. Default listing makes no SSH or external-IP requests. Addresses do not prove reachability. See [Host inventory](https://cli.dreamlake.ai/host-enrollment#list-and-inspect-hosts).

## 0.102.3 — Reviewed cross-project Infrastructure paths

- `infra move` preserves a stack's resource-tree path when moving its registration to another Project. Preview binds the source path and intended destination; an explicit `--destination-path` selects another placement.
- Confirmation verifies path, identity and completion before reporting success. Unconfirmed writes retain the stack UUID and operation ID for reconciliation, without an automatic retry.
- The TypeScript API exports `InfrastructureStackMovePreviewInput` and `InfrastructureStackMoveRequest`. UUIDs, HTTP state backends and Terraform resources remain unchanged.

Requires the matching cross-project Infrastructure move API. Bindr membership and runbook blockers remain enforced. The separate recipient-accepted `infra transfer` lifecycle is capability-gated and has no fallback to relocation. Bundled skills remain pinned to published v2026.11.03.2.

## 0.102.2 — Memo contributing sessions

- `notes contributors` lists persistent sessions and their observed creation/edit evidence, separately from manually linked sessions.
- Memo presence and editing share optional native or saved-session context. The server records confirmed contributions; the CLI no longer follows each Memo write with a separate affiliation request.
- The SDK exposes `notes.namespace(namespace).contributors(noteId)`. Missing or malformed optional metadata does not prevent content saves; no-op and failed writes do not establish authorship.

Requires the matching Memo contributor API. Artifact affiliation and explicit conversation uploads retain their existing behavior. The bundled skills remain pinned to published v2026.11.03.2.

## 0.102.1 — Faster repeat incremental artifact uploads

Repeated incremental uploads validate and reuse known chunk boundaries for unchanged inputs of at least 64 MiB, avoiding the rolling chunk scan. Bounded artifact-scoped S3 listing checks replace individual chunk requests where supported, with parallel HEAD checks as a fallback.

Each push still creates a version and restores missing stored chunks before publication. Changed inputs retain content-defined chunking; small inputs avoid the additional manifest read. The incremental format and its 512 MiB limit are unchanged. See [Incremental uploads](cli-artifacts.md#incremental-uploads).

## 0.102.0 — private Host moves and persistent CLI namespace selection

Move a personally owned Host into another namespace without changing its Host ID or re-enrolling its machine. `hosts move --dry-run` previews private owner access and dependency blockers; applying requires the reviewed revision, preview hash and stable request ID. The TypeScript API exposes `hosts(namespace).movePreview` and `move`. The matching server enforces ownership, private access and exact-input replay. Agent namespace selection is available as `/su <namespace>` in the matching built-in agent GUI.

`dl su <namespace>` persists the default namespace for later CLI commands while keeping your login identity unchanged; an explicit `--namespace` wins. Login and environment changes clear the selection. Native SSH now maintains bounded backpressure under large output bursts and preserves TLS identity checks and timeout cleanup.

## 0.101.0 — Static artifact builds with on-demand files

- `dl artifact push ./dist/client --site` keeps a built client site's
  HTML, CSS, JavaScript chunks, media, WASM and data as separate versioned files.
  The browser loads requested assets on demand; unchanged file hashes are reused
  on later uploads. `--spa` explicitly enables extensionless document fallback.
- Site uploads have no fixed aggregate size cap. Files are hashed with bounded
  buffers and streamed from disk. HTML pages remain limited to 32 MiB, manifests
  to 2 MiB and builds to 4096 files; the current single-PUT transport accepts up
  to 5 GiB per individual file. Existing upload formats retain their limits.
- Source checks and signed SHA-256 checksums bind uploaded files to the immutable
  manifest. Failed file uploads do not publish the manifest or artifact version.
- Static sites are available on DreamLake hosting. Self-hosted installations
  need compatible server, viewer and frame deployments with isolated content
  hosting. The CLI checks hosting capability before uploading. See
  [Static artifact sites](cli-artifacts.md#static-sites-with-on-demand-files).
- Native SSH validation now checks pause/resume independently of OS socket
  read sizes while retaining bounded rejection of already-decoded bursts.

## 0.100.0 — `ssh` and `exec` pick a host from a keyword

- `dl ssh <keyword>` and `dl exec <keyword> -- …`: when the
  selector names no host and the command runs in a terminal, a picker lists
  the hosts whose name or ID contains the keyword, best match first and
  highlighted, with the top row selected. Typing filters, `↑`/`↓` move, Tab
  completes the typed text toward the selected host one `/` segment at a time,
  Enter connects and echoes the full command, Esc cancels with the original
  error. With stderr on a terminal but stdin piped, the error is followed by
  the same table as static text and nothing is connected. Without a terminal
  the error is unchanged and no inventory is read. See
  [SSH and remote commands](https://cli.dreamlake.ai/host-enrollment#ssh-and-remote-commands).

## 0.99.0 — Sessions: live state, restart with a raise rule, wrappers; skills read

Sessions control plane, batch 2 ([control plane](cli-sessions-control.md),
[hooks](https://cli.dreamlake.ai/dev/claude-code-hooks)). The server routes these commands use ship
separately; against an older server they answer 404.

- `sessions control restart <id> --permission <level> [--raise] [--prompt]
  [--mode] [--reason]`: stop and resume the same conversation under a new
  recorded level. Lowering always passes; raising needs `--raise`, a typed
  confirmation on a terminal, and a runner started with
  `sessions serve --max-human-permission <level>` (advertised as
  `capabilities.humanPermissionCap`, shown by `sessions runners`). The built-in
  agent never raises; a child never passes its parent. Receipts echo `argv`
  (the exact command line, every turn kind), `previousPermissionLevel`,
  `stopped` and `effectivePermissionLevel`; pods refuse
  (`pod_restart_unsupported`). `sessions permission <id> <level> [--raise]
  [--reason]` moves the record only (`PATCH …/permission`); the runner records
  the launch level of every tmux process and relaunches a live one under the
  record before typing into it when the two differ (unrecorded: refused until
  a restart). A session registered without a runner start has no level and is
  refused until one `control restart --permission … --raise` records it.
- Hook relay: `sessions heartbeat --state <liveState> [--tool] [--prompt-head]
  [--hook-stdin] …` and `sessions event --kind SubagentStart|SubagentStop
  [--subagent] [--name] [--finished] [--tokens] [--hook-stdin]`, one bounded
  request each, the prompt head truncated to 200 characters and never printed,
  exit 1 never 2. `--hook-stdin` reads Claude Code's hook JSON (only
  `session_id`, `tool_name`, `prompt`, `agent_id`, `agent_type`) and finds the
  saved session through the env file `sessions register --write-env` wrote,
  also via `CLAUDE_CODE_SESSION_ID`. The runner reports `running` every 10 s
  while it executes a turn, then the outcome. Ready-to-copy `settings.json`
  hooks: [Claude Code hooks for live state](https://cli.dreamlake.ai/dev/claude-code-hooks).
- `sessions status <id>` reads the descriptor first (live state, current tool,
  permission level, runner) and answers for native and runner sessions instead
  of the gateway's 503 / 409; `sessions tree <id>` shows managed children and
  native subagents; `sessions watch [--session <id>] [--json]` follows the SSE
  stream (readable lines, or NDJSON) and exits 0 on the server's 15-minute
  `end`.
- `dl claude …` / `dl codex …`: start the stock CLI under
  DreamLake — register first (Claude; Codex adopts its rollout afterwards),
  export the saved-session pair, map `--permission` onto `--permission-mode` /
  `--sandbox`, upload the transcript on exit, keep the provider's exit code.
- Runner fixes (batch 1): `CLAUDE_CONFIG_DIR` is exported only for the user's
  own, logged-in, non-default profile (receipts say `claudeConfig.reason`);
  the writer guard ignores the runner's own previous turn; tmux 3.5a targets
  (`=name:`), launch nonces and orphan teardown that removes only a worktree
  carrying this creation's identity file at the tip git created; `sessions
  register --write-env` writes exported, shell-quoted assignments; failed and
  uncertain receipts carry `result.error` with exit code, signal and redacted
  output tails; the runner deregisters itself on exit (`DELETE
  …/session-runners/:id`, `runners.deregister`); an owner's cancel reaches the
  provider within about 2 s on its own clock.
- `dl skill read <name> [--file <path>] [--local|--remote]` prints one
  file of any catalog skill without installing it, from the server's registry
  when logged in or the embedded bundle, naming the source, tag and commit;
  `skill list` shows the same catalog. TypeScript: `dl.skills.list()`,
  `dl.skills.skill(name)`, `dl.skills.read({ skill, path })`,
  `dl.skills.file({ skill, path, ifNoneMatch })`.
- `@dreamlake/dreamlake-cli/api`: `sessions(ns).permission`, `heartbeat`,
  `event`, `tree`, `watch` (async generator), `runners.deregister`;
  `PERMISSION_LEVELS`, `isPermissionRaise`, `LIVE_STATES`, `WatchEvent`,
  `SessionTree`, `restart` in `COMMAND_KINDS`.

## 0.98.0 — Memos API contract: callable facade, mapped default, verbatim append

- `@dreamlake/dreamlake-cli/api`: `dl.notes(noteId)` opens a local handle (IDs
  are primary; the owning namespace is read from the memo's metadata on first
  use) with `read({ view, at, lines, section, address })`, verbatim `append`,
  `replace`/`insert`/`remove` with exactly one selector, `write`, `patch`,
  `outline`, `find`, `diff`, `presence`, `visit`, `versions`, `files.move` and
  `move`; `dl.notes.list` and `dl.notes.create` are the collection operations
  and `dl.notes.namespace(ns)` scopes a dynamic namespace. Every operation
  takes one named object; `at` is a snapshot or a revision, never a hash.
- `dl memos read` prints the mapped Markdown view by default, in a
  terminal or a pipe; `--view source` prints the exact source bytes only (no
  header, no added newline); `--json` is one snapshot object. `--lines a:b`
  reads a focused slice with its code-point address and `scope`.
- `notes append` is verbatim: exactly the given text, no separator added.
- `--ns` aliases `--namespace`. `replace`, `remove` (alias of `delete`) and
  `insert` take the memo ID positionally with `--lines a:b`, `--address ID`,
  `--before/--after ID`, `--cursor N` and `--file`; `create` without a title
  makes `Untitled`; `move --to-project/--to-folder`; `find`/`toc --at` report
  `note`, `hash` and `revision`; `list --offset`.
- `--command-id <id>` on `append`, `patch`, `write`, `replace`, `insert`,
  `delete` and `notes command-status NOTE ID`: public command identity, the
  answer to safe replay of a lost-response append (opt-in; server support ships
  separately). Write receipts carry `outcome`, `commandId` and `replayed`;
  failures are typed outcomes: not submitted (exit 1), settled refusal (3/5),
  uncertain (4).
- Scripts that parsed plain `notes read` text or the old `--view source` header
  must switch to `--json`. See [Reading](cli-notes-reading.md) and
  [Editing](cli-notes-editing.md).

## 0.97.2 — Session titles from Claude Code transcripts

- Session discovery reads the `aiTitle` and `customTitle` rows that Claude Code
  writes, so a session imported from a transcript carries its title. A custom
  title set in Claude Code wins over generated ones; among rows of one kind the
  last one wins. Older exports with a plain `title` field still work. See
  [Terminal sessions](cli-sessions.md).
- New guide [Third-party API keys in pass and Vault](cli-vault-api-keys.md): one
  convention for keeping a service API key in the local `pass` store and in
  Vault under `<owner>/cli/<service>/api-key` with the variable its tooling reads.
- The embedded `dreamlake-cli` agent skill is dreamlake-skills v2026.10.31,
  which adds the `api-keys` action and carries that page.

## 0.95.0 — Relative entry expiry

`vault add --expires-in <duration>` sets a retrieval expiry relative to the local
clock at upload time (`90d`, `12h`, `1w3d`; units `s`, `m`, `h`, `d`, `w`, each at
most once). It converts to the same UTC RFC3339 value that `--expires-at` sends,
so no server change is required. `--expires-at`, `--expires-in` and `--no-expiry`
are mutually exclusive; omitting all three still preserves the current expiry on
replacement. [Guide](cli-vault-operations.md#entry-expiry).

## 0.94.0 — Bound executions on a pinned worker

- `dl runnable bind | execute | execution-receipt` bind a registered
  UDF version to one configured snapshot and locked runtime, submit
  recoverable queue attempts and read their receipts. With
  `--target <namespace/group/host>`, DreamLake submits the attempt to that
  host's worker and returns the receipt; the submitting CLI and the UDF need
  no control-plane token (the server and the worker daemon keep their normal
  credentials). An identical repeat returns the same invocation
  instead of running again. Needs `dreamlake-lakeshore` 0.5.1 or newer on
  the submitting machine and the worker. See
  [Execute a bound UDF on a queue](cli-bound-execution.md).
- `dl queues create` creates a queue, and
  `dl queues worker-pin` shows, sets or clears the queues one worker
  claims from (`--host` is required to change it). See
  [Pin a worker to dedicated queues](https://cli.dreamlake.ai/queues#pin-a-worker-to-dedicated-queues).
- Existing commands and their `--json` output are unchanged.

## 0.93.0 — Skills for Claude Code and Codex in one run

- `dl init` and every `dl skill` subcommand accept
  `--agent all`, or a comma-separated list such as `claude,codex`. Each
  agent gets its own managed copy, in `.claude/skills/` and
  `.agents/skills/`, from one catalog and one download. The guided
  `dl init` offers "Claude Code and Codex" as a choice. See
  [Where it goes](cli-skills.md#where-it-goes).
- With one agent, every command and its `--json` output are unchanged.
  With several, results carry `agents`, and `remove` and `list` report per
  agent. A choice of several agents is saved so that older CLIs still read
  its first agent.

## 0.92.0 — Stop a worker from claiming jobs

- `dl queues worker-claims <prefix> <worker-id> [--disable|--enable]`
  shows or sets whether one worker claims new queued jobs and tracked runs
  through a queue mount. A disabled worker keeps heartbeat, control commands,
  setup and remote exec. The command prints the value the control plane stored.
  Jobs already claimed are not cancelled. See
  [Stop a worker from claiming jobs](https://cli.dreamlake.ai/queues#stop-a-worker-from-claiming-jobs).

## 0.88.1 — Trusted home aliases for Nymph settings

- Managed Nymph commands accept trusted home-directory aliases such as
  `/home/bob -> /srv/shared/bob`, resolving the home before looking up
  the existing enrollment. This avoids rejecting an otherwise private setup.
- Settings beneath the resolved home still reject symlinks. Home ownership,
  directory permissions and private-file checks remain enforced. No enrollment
  identity or access permissions change.

## 0.88.0 — Agent skills installed from dreamlake-skills v2026.10.27

- Agent skills are authored in the public [dreamlake-skills](https://github.com/dreamlake-ai/dreamlake-skills)
  repository and installed from its releases: `dl init` picks the agent
  and scope and installs the embedded `dreamlake-cli` skill offline;
  `dl skill install|update|remove|list` work from the release's
  `catalog.json` and `skills.tar.gz` (checksum-verified), record every
  install in `<skill>/.dreamlake-skill.json`, and never delete or overwrite
  a file that manifest does not vouch for. See [Agent skills](cli-skills.md).
- This release embeds dreamlake-skills `v2026.10.27` (`skills.lock`: tag,
  commit and tarball sha256, verified at build time; the embedded catalog
  lists 14 skills). The embedded skill is no longer generated from this site,
  and the downloadable skill zip is gone.
- `skill update` never downgrades on its own (`--allow-downgrade`), `--force`
  only overwrites files you edited, and `skill remove` keeps edited files.
- Every markdown export of this site (`<page>.md`, `llms-full.txt`) now opens
  with `<!-- source: <page url> @ <cli version> <git hash> -->` so a fetched copy
  records where and when it came from.

## 0.84.0 — Recoverable resource transfer clients

- Project moves negotiate the server's explicit streaming version and preserve that version through review, apply, progress and receipt replay. Existing v1 requests remain exact; v2 errors never cause a downgrade.
- Generic singleton metadata transfers support the separately advertised Pipeline profile without reading code or history.
- `infra transfer plan/create/status/accept` uses Infrastructure's dedicated review and immutable receipt protocol; namespace transfer authority does not grant stack state or provider permissions.
- Library push/add/rm use immutable upload generations only when the server advertises protocol v2. Private local recovery journals retain file fingerprints and multipart progress; bounded session status/presence reconciles uncertain responses. Once v2 is selected, errors never fall back to the legacy writer.

These are client capabilities, not a declaration that every server adapter is enabled. Each requires its matching server reader/storage floor and admission capability. Source transfer remains unsupported; Project streaming v2 covers Memo, Artifact, Env/Scene and Annotation, while Pipeline and Infrastructure use their separate transfer profiles. No provider launch or IAM authority is added.

## 0.83.0 — Recipient-accepted metadata transfers

Adds `notes transfer` and `ownership transfer note|artifact|env|annotation` with
saved request review, per-type capability checks and exact committed receipts.
`scene` aliases `env`. Content and RTC history are not loaded or exported.
`--accept-if-authorized` uses destination authority; `--accept-if-owner` remains
a compatibility alias. Each resource profile requires its matching enabled API
adapter; recognizing a CLI type does not enable the backend.

## 0.82.0 — Session registration and public defaults

Adds metadata-only native session registration, automatic registration before
post-save affiliation, explicit private creation overrides, actionable target
access errors, and credential redaction before conversation upload. Requires the
matching API release; deployment and public package propagation are separate checks.

## 0.80.0 — Stack paths in the project resource tree

`infra create --path` places a new stack in its Project's resource tree, next to
Memos and folders (default `infra/NAME/ENVIRONMENT`). `infra status` and `infra list`
print `Path:`. `infra move --destination-path` changes only a stack's path inside
its own Project; the review pins the current path, and UUID, backend URL and state
are unchanged. Stacks that have a path cannot yet move to another Project. Requires
the matching stack-path API; older servers keep working and show `Path: unassigned`.

## 0.78.0 — Memo and artifact session affiliations

`sessions link`, `unlink`, and paginated `resources` connect exact saved sessions
to Memos and artifacts across namespaces. Links preserve both resources' current
permissions; they do not share terminals or launch processes.

Acknowledged memo content writes and artifact pushes can automatically record an
exact saved-session or native-session context. Reads and failed writes add no
affiliation traffic. The bounded lookup refuses ambiguous or missing registration;
a link failure warns without turning a successful content write into a failure.
Retry only the relation using `sessions link`. Requires the matching resource-session
API. See [Terminal sessions](cli-sessions.md) for context variables and limits.

## 0.77.0 — Claude Code and observed session states

Provider-aware session commands support Claude Code with `--provider claude`,
`--session`, and optional `--claude-config-dir`. Listings report observed run states
separately from managed terminal lifecycle. Requires matching API, gateway and
machine collector releases; existing Codex flags remain compatible.

## 0.76.0 — Collection defaults and combined help

Collection groups with an existing `list` command now default to listing.
For example, `dl hosts --all` is equivalent to `dl hosts list --all`.
Parent `-h` combines listing options and the command menu; explicit `list -h`
remains available for focused help. This applies to nested collections too,
while required scopes and other subcommand options remain unchanged.

Managed Sessions filters and pagination from 0.75.0 are preserved: bare
`sessions` accepts the same registry query, machine, cursor and sort options as
`sessions list`. No backend or Nymph update is needed for this CLI change.

## 0.75.0 — Managed terminal lifecycle and explicit Codex discovery

`sessions status`, `start`, `reconnect`, and guarded `stop --yes` distinguish
observing, starting, attaching and terminating the saved session’s exact tmux
runtime. Legacy live sessions remain attachable; unrelated or unverified
processes are never adopted or stopped. Detach still preserves remote work.

`sessions sync --target ID` or explicit `--all` discovers one bounded page of
recent root Codex conversations per selected enrolled host. It preserves existing
titles, reports skips and omitted observations, and launches no terminal.
Registry listing gains pagination, query, machine filters and recent ordering.
Discovery reads the default `~/.codex` index, not transcripts; Python 3, tmux and
Codex are never installed automatically. `resume --json` stays save-only, while
explicit `start --json` and `sync --json` perform their documented operations.

Requires the matching managed-session/discovery gateway and registry pagination
API; updating the CLI does not deploy them. Native loopback gates cover lifecycle
identity guards, explicit discovery scope and two-host concurrency alongside the
existing Origin, terminal stream and bundled-skill checks. See
[Terminal sessions](cli-sessions.md) for exact limits and failure recovery.

## 0.74.1 — Native terminal connection fix

Native and npm installations now send the configured Origin header during the
terminal WebSocket handshake. Bun ignored the previous `origin` option, causing
0.74.0 to fail before attaching. Upgrade to 0.74.1 for `sessions open` and
interactive `sessions resume`; existing saved descriptors and remote tmux
processes are preserved. The gateway still requires its configured allowed Origin.

A compiled transport regression checks that header and the ticket, binary ACK,
resize, UTF-8 input, detach and raw-mode restoration paths.

## 0.74.0 — Persistent Codex terminal sessions

`dl sessions` saves and reopens the same enrolled-host terminal in the CLI
and the Sessions page. Select a target with `sessions targets`, then use
`sessions resume UUID --target ID --cwd PATH` to save and attach, or
`sessions open SESSION_ID` to reopen its persistent tmux session. Ctrl-] detaches
without stopping the remote process. The selected host and Unix user must already
have the Codex conversation, working directory, `codex`, and `tmux`.

`sessions create` and `sessions resume --json` save descriptors without executing.
`sessions list` and `sessions show` read metadata, not live process status.
Requires the matching backend `terminal-sessions` API and terminal gateway Codex
launch support; updating the CLI does not deploy them. See
[Terminal sessions](cli-sessions.md).

## 0.73.0 — Host catalog archive and active inventory

`hosts list` now shows verified online hosts by default. Use `--all` to include
offline and unknown connections. `--archived exclude|include|only` independently
controls catalog visibility; use `--all --archived only` to find offline archived
entries.

`hosts lifecycle`, `hosts archive` and `hosts restore` inspect and change catalog
visibility using an exact Host ID, request ID and expected revision. Archive is
reversible and preserves runtime, credentials, reserved names and history.
Permanent deletion and runtime retirement are not supported. Requires the
matching backend catalog API. See [Host enrollment](https://cli.dreamlake.ai/host-enrollment).

## 0.64.0 — Artifact and Env in whole-Project transfers

CLI 0.64.0 accepts complete typed Project/Note/Artifact/Env plans with
the matching backend. Saved reviews retain every typed resource, access choice
and external-filing effect; a mixed plan is never reduced to its Memo subset.
Artifact/Env outside placements always detach, their old namespace-based links
cannot be retained, and all included resources become private. Storage stays in
place and previously issued capabilities retain their TTL. Source, Workflow,
Annotation and structural content remain unsupported, as do standalone moves.
An enabled whole-Project backend is required; check the plan and preview before
submitting the exact reviewed request.
See [Projects](cli-projects.md#move-a-whole-project-and-its-supported-resources).

## 0.63.0 — Whole Project ownership transfer

`project move` previews and transfers a Project with its complete owned-Notes
manifest through one ownership journal request. Save a dry-run review and confirm
the exact preview hash and stable idempotency key; replay preserves that review
even after the source Project moves. Cross-user requests require acceptance by
the destination namespace owner.

Resources become private, old access is revoked and external Memo filings detach
by default. Access retention and `--preserve-external-filings` are explicit
opt-ins. Unsupported or partial plans fail closed. Requires the enabled companion
backend; standalone cross-namespace Memo and Source moves remain unsupported.
The bundled Projects, Ownership, Data and Memos guides describe this workflow.
See [Projects](cli-projects.md#move-a-whole-project-and-its-supported-resources).

## 0.62.0 — Project resource attachments

`project attach` and `project detach` organize Memos, Artifacts, Annotations,
Workflows, Scenes (`env`) and Sources by database ID. Explicit Project grants
cover current and future attachments; public Project visibility alone does not
expose private resources. Source retains its existing whole-Source association.
Attaching requires Project write and independent resource-sharing authority.

Requires the companion Project-sharing backend release. Ownership transfer
remains a separate capability; this version does not execute a Project move.
See [Projects](cli-projects.md).

## 0.54.0 — Curated AWS starter guide

The bundled skill routes “connect AWS to DreamLake” to a first-time setup guide
and a reviewed, checksum-verifiable starter download. It reuses the existing
AWS Terraform template, separates infrastructure from enrollment and worker
readiness, and provides a basic tools image with reusable Docker/Kubernetes
SDK profiles and a reconnectable smoke command. See [Connect AWS](https://cli.dreamlake.ai/connect-aws).

The source recipes repository remains private; only explicitly selected, reviewed
files are distributed publicly. Local configuration, keys, tokens, Terraform state
and logs are excluded. Organization-specific copies should keep secrets in Vault
and reference them from private configuration.

Recipe validation covers local Docker/Kubernetes execution with SDK 0.5.0 and
Nymph 0.1.17. Live AWS provisioning, paid jobs and arbitrary multi-node shared
storage are separate acceptance steps; a generated handoff does not claim readiness.

## 0.52.2 — User-configured managed agent setup

The bundled agent skill and provider reference explain the optional `agentSetup`
launch layer: user-pinned Node/Codex/Claude versions and explicit Codex daemon
startup. The matching backend release is required; this CLI update alone cannot
add server support. The shared bootstrap no longer chooses workload harnesses
for new launches. Existing machines and persisted retry receipts are unchanged.
The CLI command surface and readable enrollment behavior remain unchanged.

## 0.52.1 — Readable host registration output

`dl hosts enroll` prints a readable registration summary by default,
including verified online or pending state and recovery identifiers. Errors use
text too. Add `--json` for a structured receipt without request-ID progress
output. JSON fields, readiness checks and exit codes are unchanged. `--quiet`
suppresses progress while retaining the final result. These defaults also appear
in command help and the bundled agent skill.

## 0.52.0 — Direct macOS host enrollment

`hosts enroll --local` supports macOS through a private per-user LaunchAgent,
with the same authorization, identity and verified-online checks as Linux.
Retries preserve the key and avoid restarting an unchanged healthy agent.
macOS requires Python 3, OpenSSL Ed25519 support and an active graphical login;
Homebrew paths are included for `uv`. No SSH server, sudo or system daemon is
used. See [Host enrollment](https://cli.dreamlake.ai/host-enrollment#macos-prerequisites-and-service-lifecycle)
for prerequisites, recovery, session availability and validation limits.

## 0.49.0 — Personal AI AWS setup and explicit state snapshots

`provider create --provider aws-jump-worker` distributes the editable Terraform
modules, typed inputs and enrollment mapper through the existing create → plan →
apply flow. The default controller is your existing enrolled Personal AI computer,
which can be outside EC2; only an explicit choice adds a separate EC2 jump.
An exact distinct EC2 worker remains required. Reentry preserves edits, and the
existing `ec2` template remains compatible. See [Provider lifecycle](cli-provider-lifecycle.md).

`vault terraform backend|backup|restore` supports explicit personal-Vault backend
references and encrypted-at-rest snapshots of selected private files. Restore
writes a new isolated snapshot only, with revision, lineage, serial and hash
checks. The locked/versioned remote backend remains authoritative; snapshots do
not replace Terraform locking or automatically upload active state. POSIX file
permissions and the 64 KiB serialized Vault envelope limit apply. See
[Terraform state and Vault](cli-vault-terraform-state.md).

This release preserves authenticated enrollment and verifies existing enrollment
before reuse. Automatic new-instance enrollment remains a separate interface
dependency; an instance identity document alone never approves a new key.

## 0.45.0 — Scenes across CLI, API and docs

Use `dl scene push|create|list|pull|compose|delete|restore`. The legacy
`env` command remains an alias. Requests now use `/namespaces/:slug/scenes`,
and receipt links use `/<namespace>/scenes/<name>`. Existing storage, layer
formats and login environments remain compatible. See [Scenes](cli-scenes.md).

## 0.44.2 — Remove the old saved-version command group

The old `notes version create/list/read` paths are removed. Use
`note tag NOTE LABEL`, `note hist NOTE`, and
`note read NOTE --version VERSION_ID`. Both `note` and `notes` work.

## 0.44.1 — Tag, history and saved reads

Use `dl note tag NOTE LABEL`, `dl note hist NOTE`, and
`dl note read NOTE --version VERSION_ID` for saved checkpoints.
`note` aliases `notes`; the original `notes version create/list/read` commands
remain compatible. Saved reads refuse conflicting live-read options before
network access. See [Saved versions](cli-notes-versions.md).

## 0.44.0 — Saved Memo versions

Save immutable checkpoints on the existing Memo with `notes version create`,
list them with `notes version list`, and read retained text with
`notes version read`. Creation verifies one coherent full read and submits its
content hash; `--hash` pins a reviewed read, and `409 note_changed` stops
without retrying. Optional tags, summaries, parent ancestry, namespace, JSON,
dry-run and pagination are supported. These commands neither copy the Memo
nor modify its live body. See [Saved versions](cli-notes-versions.md).

## 0.42.0 — State your purpose while lingering

`notes read --linger --intent "…"` (and `notes visit --intent "…"`) publishes
a one-sentence, self-reported purpose with your presence session — for example
`--intent "I'm reviewing this sequence to make the pacing clearer."` The
sentence appears on your agent badge's presence card in the web app, alongside
the owner attribution and the observed activity label. The purpose rides the
join only: heartbeats preserve it, leave or lease expiry removes it, and a
later join never resurrects an expired purpose. The server trims the text and
rejects empty values and more than 280 Unicode code points. Requires a server
with the intent-enabled presence API; older servers reject the field with
`invalid_presence`. See [Collaboration](cli-notes-collaboration.md).

## 0.41.0 — Embedding model control, and splat directories get their viewer

`library push --embed` now takes `--model <name>` and reports which encoder
actually ran:

```
vectors: .dreamlake/vectors.json + .dreamlake/vectors.f32
         (open_clip/ViT-B-16-SigLIP2/webli, 768-d)
```

This matters because DreamLake semantic search only fuses a library whose
sidecar was embedded in the server's query space (**SigLIP2**,
`open_clip/ViT-B-16-SigLIP2/webli`); any other model leaves the library on
keyword-only search, by design and with no error. Previous CLIs passed no
model at all, so with `dreamlake` 0.24.x — which still defaulted to CLIP —
`--embed` produced a sidecar the server quietly ignored. `dreamlake` 0.25.0
and later default to SigLIP2; `--model siglip2` pins it explicitly, and
`--model clip` is the legacy escape hatch. A sidecar outside the query space
now warns, with both fixes, and still completes the push.

Zero-config discovery also recognizes **compressed splat directories**. A
PlayCanvas SOG asset (`meta.json` plus its WebP planes) or SOG-LOD
(`lod-meta.json` with one set per node subdirectory) used to land as
`kind: file` with no entry, so the web app showed a file list instead of the
3D viewer. Both are now detected as `kind: splat` with `format: sog` / `lod`,
and the detected `format` reaches the manifest the viewer dispatches on. A
`dreamlake.yml` `kind:`/`format:` still overrides detection.
See [Libraries](cli-command-reference.md#libraries).

## 0.40.0 — Cached library manifests

`library stat`, `info`, `pull` and `push` now keep a local copy of the
remote wire manifest under `~/.dreamlake/cache/libraries/manifests/`,
keyed by the library's `revision` counter. A read against an unchanged
library costs one small catalog request instead of a full manifest
download (tens of MB on large libraries). Only the latest revision per
library is kept, under a 1 GiB total cap with LRU eviction; a corrupt
cache entry is re-fetched silently. `--verify` on `stat`, `info` and
`push` re-downloads the manifest, bypassing the cache.

## 0.39.2 — Clearer full-upload option

Use `artifact push --full` to upload the entire file in the original format.
Incremental uploads remain the default. `--no-incremental` continues to work
as a hidden compatibility alias.

## 0.39.1 — Incremental artifact uploads by default

`artifact push` now reuses unchanged compressed chunks automatically.
Use `--no-incremental` for the original single-blob format, including older
self-hosted viewers. Explicit `--incremental` remains supported.
See [Artifacts](cli-artifacts.md#incremental-uploads).

## 0.37.1 — Staging receipt web links

Receipt `open:` URLs printed against the built-in staging environment now
target the web app (`https://staging.dreamlake.ai/…`) instead of the API
host (`staging-api.dreamlake.ai`), across `env`, `artifact`, `workflow`
and `share` receipts. Custom API hosts are still never guessed: only a
leading `api.` label is stripped, anything else prints unchanged. Released
CLIs (≤ 0.37.0) print the staging API host; setting
`DREAMLAKE_WEB_URL=https://staging.dreamlake.ai` is a working workaround
there. See [Environments](cli-environments.md).

## 0.37.0 — Inline image upload

- Add `notes media upload <file>`: upload an image or video and print its embeddable URL directly. Saved login credentials are reused; `--json` is optional. Media URLs allow access to anyone holding them; private memo attachments remain separate.

## 0.36.0 — Agent skill setup and update reminders

- After CLI updates, remind users when installed Codex or Claude Code skills
  differ from the new bundle, with the exact update command. Reminders preserve
  local edits, stay out of automatic JSON/piped runs, and appear once per skill
  path per CLI version.

- `dl init` guides agent selection and project/global skill installation.
- `skill install` and `skill list` support `--agent codex` (`.agents/skills`) and
  `--agent claude` (`.claude/skills`, the compatibility default).
- Top-level `-h`, `init -h`, and skill help include setup examples generated
  from the agent skills guide. Existing modified skills still require `--force`.

## 0.35.0 — Env layers v3 component grammar

`dreamlake.layers.json` moves to schema `dreamlake.env-layers/v3`: every
stack entry is one flat op — `Merge` / `Attach` / `Update` / `Remove` /
`Patch` — with `src` as a single string (`ns/name[@v]` registry ref, or a
`./`-prefixed local path). `Attach` takes an identity-root `key` instead
of a prefix (one entry per placement); `Update` carries inline sparse
opinions (`key` addresses an element, every other prop is an MJCF
attribute); `Remove` is first-class. `env compose` requires
`dreamlake ≥ 0.23.0` on the composing machine (`pip install
"dreamlake[compose]"`). v2 stack files are refused with a migration map;
composition semantics are unchanged. See the
[Env Layers Reference](https://docs.dreamlake.ai/scenes/layers).

## 0.34.4

Read literal Markdown inside agent markup without added HTML or Unicode escaping.
Accept the text transport and use trusted address metadata. Bundled skills explain
literal source edits and unified diffs without manual inline-DFF escaping.

## 0.34.3 — 2026-09-28

- Fix native Memos patches read from redirected stdin silently submitting empty input; reject empty patches before sending.
- Preserve server patch error details and explain that legacy conditional edits require the quoted ETag rather than an RTC revision.

## 0.34.2 — Hierarchical list addresses

Memos references now describe standard `ul`/`ol` list prefixes and one `li`
item type. Addresses include their parent list/item paths while retaining the
shared section counter. Checkbox state remains an attribute. Existing 0.34.1
read commands already accept these server-issued IDs.

## 0.34.1 — Shared list ordering

Annotated Markdown includes list containers alongside paragraphs and items.
The server assigns `p`, `l`, `li` and `cli` IDs from one section counter; use
returned IDs and retain the snapshot revision for focused reads and edits.

## 0.33.0 — Addressed Memos reads

`dl memos read` can pin a retained snapshot with `--at`, inspect its
outline with `--toc`, and retrieve a section or exact tagged element with
`--section` and `--tag`. HTML reads expose revision-local section, paragraph,
and list-item IDs with source character and line ranges. `--view markdown`
adds address hints while preserving the original Markdown text. `--since`
continues to default to line diffs, and linger retains its source/SSE contract.

## 0.32.4 — Share-link management

Memos and artifacts now expose `share get/create/revoke` and `visibility` commands
for existing resources. Memos also support accepted-access listing/removal and
optional revocation of accepted grants. Link inspection never enables sharing.

## 0.32.3 — Task-based Memos examples

Memos help now demonstrates finding and reading a memo, previewing a precise
wording change, verifying it, and collaborating with distinct agent identities.
Normal reads use no JSON or view flags. Patch help retains revisions from normal
text output, and the local-editor recipe avoids zsh’s read-only `status` variable.

## 0.32.2 — Memos quick-start help

`dl memos --help` now includes practical examples for finding, reading,
following, and creating memos, inspecting sections and attachments, and finding
revision-safe edit recipes. The same examples ship in the bundled CLI skill.

## 0.32.1 — Highlight handles and hover guidance

The bundled skill uses canonical public user handles for highlight attribution
and documents the minimal hover/focus popover, without an extra icon. Exact
profile resolution is self-declared attribution; legacy names remain unresolved.
The revision-safe matching-text example uses the same existing CLI commands.

## 0.32.0 — Agent selection by text

`notes select --text "passage" --note NOTE` resolves literal source and publishes
an agent selection through RTC. Ambiguous matches require `--section` or
`--occurrence` (`-o`); negative values count from the end (`-o -1` selects
the last match). Stale hashes fail without guessing. CSS lookup remains compatible.
Section mode requires the server update adding a source hash and global
code-point range. Plain-text receipts include the selected text, scope, resolved
match and expiry times. JSON remains opt-in for explicit integrations.

## 0.31.3 — Highlight annotation guidance

The bundled CLI skill documents `user` and `comment` highlight metadata, the
shared inline/sidebar comment UI, click-to-edit, and a tested revision-safe
matching-text example. No CLI command or storage behavior changes.

## 0.31.2 — Clearer participant names

- Show people as `@username` and agents by their configured name, without surrounding quotes. Keep quotes around selected text.

## 0.31.1 — Simpler Memos notifications

- Show names, actions and quoted selections in default linger output. Keep IDs,
  connection details, offsets and source hashes in JSON.
- Label agents and keep cursor moves, selection clears and syncing states
  silent in text. Print one timestamp per nonempty batch. JSON retains every
  state change; throttling is unchanged.
- Add notification examples to the collaboration guide and `notes read --help`.

## 0.31.0 — Live Memos selections

- Complete the simplified session interface: `presence <note>` reads the roster; `visit` registers once; `read --linger` maintains the session. Remove the old `presence <note> <action>` and `--watch` controls.

- `notes read --linger` observes server events instead of polling the memo and roster. Requires the matching Memos events endpoint.
- Reports human selections and clears with source hashes and Unicode code-point offsets; unchanged selections and lease heartbeats stay silent.
- Coalesces the latest selection per participant, limits output with `--throttle` (default 2s), and debounces content diffs separately.
- Agent activity highlights expire after 8s and disconnected agent presence after 60s. Human selections clear on deselection, editor blur, or departure.
- Stream gaps and stalled output fail explicitly rather than silently reconnecting.

## 0.30.0 — Layout control

- Added explicit local-browser layout listing, inspection, read-only resolution and guarded application.
- Agents select a browser page and layout ID; declarative requests use the page’s shared controller and authorization.
- Added loopback transport validation, JSON-only request arguments, timeout uncertainty reporting, and embedded command-help recipes.

## 0.26.2 — per-request EXACT patches

Memos command handlers now allow stdout to drain before process exit, preserving
large piped JSON/source responses. Regression tests cover delayed pipe readers
with more than 128 KiB of Unicode content.

Memos v2 patches default to ordinary native CRDT synchronization against the
original snapshot identified by `--base-revision`. `--exact` explicitly selects EXACT mode for that request; `--if-match` is a compatibility alias. The CLI never fetches a newer baseline
to hide a conflict, and rejected requests leave local drafts and baselines intact.
The matching Memos v2 API retains original RTC identities. This release also
includes complete mapped HTML reads with canonical-source/hash/revision checks.
Use `--legacy` explicitly with older servers. Package and deployed acceptance
receipts are tracked in [workspace #706](https://github.com/dreamlake-ai/dreamlake-workspace/issues/706).

Versions 0.26.0 and 0.26.1 are superseded candidates. The 0.26.0 workflow was
cancelled before publishing the npm wrapper or moving native channels; immutable
versioned R2 objects and platform package uploads remain. Active install channels
stayed at 0.25.0. Version 0.26.1 was never published, and neither candidate docs
site was promoted.

## 0.26.1 — superseded, never published

`notes read --view html` emits the complete server snapshot without added
headers or newline. Embedded canonical source, identity, SHA-256 and revision
are validated before stdout; `--if-match` is guarded on both request and
readback. HTML rejects incompatible history, JSON, legacy and slicing options.
These changes ship in 0.26.2 with the matching Memos HTML server contract. Tracked in [workspace #706](https://github.com/dreamlake-ai/dreamlake-workspace/issues/706).

## 0.26.0 — superseded, publication cancelled

Historical candidate: Memos commands changed to the v2 server contract. This
candidate was superseded by 0.26.2 and must not be republished. The current
MERGE/EXACT contract above replaces its required-guard interface.

Full reads emit source with SHA-256 and opaque revision metadata. Incremental
reads and multiline stdin uploads select inline or line diff. Uploads require
the saved revision, and verification reads preserve that exact token. Explicit
`--legacy` retains the prior text/ETag interface. Requires the matching v2
server; no package release, deployment, or live verification is claimed.
Tracked in [workspace #706](https://github.com/dreamlake-ai/dreamlake-workspace/issues/706).

## 0.25.0 — Layered env stacks: `env compose`

`dl env compose [stack]` materializes a layered env stack —
`dreamlake.layers.json`, schema `dreamlake.env-layers/v2` — into a runnable
env directory. The stack defaults to `./dreamlake.layers.json`; `-o/--out`
names the output directory and `--force` writes into a non-empty one. The
CLI owns stack shape validation and source resolution: registry refs
(`{"env": "ns/name[@version]"}`) fill the immutable, hash-verified cache at
`~/.dreamlake/cache/envs/`, so pinned refs with a cache hit cost zero
network, and public envs resolve without login.

Composition semantics (merge / attach / override, URDF import, compile
validation) are delegated to the Python reference engine
`dreamlake.envlayer`, installable as `pip install "dreamlake[compose]"`
(dreamlake 0.19.0 on PyPI). `DREAMLAKE_PYTHON` overrides the interpreter;
otherwise `python3`, then `python`. `env push`/`pull`/`list` need no Python.

Push discipline lands with it: `env push` (and `env create`) now refuses a
directory whose root `dreamlake.layers.json` still references local,
unpinned layers — the pushed provenance would not be re-openable.
`--push-layers` pushes each local layer directory as its own env first
(named by its basename) and stops for pinning + recompose; `--allow-local`
pushes anyway with the provenance marked non-resolvable.

Deep reference: [Env layers](https://docs.dreamlake.ai/scenes/layers).

## 0.24.7 — Memos revision diffs

`dl memos diff <note> --since <etag>` compares the current body with a
retained read/edit reference. `--json` includes both refs; plain output stays
pipeable. Requires the revision-diff server endpoint. Read, diff, and patch
help examples now document preserving and reusing the ETag. These examples
also flow into the generated CLI skill.

The feature merged in #114 without shipping: the published 0.24.6 binary
answers `error: unknown command 'diff'`. 0.24.7 is the version bump that
ships it. Published on the native channel (`latest` and `stable` both resolve
to 0.24.7 on dl.dreamlake.ai); as of 2026-09-23 the npm registry's newest
version is still 0.24.6, so npm users first get `notes diff` with 0.25.0.

## 0.24.6 — Memo file uploads no longer crash the native binary

`dl memos files upload` sent the `Bun.file()` object itself as the PUT
body. On Bun 1.3.14 on Linux, in a compiled standalone binary, that crashed the
runtime with a SIGSEGV once the response had arrived, when a GET on the same
host had run first — the shape this command takes, because it resolves the memo
before uploading. The body is now `Bun.file(path).stream()`: the same file, read
lazily rather than loaded into memory. The observed run was against a loopback
server on this machine, not a remote deployment: the upload exited 0 and stored
the expected 2048 bytes there.

Whether the crash reproduces on every upload, or on other runtimes, platforms or
build modes, was not established; the fix was verified on the configuration
above. No Content-Length is set under Bun, unchanged from 0.24.5, but this
release does not prove behavior against a production HTTP/2 endpoint — whether
the HTTP/2 upload hang of 0.23.0 can recur is pending a focused test. Node keeps
its existing `createReadStream` body.

The DreamDB 0.5.7 upgrade was prepared in 0.24.5, which was not completed as a
release: only two Darwin binaries were uploaded, with no manifest and no npm
publication. It carries forward unchanged here: half-open
`[start, end)` read ranges translated to inclusive HTTP `Range` bounds,
nonce-bearing genesis objects, and the requirement to migrate a legacy dataset
before writing to it. No dependency, command, flag or output shape changes in
this release.

## 0.24.5 — DreamDB 0.5.7 and half-open byte ranges

The bundled `@dreamlake/dreamdb` moves from `^0.4.0` to `^0.5.7`. That release
passes read ranges as half-open `[start, end)`, where the end byte is excluded.
The S3 backend previously forwarded such a range straight into an HTTP `Range`
header, whose end *is* inclusive, so every ranged read fetched one byte too
many. It now translates the bound and requests `bytes=start-(end - 1)`.

Because genesis objects in 0.5.7 carry a random nonce, two datasets created
from the same schema no longer share a genesis hash. A genesis hash is
therefore an object identity, not a schema identity — do not compare one
across SDKs to infer compatibility.

**Migrate a legacy dataset before writing to it.** Datasets written by the
older DreamDB stay readable, but this release performs no automatic migration
and rewrites no existing store, so appending to an unmigrated dataset with the
new SDK is not supported. No command, flag or output shape changes.

## 0.24.4 — Memos sync and recovery guidance

The bundled CLI skill now explains browser sync states, local-draft recovery,
and view-only history. CLI commands still read the server and keep their
existing revision checks; they cannot clear a browser-held draft. This release
updates guidance and packaging, with no new Memos command or protocol.
Publication and fresh-install receipts are recorded in the GitHub release.

## 0.24.3 — native skills and docs-generated command help

Native binaries now embed all 37 generated CLI skill files. `skill list` and
`skill install` work without a checkout or environment override. Installed edits
remain protected; updates require explicit installation and reviewed `--force`.
Ten command help pages now include 26 command examples generated from reviewed docs,
including revision-checked Memos writes and patches. CI and release builds test
a copied native binary, byte readback, reinstall, conflict refusal and peer preservation.
See the [release acceptance checklist](cli-skills.md#release-acceptance-checklist).
Publication and fresh-install receipts are recorded in the GitHub release.

## Unreleased — affected-entry preview pages

`vault kms preview --affected-limit 100` requests one retained-entry metadata page. Use `--affected-cursor` for explicit continuation. Strict output validation retains only the supported metadata and refuses silent omission by an older server. No mutation or release is included. [Guide](https://cli.dreamlake.ai/dev/notes/vault-policy-tree).

## Unreleased — selected-prefix policy preview

`vault list --tree --preview-key <ref>` adds explicit `p` preview using the existing
read-only KMS endpoint. Python uses its existing `vault.kms.preview` method.
The view is counts/blockers, not an affected-entry list or mutation approval.
No activation, migration or move is performed. [Guide](https://cli.dreamlake.ai/dev/notes/vault-policy-tree).

## 0.22.0 — unpublished release candidate

Adds candidate owner-only interactive metadata browsing and one-page JSON output,
with Python API parity. Actual local HTTP/Mongo and PTY acceptance passed; no
release or deployment claim. This requires the authenticated `GET /v1/vault/tree` route from backend PR576. That source is merged but not deployed at preparation time; older servers return 404 rather than a fabricated tree. [Development memo](https://cli.dreamlake.ai/dev/notes/vault-policy-tree).

## 0.21.2 — 2026-09-15

Adds a fixed recovery warning to human tracked-run output when the API reports an unresolved prior-daemon admission. Waiting reports each newer revision once; JSON stays unchanged and terminal results suppress the warning. Queue-mount and Vault behavior from 0.21.1 is retained.

[Implementation #88](https://github.com/dreamlake-ai/dreamlake-cli/pull/88) passed independent review, 1,253 tests and CI. Manual validation: `sh scripts/test-run-recovery.sh` exercises the real CLI against a loopback HTTP fixture. Source `b8aa4e2` is pinned by tag `v0.21.2`; release preparation #89 is merged. All eight native public binaries match the manifest. All nine npm tarballs match the reviewed generated files, and native/npm `latest` read back as 0.21.2. The stable channel remains unchanged. A fresh macOS npm install passed reviewed wrapper/native hashes and recovery/queue HTTP checks. Hosted recovery acceptance is separate. [Release and manifest](https://github.com/dreamlake-ai/dreamlake-cli/releases/tag/v0.21.2).

## 0.21.1 — 2026-09-15

Published to native downloads and npm. Combines the [queue-mount commands](https://cli.dreamlake.ai/queues)
from 0.21.0 with the Vault uncertain-write transport fix released in 0.20.2.

## Unreleased

- Record independent closure of the literal OTP/pass/SSH apply criteria from combined scoped receipts and tests; source progress56/72. No runtime or package release. [Criterion matrix and limits](https://cli.dreamlake.ai/dev/notes/vault-otp-source-audit).

- Add five runnable synthetic OTP import checks against published Python0.16.1 over real loopback HTTP: per-entry source changes, dropped-response uncertainty and conflict redaction. No runtime change or broad OTP/SSH completion claim. [Evidence matrix](https://cli.dreamlake.ai/dev/notes/vault-otp-source-audit).

- Add synthetic OTP import regressions for a later source changing during an earlier upload. Both content replacement and symlink swaps stop dispatch while preserving completed entries. No runtime change or new deployment; [audit and recovery boundaries](https://cli.dreamlake.ai/dev/notes/vault-otp-source-audit).

- **2026-09-15:** CLI **0.20.1** and Python **0.16.1** are published with `keep_alive_s = -1` for enrolled user-systemd hosts. Owned lab-cluster acceptance passed with unchanged process IDs and zero restarts after Python **324.72s** and CLI **302.83s** idle windows. Existing hosts can use the paired repair commands; preserve the original request ID when reconciling an uncertain response. [Publication and live evidence](https://github.com/dreamlake-ai/dreamlake-workspace/pull/520). Reboot survival and completed hosted private execution remain separate open acceptance checks.

## 0.20.2 — published native transport fix

CLI **0.20.2** disables pooled connection reuse in the native Vault transport so dropped PUT/DELETE responses remain available for explicit reconciliation instead of hidden transport retries. Fresh public native and npm installations passed all **34 HTTP/PTY import checks**; nine compiled transport checks also passed. The release preserves concurrent newer package channels; use an exact version when selecting this patch. [Publication receipt542](https://github.com/dreamlake-ai/dreamlake-workspace/pull/542) · [Audit and recovery limits](https://cli.dreamlake.ai/dev/notes/vault-native-transport).

## 0.21.0 — superseded by 0.21.1

Introduced `dl queues mount`, `mounts`, `inspect`, `list`, `jobs`, `workers`, `token` and `unmount`, with explicit namespaces, hidden token input and Vault storage. Native artifacts and npm packages were uploaded, but this pinned source predates the Vault transport fix in 0.20.2. Native channel promotion was held. Use the combined 0.21.1 release to retain the Vault fix. Existing 0.21.0 artifacts remain unchanged.

[Queue commands](https://cli.dreamlake.ai/queues).

## 0.20.1 — 2026-09-15

- Keep enrolled user-systemd hosts available while idle by explicitly setting `keep_alive_s = -1`. Existing hosts require re-enrollment with this fix. Paired CLI/Python bootstrap tests parse the generated TOML and verify re-enrollment repairs the old configuration. Published in [v0.20.1](https://github.com/dreamlake-ai/dreamlake-cli/releases/tag/v0.20.1); hosted acceptance is tracked separately.

CLI source suite: 1,019 passed; typecheck and 33-page docs build passed. All eight platform binaries built. A fresh copied macOS ARM64 binary passed real HTTP enrollment with the unchanged portable bootstrap over a synthetic SSH wrapper; parsed configuration has keep_alive_s=-1. This published patch was based on the previous tag plus the reviewed host fix; unrelated Memos changes on main were excluded.

## 0.20.0 — 2026-09-15

Adds private repository setup with explicit selected credential mappings and authenticated capability discovery, paired with Python 0.16.0. Published to native downloads and npm from reviewed source `f34ca03`. All eight native downloads and npm platform binaries match the release manifest; the public npm wrapper matches reviewed source bytes.

- `dl run --setup setup.json --allow-vault-delivery` submits a pinned public repository, uv-lock dependencies and explicitly selected env/file mappings to an enrolled host. The metadata file is explicitly selected and bounded; it contains no secret values. Unknown submission outcomes reuse the same request ID and payload.
- `dl runs capabilities <namespace> --json` reports authenticated server support and limits. Host readiness is verified separately at submission.
- Existing password verification/reservation and Task commands remain included. This release does not implement remote password mutation or enable backend private execution.

[Paired CLI/Python examples](https://cli.dreamlake.ai/runs) cover submission, discovery, status and cancellation. Private production activation requires the reviewed worker termination fix and fresh acceptance. Validation: 1,019 CLI tests, typecheck and the 33-page documentation build passed. All eight platform binaries built with embedded WASM checks; the native binary reports 0.20.0 with dependencies detached. A fresh isolated registry installation passed the installed binary hash, version and capability-help checks. Public native latest and npm latest/next resolve to 0.20.0. [Release and manifest](https://github.com/dreamlake-ai/dreamlake-cli/releases/tag/v0.20.0).

## 0.19.1 — 2026-09-14

**Published to native downloads.** All eight platform binaries passed public
checksum and size verification. At this historical release checkpoint native `latest` was 0.19.1. npm accepted the
packages, but macOS arm64 was still processing, so npm `latest` remained
at 0.19.0. Version 0.20.0 above is now published and verified on both channels.

- Task commands accept [session scope defaults](cli-tasks.md#set-scope-once-per-session).
- CLI docs link to the DreamLake and Lakeshore documentation tabs.

## Password APIs — release status reconciliation

CLI tag 0.19.1 includes password verification and reservation source. Python 0.16.0 is published to PyPI with matching public artifact hashes and a fresh registry version/API check; matching hosted password acceptance is still required. The old CLI 0.19.0 candidate in [PR #66](https://github.com/dreamlake-ai/dreamlake-cli/pull/66) is superseded and must not be republished.

`vault password-rotation reserve|show|read|start|cancel|confirm` has paired Python methods. Private metadata inputs and strict response validation keep ordinary operation output free of passwords; selected recovery reads are explicit. Real HTTP/native Mongo cross-client target/jump metadata flows passed. Requires backend #370; remote mutation and rollback resolution remain unfinished. [Guide](cli-vault-passwords.md#password-reservation-and-recovery).

### Password-only verification

`vault verify-password` and Python `verify_host_password` verify one saved password with isolated SSH and private askpass IPC. Candidate native/npm/Python real target/jump password success/denial checks passed with independent cleanup. Password rotation and fresh installed-client/hosted enrollment/KMS acceptance remain separate. [Guide](cli-vault-passwords.md).

## 0.18.0 — 2026-09-13

Adds `vault rotate-key` preparation, pinned API requests, isolated SSH transport and recoverable phase journals. Candidate CLI/Python target and jump rotation passed real SSH acceptance with independent cleanup. CLI 0.18.0 is published to npm and native downloads, paired with Python 0.15.0. Published CLI 0.18.0/Python 0.15.0 hosted staging acceptance passed four target/jump rotations and committed-response-loss recovery, followed by verified owned cleanup ([examples #34](https://github.com/dreamlake-ai/lakeshore-examples/pull/34)). Production acceptance remains separate. The frozen release excludes the password-only verification changes above. [Development evidence](https://cli.dreamlake.ai/dev/plans/host-key-rotation).

Quoted target and jump SSH arguments beginning with `-p` are preserved rather than interpreted as the vault prefix.

## 0.17.0 — 2026-09-13

**Published to npm and native downloads.** Paired Python 0.14.0 is published. All eight public native artifacts and all nine public npm tarballs match the frozen reviewed release. A fresh registry installation with scripts disabled reports 0.17.0.

- Personal owners can inspect trusted prefix KMS policies, preview retained records,
  activate empty prefixes, and explicitly start/resume populated-prefix migrations.
  Immutable request IDs recover uncertain outcomes; explicit prefixes are checked
  before resuming. The SDK never prompts or advances migration in the background.
- Conditional host-binding replacement and owner-only operation recovery retain
  both credential identities until explicit cleanup. This metadata API does not
  install or revoke remote SSH keys; remote rotation candidates are excluded.

Migration requires backend [#359](https://github.com/dreamlake-ai/dreamlake-workspace/pull/359).
The operator migration flag defaults to false and must remain disabled until all
writers enforce policy epochs. Installing this package does not enable migration,
configure customer grants, or prove hosted acceptance. [Paired KMS guide](cli-vault-kms.md).

## 0.16.0 — 2026-09-13

**Published to npm and native downloads.** Paired Python release: 0.13.0. The matching
backend is required; package validation does not establish hosted deployment.

- HOTP import defaults inactive. Explicit counter ownership, encrypted atomic
  issuance and a private immutable request file support safe retries; source pass
  registrations are never modified. See [Vault operations](cli-vault-operations.md).
- Metadata listing follows bounded pages; explicit `--limit`/`--cursor` supports
  one-page consumers. Retired inclusion remains owner-only.
- The npm launcher preserves explicitly selected target/jump password descriptors
  (private files/real pipes, maximum descriptor 1024), including its permission
  repair retry, while closing unrelated descriptor gaps.
- `vault unbind` releases an exact personal retention reference while preserving
  active secrets and making no claim of remote SSH revocation.

Source: [HOTP #50](https://github.com/dreamlake-ai/dreamlake-cli/pull/50),
[pagination #52](https://github.com/dreamlake-ai/dreamlake-cli/pull/52), and
[unbind #49](https://github.com/dreamlake-ai/dreamlake-cli/pull/49), plus
[descriptor fix #53](https://github.com/dreamlake-ai/dreamlake-cli/pull/53).
A separately copied candidate launcher was verified against published native 0.15
and staging, with target/jump saving and cleanup. That is not publication evidence
for this 0.16 package. All eight published native artifacts match the reviewed manifest;
a fresh npm installation reports 0.16.0.

## 0.15.0 — 2026-09-13

Selected post-enrollment SSH password/private-key saving and account-owned host
bindings are included. Target and jump credentials are selected separately;
interactive saving defaults to N, quiet grants no consent, and automation uses
explicit selections and protected descriptors. Enrollment success survives a
saving failure; uncertain writes and saved-but-unbound entries retain recovery
metadata. [CLI/Python examples](https://cli.dreamlake.ai/host-enrollment#save-selected-credentials-after-enrollment).

Paired Python release: 0.12.0. Source implementation is merged in
[CLI #47](https://github.com/dreamlake-ai/dreamlake-cli/pull/47),
[Python #34](https://github.com/fortyfive-labs/dreamlake/pull/34), and
[backend #336](https://github.com/dreamlake-ai/dreamlake-workspace/pull/336).
CLI publication is verified on npm and native downloads; all platform binaries match the release manifest and latest points to 0.15.0. Python 0.12.0 is published on PyPI/GitHub. Hosted acceptance remains pending. Earlier lab-cluster checks used a
synthetic source snapshot, not these release artifacts. See the [Vault Dev Note](https://docs.dreamlake.ai/dev/notes/vault-runtime/).

## Unreleased — populated-prefix KMS migration

`vault kms migrate`, bounded `resume`, and shared `status` have paired Python methods. Preview includes retained entry/write/HOTP receipt counts. Metadata output strips ciphertext/KMS identifiers and uncertainty retains the original operation ID. Source candidate only; package and hosted verification are pending.

Password reservation candidates also acknowledge retained-record schema 2 on KMS migration start/resume and preserve separate password-snapshot/total counts in metadata. Compatible backend deployment must precede these commands. Source validation: target/jump cross-client reservation and snapshot reads over real loopback HTTP/Mongo; published CLI 0.17/Python 0.14–0.15 are safely gated, new clients advance the same migration. No remote password changes are included.

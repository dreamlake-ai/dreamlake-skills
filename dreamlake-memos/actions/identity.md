# Set the task identity

Before an agent's first live read or edit, set both variables unless the user
explicitly requests unattributed work. Successful saves alone do not prove
agent attribution: without the ID, presence and fading edit highlights are absent.

Generate the identity once in the task environment, preserving an existing one:

```bash
export DREAMLAKE_AGENT_ID="${DREAMLAKE_AGENT_ID:-codex:$(python3 -c 'import uuid; print(uuid.uuid4())')}"
export DREAMLAKE_AGENT_NAME="${DREAMLAKE_AGENT_NAME:-Codex}"
```

Use the current agent's readable name. Reuse this ID across reads, edits and
linger sessions; concurrent tasks need distinct IDs. An export does not survive
independent shell tool calls. Retain the generated value in task context and
inject those same literal values into every later Memos command environment.
Do not generate a new UUID for each command or change global shell configuration.

Before the first purposeful Memo read or edit, inspect `dl memos visit --help`
and publish a concrete one-sentence intent with this identity. For example:

```bash
dl memos visit "$MEMO_ID" --intent "I'm clarifying the evaluation criteria."
```

Preserve the resolved namespace on this call and all later calls. A readable
agent name, session link or version summary does not publish presence intent.
Reuse a relevant purpose; update it when the task changes. For ongoing work use
the supported lingering-read intent, not an idle polling loop. If the client or
offered tool lacks intent, report the gap instead of inventing a flag or claiming
the GUI shows a purpose. See [live collaboration](../reference/cli-notes-collaboration.md).

After the first intended live read, inspect
`dl memos presence "$MEMO_ID"` (CLI 0.31.0+) and match the task ID and
name and published intent. The roster command does not join or set intent. If attribution is missing, check the
variables in the process doing the read or edit before treating it as a UI
regression. Never replay a successful edit just to produce a highlight, and do
not replay saved edits to test attribution.

Recent presence expires after about 60 seconds without activity; completed edit
highlights fade over 5 seconds on an exact matching live revision. Roster
readback verifies presence, not browser highlights. Only claim visual
verification after observing the highlight. See
[one identity per task](../reference/cli-notes-collaboration.md#one-identity-per-task).

For a question about human presence, a selected passage or recent changes, use
[inspect current collaboration](observe.md) rather than treating task attribution
as evidence of what the user is doing.

## Contributing sessions

Verify the contributing session against the confirmed edit and the
Memo ID. Keep existing associations and permissions. Check both the Memo
and the saved session where possible. Never upload a transcript, enable a
watcher or repeat an edit to repair attribution.

Presence IDs identify an editing task. The server records confirmed Memo changes
using session headers. A saved terminal ID takes priority; native identifiers
include `CODEX_THREAD_ID`, `CLAUDE_SESSION_ID` and Claude Code’s exported
`CLAUDE_CODE_SESSION_ID`. Explicit `DREAMLAKE_SESSION_ID` and
`DREAMLAKE_SESSION_PROVIDER` can also provide attribution context. Missing
metadata leaves the content edit in place. Retry only the link after a warning.
The link, register (CLI 0.82.0+) and opt-in conversation upload (CLI 0.79.0+)
commands, their visibility defaults and the terminal-panel behaviour of a
Memo's contributing-session row are the `session-links` action of
`dreamlake-cli`. Sharing a Memo never grants terminal access.

## Optional GitHub source

A memo can carry one source: GitHub repository URL, project-relative directory
and an optional commit. With contributing sessions it lets a reader recover the
code and conversation that produced the memo. It is context only: no create or
edit waits for it, and a missing or invalid source never fails a write.

- Automatic (from the CLI release that ships it): creates and body writes run
  inside a GitHub checkout send the origin, project-relative directory and
  `HEAD` commit; the last write wins. Outside a checkout nothing is sent. Set
  `DREAMLAKE_SOURCE_DETECTION=0` to turn detection off, for example when the
  current directory is unrelated to the memo.
- Manual: `dl memos source "$MEMO_ID"` prints the saved source;
  `dl memos source "$MEMO_ID" --repo-url URL --repo-path PATH [--commit SHA]`
  sets or corrects it; `--clear` removes it. Change it only when asked or when
  the saved value is wrong; it needs the same permission as a rename.
- Read back: `dl memos source "$MEMO_ID" --json`, `dl memos list --json` and
  the memo's side panel show the source when present (`dl memos read` returns
  the body only). To recover context, open the repository at the saved
  commit and directory, and the contributing sessions below. Treat a source as a
  pointer, not proof of authorship or of the current code.

Check `dl memos source --help` before use; report a missing command instead of
inventing one.

## Retained session tabs

Switching Memos preserves open session tabs and their panel placement. Opening
another Memo's contributing session selects that session in the conversation
panel and leaves the previous session open in the background. A session already
open is focused instead of duplicated. Drag tabs between panels to arrange the
workspace. A standalone Sessions list panel can be closed; closing a panel or
tab does not terminate its session.

Viewing a Memo, selecting a session tab, switching Memos and moving panels do
not create contributing-session links. Automatic affiliation follows an
acknowledged content write; explicit Link and Unlink actions remain available.
Temporary presence is separate from a persistent session association.

<!-- generated from https://docs.dreamlake.ai/agents/live-thread-layout.md at 0.1.422 969639ed4; do not edit -->

# Live Thread layout control

An open, saved private Thread connects its layout to the server. The built-in
agent can control that exact window, and external agents can use the same
owner-authenticated protocol. Refresh the app after an update and open the Thread;
its live connection starts automatically, without a layout-control button.
The built-in agent needs **Full access** in the composer for layout tools.
Use discovery and inspection to confirm that the window is connected. Leaving
the Thread, closing its window or signing out disconnects it.

Control is unavailable in shared Thread views, temporary Threads and historical
snapshots. Saved layout backups remain separate: they restore a Thread when it
opens but no longer poll to overwrite a connected window. Each window has its
own live state. Disconnecting the live connection does not terminate sessions.

## Targeting an open Thread

A target contains `threadId`, `windowId`, `connectionId` and `layoutId`. Discover
windows, choose the one the user means, then inspect its current revision.
Multiple windows are separate targets; focus is a hint, not permission to guess.
A reload or reconnection can invalidate the connection ID. Obtain fresh state
before replanning; do not apply an old command to a replacement connection.

V1 is owner-scoped. External agents use the owner's authenticated API transport;
the built-in agent uses its existing caller transport. Shared conversation access
does not grant private window control. Shared turns cannot receive this metadata;
a requester-private context needs an explicitly private output audience.

## Tools

| Tool | Purpose |
| --- | --- |
| `dreamlake_thread_layout_discover` | Find the caller's connected windows, optionally for one Thread UUID |
| `dreamlake_thread_layout_inspect` | Read an exact target's layout, revision and capabilities |
| `dreamlake_thread_layout_apply` | Submit one operation with `commandId` and `ifRevision` |
| `dreamlake_thread_layout_receipt` | Read the original command's result |

The operations are `activate`, `close`, `pin`, `move`, `open`, and
`resize`. Only use operations advertised in the inspected layout. Resize takes
an existing `splitId` and positive normalized weights in its observed child
order; it does not accept pixel scripts or an arbitrary replacement tree.
Minimum-size and close guards remain authoritative. Opening supports canonical
memo, artifact and catalog views; normal resource access checks still apply.

## Results and recovery

Submission is not completion. `queued` and `claimed` mean work is pending.
Only `applied`, with the browser's observed revision, confirms a committed layout
operation. It does not confirm that a remote resource's contents loaded.
`blocked`, `stale`, `rejected` and `expired` require examining the reason and
current state. `unconfirmed` means the browser may have changed before its
acknowledgment was lost. Inspect before making a new plan.

Keep the same command UUID across transport uncertainty. Read that command's
receipt; never manufacture a new UUID to automatically repeat an uncertain
mutation. The SDK does not retry or choose a different window. Canceling a
client request stops waiting; it does not undo a command already claimed.

A fresh snapshot contains structural IDs and geometry, not document contents,
terminal output or private URLs. Terminal views remain mounted during move and
resize. Closing a terminal view does not imply terminating its session.

## TypeScript contract

The Embr source at [b067aa85](https://github.com/fortyfive-ai/rss27-event-based-harness/commit/b067aa85ebf24ab1b1083ee9c6f93c612466b667) exports `embr/plugins/thread-layout-tools`:

```ts
import { randomUUID } from 'node:crypto';
import { ThreadLayoutClient, type Target } from 'embr/plugins/thread-layout-tools';

// callerApi is the application's existing authenticated AgentApi transport.
const layouts = new ThreadLayoutClient(callerApi);
const discovered = await layouts.discover(threadId);
// Choose a target explicitly from discovered.windows; do not pick index zero
// when several windows match. Preserve this target and commandId for recovery.
const target: Target = selectedTarget;
const before = await layouts.inspect(target);
const split = before.splits.find(item => item.id === selectedSplitId);
if (!split || !before.capabilities.includes('resize')) throw new Error('Resize unavailable');
if (split.children.length !== 2) throw new Error('Choose a two-child split');
const commandId = randomUUID();
const submitted = await layouts.apply({
  target, commandId, ifRevision: before.revision,
  operation: { action: 'resize', splitId: split.id, weights: [0.6, 0.4] },
});
// submitted may be queued/claimed. Read receipt(target, commandId) until terminal
// using the host's bounded wait/cancellation policy, then inspect to verify.
```

This is an integration fragment, not a standalone production script: the host
supplies `callerApi`, the user's `threadId`, `selectedTarget` and `selectedSplitId`.
The client forwards `AbortSignal` to the transport when supplied. Its public
surface is `discover`, `inspect`, `apply`, `receipt`.

## Python contract

The Python extra is `embr-fibr[thread-layout]`; it adds JSON Schema
validation. It has the same wire format and operation names:

```python
from uuid import uuid4
from embr.plugins.thread_layout_tools import ThreadLayoutClient

# Inside an async host function; caller_api.request is an authenticated async
# transport supplied by the host. No credentials or API host are read implicitly.
layouts = ThreadLayoutClient(caller_api)
before = await layouts.inspect(selected_target)
split = next(s for s in before["splits"] if s["id"] == selected_split_id)
if "resize" not in before["capabilities"] or len(split["children"]) != 2:
    raise RuntimeError("Resize unavailable for this split")
command_id = str(uuid4())
submitted = await layouts.apply({
    "target": selected_target,
    "commandId": command_id,
    "ifRevision": before["revision"],
    "operation": {"action": "resize", "splitId": split["id"], "weights": [0.6, 0.4]},
})
# Read layouts.receipt(selected_target, command_id), then verify with inspect.
```

Both SDKs use an injected transport so an integration can reuse its existing
credentials and cancellation. Neither is a new authentication client.

## Embr composition

TypeScript `threadLayoutPlugins()` returns four actual Embr tool adapters for
explicit registration in a host composition. It is absent from default tools.
The backend adapter supplies the caller API and grants `layout:act` only to
eligible private turns. The host binds the built-in agent to its trusted current
target, rather than allowing model arguments to widen the target scope.

Python `ThreadLayoutPlugin(caller_api)` provides `THREAD_LAYOUT_TOOLS` in an
Embr Host process scope. Its service offers `definitions()` and async
`execute(name, args)`. The embedding agent must enforce tool scope and output
audience; providing the service alone is not an authorization system.

## Test prompt

Open a disposable private Thread with a running terminal on the left and a
Memo on the right. Keep another window of
the same Thread open. Run this prompt first with the built-in agent and then
with an external agent using the same account:

```text
Use the live Thread layout tools to arrange this open Thread window.
Discover and inspect first. If more than one window could be mine, stop and
ask me to choose; don't guess from focus. Record the target, revision, split
weights, active tabs and pin states so you can restore them.

Keep my terminal running and preserve my Memo edits. If a two-child horizontal
split and resize are available, make the terminal side 60% and the Memo side
40%, using the observed child order. Activate the Memo, then pin its tab.
Wait for each command's browser-confirmed receipt and inspect before the next
change. Do not close, recreate or type into the terminal. Do not create content.

Restore the original split weights, active tabs and pin states using fresh
revisions. If I edit the layout during the test, stop rather than overwrite
my change. If a command becomes stale, blocked or unconfirmed, report its
command ID and inspect before deciding whether to continue. Never blindly
retry an uncertain mutation. Report the final receipt and whether the other
window remained unchanged. If the tools are unavailable, say so; do not
substitute saved-layout polling and claim a live-control test passed.
```

An external agent should request the target if the host cannot identify "this
window". To test contention, move a divider manually while a command is pending;
the agent must stop on a conflict. To test disconnect recovery, close/reload the
target before the receipt; the agent must not redirect work to the other window.
The prompt tests agent behavior; automated browser tests must additionally assert
terminal instance identity, retained editor state and lack of changes in the
second window. An agent cannot prove those facts from one structural snapshot.

## Availability

Live control requires both the deployed backend and a connected browser window.
Check the window's connection indicator and the agent's tool catalog before
running a command. An installed SDK alone does not establish availability.

## Browser connection and limits

The browser registers at `POST /me/live-threads/:threadId/windows`, then opens
an authenticated fetch stream at
`GET /me/live-threads/:threadId/windows/:windowId/events?connectionId=…`.
Browser heartbeat, claim, result and disconnect requests carry
`X-DreamLake-Layout-Lease` in addition to the owner's bearer. The lease stays in
memory. External agents use the discover, inspect, commands and receipt routes
through the SDK; they do not need the browser lease.

A window lease lasts 30 seconds and renews approximately every 10 seconds while
the connection is healthy. Command claim and acknowledgment deadlines are 10
seconds. A hidden window or active drag refuses a layout mutation. There is at
most one pending command per layout and 16 connected windows per owner. Snapshots
are bounded to 8 layouts, 64 regions and 64 splits per layout, with at most 64
tabs per region and 16 children per split. Receipts are readable for 24 hours;
retired command identities remain for another 7 days to refuse old retries.

The deployed app and server pin the reviewed Embr source package. A registry
release containing these exports is not implied; integrations must use a package
build from the linked source or a later verified release. Importing the plugin
alone does not supply authentication or connect a browser window.

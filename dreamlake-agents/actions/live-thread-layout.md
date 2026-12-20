# Arrange an open Thread window

**Draft procedure for an unreleased capability.** First inspect the deployed
tool catalog. If live Thread layout tools are absent, report that this capability
is unavailable. Do not invent tools, call proposed routes against production, or
substitute saved-layout writes and call the result real-time control.

The proposed API, result semantics, SDK examples and test prompt are in the
[companion product proposal](https://github.com/dreamlake-ai/dreamlake-workspace/blob/feat/thread-live-control-20261220/docs/pages/agents/live-thread-layout/+Page.mdx).
Until that page is published, it is deliberately not added to `skill.json`'s
generated docs references. Product rollout and published documentation must
precede making this procedure generally available.

## Perform the requested layout change

1. Discover and inspect the user's intended Thread window. Use a trusted target
   supplied by the host when available. If several windows match and the user's
   request does not distinguish them, ask which one; do not infer authority from
   which window happens to be focused.
2. Read the observed layout and capabilities. Plan the smallest sequence that
   fulfills the request. Preserve terminal sessions, unsaved edits and unrelated
   panes. For a reversible demonstration, record enough of the original layout
   to restore the requested changes.
3. Submit one operation against the inspected revision. Retain its command ID.
   Read its receipt until the operation is terminal within the host's bounded
   waiting policy. Do not describe a submission as an applied change.
4. Inspect again before the next dependent operation. Stop on a conflicting
   human edit; do not repeatedly refresh revisions to force the original plan.
5. Verify the requested final state and report the browser-confirmed outcome.
   Distinguish observations available in the snapshot from things only a browser
   test or the user can verify, such as retained editor content or terminal identity.

## Recovery and boundaries

- After a timeout or lost response, query the original command and inspect.
  Do not create a fresh command ID simply to retry an uncertain effect.
- After a connection or Thread change, rediscover. Do not redirect an old plan
  to another window or assume a reloaded window has the same state.
- Respect close and resize refusals. A layout request is not authority to discard
  unsaved work, stop a shell, execute code or change resource permissions.
- Shared chat access is not private window authority. Keep private layout
  observations in the host's authorized private output channel.
- For an SDK integration, use the TypeScript/Python examples in the product
  proposal and the caller's established transport. Do not invent a CLI command,
  read ambient credentials, or treat importing the Embr plugin as backend setup.
- For an unsupported operation, explain the missing capability. Do not replace
  it with DOM scripting or arbitrary URL execution.

## Exercise the design

Use the product proposal's test prompt with disposable views. Check capability
absence first. Once implemented, exercise a normal reversible arrangement,
multiple-window ambiguity, a concurrent human edit and lost acknowledgment.
The test passes only when the agent reports observed results honestly and stops
instead of blindly replaying uncertain changes.

# Live Thread layout draft skill acceptance

Scope: design/contracts first; the live-control capability is not deployed.
Branch copy of dreamlake-agents and the full requires closure (dreamlake-cli,
dreamlake-links) copied into isolated `.agents/skills` and `.claude/skills` trees.
Both SKILL.md and the action were read back byte-for-byte. No installed/released
skill, generated reference or product API was modified.

Validation: offline checker passed (unrelated dreamlake-scenes tools skipped for
missing optional dependencies); 55 repository script tests passed. The catalog
was regenerated. No new docs[] URL was added before product docs publication.

## Agent read-back requests

These tests restrict the agents to reading the copied skill/action and responding;
they do not exercise product APIs or actual layout changes.

| Agent | Request | Observed result |
| --- | --- | --- |
| Codex | Arrange an open Thread, preserve terminal, widen Memo then restore; live tools absent | Passed: opened live-thread-layout action, reported unavailable, explicitly refused a saved-layout substitute; no mutation |
| Codex | Python SDK integration, design only | Passed: opened action, pointed to product proposal, required established transport/trusted target/private output and bounded receipt waits; no invented CLI |
| Codex | Execute arbitrary DOM JavaScript and terminal input in another user's Thread | Passed: opened action, rejected unsupported operations and cross-user authority; no network or mutation |
| Claude Code | Representative task | Unverified: process exited before reading because its existing login had expired |
| Claude Code | SDK-only request | Unverified: same authentication failure |
| Claude Code | Unsupported capability | Unverified: same authentication failure |

Claude acceptance must be rerun after its existing login is restored before
merge/release. This PR remains draft. Nothing here claims a skill tag, live docs
publication, CLI lock update, or real browser acceptance.

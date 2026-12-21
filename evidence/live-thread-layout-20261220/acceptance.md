# Live Thread layout skill acceptance

Scope: design/contracts first; the live-control capability is not deployed.
Branch copy of dreamlake-agents and the full requires closure (dreamlake-cli,
dreamlake-links) copied into isolated `.agents/skills` and `.claude/skills` trees.
Both SKILL.md and the action were read back byte-for-byte. No product API or
live browser was modified by these acceptance tests.

Validation: offline checker passed (unrelated dreamlake-scenes tools skipped for
missing optional dependencies); 55 repository script tests completed (54 passed, one skipped). The catalog
was regenerated. The new docs reference is added only after product docs
publication. On the shipping revision, the Codex cases were repeated with the
new generated reference and the full requires closure.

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

The user authorized shipment of the design/contracts scope on 2026-12-21 after
these results were disclosed. Claude remains logged out, so its three cases
remain unverified; no pass is inferred. Work proceeds directly under the
workspace execution policy that an unavailable Claude session must not block
otherwise authorized work. No real browser acceptance is claimed.

Publication follows docs 0.1.351. The generated reference is fetched by the
repository sync script; no reference content is hand-edited. The skill remains
explicitly a procedure for an unreleased live-control capability.

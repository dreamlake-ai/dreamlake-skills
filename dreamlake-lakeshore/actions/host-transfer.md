# Transfer an enrolled Computer to another account

1. Check the active deployment and login, then inspect `dl hosts transfer --help`.
   If the command is absent, check the released CLI version before proceeding.
   For a TypeScript SDK request use the documented Host transfer preview and
   confirmation operations. Verify that the installed SDK and server support them.
2. As the current owner, resolve the full Computer name to exactly one Host ID.
   Record its owner, namespace, enrollment IDs, machine IDs and Unix users.
3. Preview the transfer to the recipient's personal namespace slug. Keep the Host in its current group unless a move was requested. Verify the
   archive namespace independently against the recipient.
   Check both owners, every enrollment and the recipient's permission on each
   execution connection. A connection grant to the Host is a separate permission.
4. Apply the exact reviewed plan after all blockers are resolved. Reuse the
   reviewed inputs and request ID after an uncertain response. Preserve the
   host and enrollment identities when reconciling. Report a permission refusal
   without substituting another connection or altering access.
5. As the recipient, read back the same Host ID and enrollment identities and
   confirm Nymph has acknowledged the new configuration revision. When live
   discovery verification is requested, create a fresh native session on the
   enrolled machine and record its native ID. Query the expected namespace with
   the recipient's login, mine scope and the exact machine ID. Match the native
   ID and namespace slug. Report the preflight, commit, acknowledgement and
   discovery results separately, and redact private identifiers.

See the [CLI host guide](../reference/cli-host-enrollment.md) and the
[product host guide](../reference/docs-lakeshore-hosts-enroll.md).

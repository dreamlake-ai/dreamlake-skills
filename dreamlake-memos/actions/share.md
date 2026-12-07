# Share a memo

```bash
MEMO="release-plan"                          # id or slug from dl memos list
dl memos share --help                        # confirm invite, access-expires, rotate and --expires exist
dl memos share get "$MEMO"                   # current link, role and end date
dl memos share access "$MEMO"                # who has access, and from where

# Specific people: one invitation per address.
dl memos share invite "$MEMO" alex@example.com --role read
# The same, but their access ends after 30 days (or an ISO date).
dl memos share invite "$MEMO" sam@example.com --role read --access-expires 30d
dl memos share invitations "$MEMO"

# A group, for a limited time: a signed-in link with an end date.
dl memos share create "$MEMO" --role read --expires 3d
dl memos share get "$MEMO"
```

Run the mutating steps only when the user asked to grant, change or withdraw
access, and read back with `share get` or `share access` afterwards.

`invite`, `invitations`, `withdraw`, `role`, `rotate` and `--expires` need CLI
0.166.0 or later; `invite --access-expires` and `access-expires` need 0.169.0.
If `--help` does not list them, the installed CLI predates them: tell the user, offer to update it through the `setup` action of
`dreamlake-cli`, and stop. Do not substitute a plain share
link when they asked for specific people, because a link can be forwarded.

## Choose invitation or link

- The user names specific people or addresses: invite each one. If they also
  say "for a month", "until March" or similar, add `--access-expires`; without
  it, invited access has no end date.
- The user wants one link for a group, or "for a few days": a link with an end
  date. Tell them anyone signed in who holds it can join until then.
- Anonymous reading is visibility, not sharing:
  [visibility](../reference/cli-notes-sharing.md#sharing-and-visibility).

What each option does, its flags, defaults and limits:
[invitations and their access end](../reference/cli-notes-sharing.md#invite-people-by-email) and
[link end date and reset](../reference/cli-notes-sharing.md#link-end-date-and-reset).

## Hand over the invitation link

`invite` prints the link to pass on. Give it to the user, or send it through a
channel they asked you to use, to that person alone. Never post invitation or
share links in public places or shared logs. If the recipient reports that
the invitation is for a different address, they need to sign in with the
invited one; a new invitation for the same address does not help.

## Change or end access

```bash
USER_ID="user-id"              # from: dl memos share access "$MEMO"
INVITATION_ID="invitation-id"  # from: dl memos share invitations "$MEMO"
dl memos share role "$MEMO" "$USER_ID" write          # an invited person's role
dl memos share access-expires "$MEMO" "$USER_ID" 2027-03-31  # extend or shorten it
dl memos share access-expires "$MEMO" "$USER_ID" never       # no end date
dl memos share remove "$MEMO" "$USER_ID"              # one person
dl memos share withdraw "$MEMO" "$INVITATION_ID"      # an invitation not yet accepted
dl memos share rotate "$MEMO" --remove-link-accepted  # a leaked link
dl memos share revoke "$MEMO"                         # turn the link off
```

`share access` shows each invited person's `INVITE ENDS`. When it has passed,
they keep any access they have through the link and otherwise see "your access
to this memo has expired"; extend it with `access-expires` rather than sending
a new invitation. A plain date means the start of that day in UTC, so access
"through March 31" is `2027-04-01`; say which you used. Never guess an ID; read it from the listing first. Which people each command
affects, and what happens to an editing session already open, is in the
reference: [removing people and revoking](../reference/cli-notes-sharing.md#sharing-and-visibility)
and [manage existing share links](../reference/docs-notes-sharing.md#manage-existing-share-links).
Check it before telling the user someone has lost access.

Only the namespace owner or an eligible creator manages sharing; a 403 is not
fixed by retrying. Project grants are separate and managed through the
`projects` action of `dreamlake-cli`.

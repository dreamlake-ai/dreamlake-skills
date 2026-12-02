# Share a memo

```bash
MEMO="release-plan"                          # id or slug from dl memos list
dl memos share get "$MEMO"                   # inspect: link, role, end date
dl memos share access "$MEMO"                # who has access, and from where

# One person: an invitation only their verified email can accept.
dl memos share invite "$MEMO" alex@example.com --role read --days 7
dl memos share invitations "$MEMO"

# Several people: a signed-in link with an end date.
dl memos share create "$MEMO" --role read --expires 3d
dl memos share get "$MEMO"
```

Check `dl memos share --help` first: `invite`, `invitations`, `withdraw`,
`role`, `rotate` and `create --expires` need a recent CLI and server. Run the
mutating steps only when the user asked to grant, change or withdraw access,
and read back with `share get` or `share access` afterwards. These commands
change metadata only, never content.

## Choose invitation or link

- The user names specific people or addresses: invite each one. A forwarded
  invitation link admits no one else.
- The user wants one link for a group, or "for a few days": create a link
  with `--expires`. Anyone signed in who holds it can join until it ends, so
  it can be forwarded; say so when the audience matters.
- Anonymous reading is visibility, not sharing; see
  [visibility](../reference/cli-notes-sharing.md#sharing-and-visibility).

Flags, defaults and limits:
[invitations](../reference/cli-notes-sharing.md#invite-people-by-email) and
[link end date and reset](../reference/cli-notes-sharing.md#link-end-date-and-reset).

## DreamLake sends no email

`invite` prints the invitation link. Give it to the user to send, or send it
only through a channel the user asked you to use, to that person alone. Never
post invitation or share links in public places or shared logs. The recipient
opens it, signs in with the invited address, and accepts. When they report
"sent to a different address", they are signed in with another account or the
address is not verified; the fix is on their side, not a new link. Re-inviting
the same address keeps the same link and updates its role and end date.

## Change or end access

```bash
dl memos share role "$MEMO" "$USER_ID" write          # an invited person's role
dl memos share remove "$MEMO" "$USER_ID"              # one person, invited or via link
dl memos share withdraw "$MEMO" "$INVITATION_ID"      # an invitation not yet accepted
dl memos share rotate "$MEMO" --remove-link-accepted  # a leaked link
dl memos share revoke "$MEMO"                         # turn the link off
```

- A removed person stays out even with the link; a new invitation lets them back.
- Link changes (off, expired, rotated, `--revoke-accepted`) never touch invited
  people. To end an invited person's access, `remove` them.
- An expired link is restored, with the same token and the same people, by
  `share create --expires <later>`; use `rotate` when the link itself must die.
- None of these ends an editing session already open; tell the user when
  removing an editor matters right now. Read the
  [behavior](../reference/docs-notes-sharing.md#manage-existing-share-links)
  before promising more.

Only the namespace owner or an eligible creator manages sharing; a 403 is not
fixed by retrying. Project grants are separate and managed through the
`projects` action of `dreamlake-cli`.

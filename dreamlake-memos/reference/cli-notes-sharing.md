<!-- generated from https://cli.dreamlake.ai/notes/sharing.md at 0.202.11 5fe3a646; do not edit -->

# Sharing and visibility

Available in CLI 0.32.4 and later; check `dl memos share --help` for installed support.

Requires an authenticated login, an existing resource, and permission to
manage its sharing. Run these mutation steps only when the user has asked
to grant or revoke access. These commands change
metadata only; they do not upload content or create a new version.

```bash cli-help="memos share"
# Find the release plan and inspect its source and current sharing.
dl memos search "release plan"
MEMO="release-plan" # Replace with the id or slug from search.
dl memos read "$MEMO"
dl memos share get "$MEMO"

# Give signed-in recipients read access, then verify the returned link.
dl memos share create "$MEMO" --role read
dl memos share get "$MEMO"

# When link access is no longer needed, revoke it and verify.
dl memos share revoke "$MEMO"
dl memos share get "$MEMO"
```

`get` never enables sharing. It reports the resource URL, visibility, and
existing share URL. For Private memos, a resource URL alone does not grant access. `--json` provides
structured link metadata; `shareStatus: unavailable` means the server did not
expose the token to this caller, not that sharing is disabled.

```bash cli-help="memos visibility"
MEMO="release-plan" # Your existing memo id or slug.
dl memos visibility "$MEMO" unlisted
dl memos visibility "$MEMO" public
dl memos visibility "$MEMO" private
```

`unlisted` permits anonymous reading through the direct URL but hides the Memo
from public profiles, catalogs and discovery. Owners and existing collaborators
can still find it. `public` is discoverable; `private` requires existing access.
Create an Unlisted memo with `dl memos create "Review" --visibility unlisted`.
The legacy `--public` flag still creates publicly listed memos and cannot be
combined with a conflicting `--visibility`.

The TypeScript API supports
`api.memos(namespace).create({name: "Review", visibility: "unlisted"})` and
`api.memos(namespace).share(memoId).visibility("unlisted")`;
the legacy `api.notes` alias has the same support.

Visibility and sharing are independent. Making a resource private does not
revoke links or accepted access. Revoking a link does not make a public resource
private. Use `--namespace <slug>` for another namespace.

Only the namespace owner or an eligible Memo creator may manage sharing.
`create --role write` enables editing; the default is `read`. Updating the role
reuses the token and changes the role evaluated on subsequent requests for
everyone admitted through the link. Memo IDs resolve their owning namespace automatically.

```bash cli-help="memos share revoke"
MEMO="release-plan" # Your existing memo id or slug.
dl memos share revoke "$MEMO" --revoke-accepted
```

Ordinary revocation clears the link and blocks subsequent link-derived access,
including for prior recipients. Their acceptance records remain: enabling
sharing again restores access under the current link role. `--revoke-accepted`
also deletes those records, so recipients must accept a valid link again.
People invited by email keep access either way. A collaborator who already has the room address may keep
editing until the room is rotated; this command does not rotate rooms.

```bash cli-help="memos share access"
MEMO="release-plan" # Your existing memo id or slug.
# List acceptance records and stored roles as a readable table.
dl memos share access "$MEMO"
```

```bash cli-help="memos share remove"
MEMO="release-plan" # Your existing memo id or slug.
USER_ID="user-id-from-access-list"
dl memos share remove "$MEMO" "$USER_ID"
```

The access list defaults to a readable table; use `--json` for a structured
integration, including `viaLink` and `inviteRole`. Link-derived access follows
the live link role and state; use `share get` to inspect them.

Removing a person ends their link-derived and invited access, and the link they
still hold no longer readmits them, even after the link is reset or extended. A
new invitation lets them back in; `share revoke --revoke-accepted` forgets the
removal. Removed people are not listed. Membership, Project grants and public
access are unaffected. A collaborator who already has the room address may keep
editing until the room is rotated.

### Link end date and reset

Requires a server with memo link expiry; check `dl memos share --help` for installed support.

```bash cli-help="memos share create"
MEMO="release-plan" # Your existing memo id or slug.
# A link that works for three days, for everyone it admits.
dl memos share create "$MEMO" --role read --expires 3d
# Extend it to two weeks, or remove the end date.
dl memos share create "$MEMO" --expires 14d
dl memos share create "$MEMO" --expires never
dl memos share get "$MEMO"
```

`--expires` takes `never`, a duration such as `3d` or `12h`, or an ISO-8601
date such as `2027-01-15` or `2027-01-15T18:00:00Z` (a time needs `Z` or an
offset), at most one calendar year away. Without it, `create` keeps the current end date, and a link
being turned on has none. When the date passes, the link admits no one and
everyone it admitted loses link-derived access. Their acceptance records
remain, so a later `--expires` restores them with the same link. `share get`
reports `Expires:`, or `Expired:` once the date has passed; `--json` adds
`shareExpiresAt` and `shareExpired`. Revoking the link clears its end date.

```bash cli-help="memos share rotate"
MEMO="release-plan" # Your existing memo id or slug.
# Replace a leaked link; people it already admitted keep access.
dl memos share rotate "$MEMO"
# Also remove everyone the old link admitted.
dl memos share rotate "$MEMO" --remove-link-accepted
# An expired link needs a new end date to be rotated.
dl memos share rotate "$MEMO" --expires 7d
```

`rotate` issues a new token and keeps the role and, unless `--expires` is given,
the end date; the old link stops admitting anyone. Removed people stay removed
and invited people keep access. It fails when sharing is off, and when the link
has expired and no new `--expires` is given.

### Invite people by email

Requires a server with memo invitations; check `dl memos share --help` for installed support.

```bash cli-help="memos share invite"
MEMO="release-plan" # Your existing memo id or slug.
# Prints the invitation link. DreamLake sends no email: send it yourself.
dl memos share invite "$MEMO" alex@example.com --role write --days 3
# Access that ends: they lose invited access 30 days from now.
dl memos share invite "$MEMO" sam@example.com --access-expires 30d
dl memos share invitations "$MEMO"
```

Each invitation is for one address, and only an account whose current, verified
email is that address can accept it, so a forwarded link does not work for
anyone else. `--days` (1-30, default 7) is how long it can be accepted.
`--access-expires` is when the access it grants ends: `never` (the default), a
duration such as `30d` or `12h`, or an ISO date, at most one year away. An
invitation cannot be accepted after its access would end, so its acceptance
window is cut to that date. Inviting an address that already has an open
invitation updates its role and both dates and keeps the same link. The recipient opens the link, signs in if needed, and
accepts.

```bash cli-help="memos share invitations"
MEMO="release-plan" # Your existing memo id or slug.
dl memos share invitations "$MEMO" --status all --json
```

`invitations` lists open invitations by default; `--status` also takes
`accepted`, `revoked`, `expired` or `all`. Only open invitations show a link.
`ACCESS ENDS` is the access end date each one carries.

```bash cli-help="memos share withdraw"
MEMO="release-plan" # Your existing memo id or slug.
INVITATION_ID="id-from-share-invitations"
dl memos share withdraw "$MEMO" "$INVITATION_ID"
```

```bash cli-help="memos share role"
MEMO="release-plan" # Your existing memo id or slug.
USER_ID="user-id-from-access-list"
dl memos share role "$MEMO" "$USER_ID" write
```

```bash cli-help="memos share access-expires"
MEMO="release-plan" # Your existing memo id or slug.
USER_ID="user-id-from-access-list"
# Extend, shorten or end it; never removes the end date.
dl memos share access-expires "$MEMO" "$USER_ID" 2027-03-31
dl memos share access-expires "$MEMO" "$USER_ID" never
```

Access from an accepted invitation does not depend on the link. Turning the link
off, letting it expire or rotating it leaves invited people in place, and so do
`--revoke-accepted` and `--remove-link-accepted`. `share access` shows each
person's `SOURCE` (`invited`, `link` or both), `INVITE ROLE` and `INVITE ENDS`
(`never`, a date, or `expired`); someone with both gets the stronger role.
`share role` changes an invited person's role, and `share access-expires` changes
when their invited access ends; both fail for anyone who was not invited. When
invited access ends, the person keeps any access through the link, and otherwise
gets "your access to this memo has expired" until a manager extends it. Removing
a person ends their invited access too.

## Public article URLs

Public and unlisted memos have a separate public URL slug. This is independent of
the internal memo slug and display name. Get or allocate it from the saved H1:

```bash cli-help="memos permalink"
dl memos permalink <memo-id> --namespace <namespace> --json
dl memos permalink <memo-id> --namespace <namespace> --slug my-article --json
```

The response contains `noteId`, `namespaceSlug`, `slug`, `href`, and `aliases`
(previous slugs). `href` is relative to the web app. An explicit slug edits the
URL and preserves every old slug as an alias. Renaming the title doesn't change
it. Slugs are unique within a namespace, including historical aliases. Automatic
allocation suffixes collisions; an explicitly requested reserved slug returns
409, so choose another. Duplicates and copies allocate fresh URLs and do not
inherit alias history. Making the memo private revokes anonymous access through
both current and historical URLs.

```typescript
const memo = dl.memos("<namespace>/<memo-id>");
const current = await memo.permalink();
const changed = await memo.permalink({ slug: "my-article" });
console.log(changed.href, changed.aliases);
// Namespace API: dl.memos.namespace("<namespace>").permalink(id, { slug: "my-article" })
```

Management uses `POST /namespaces/:namespace/notes/:id/permalink` with `{}` or
`{"slug":"my-article"}`. It requires metadata management permission and public
or unlisted visibility. Public lookup uses
`GET /namespaces/:namespace/notes/by-slug/:slug`; old aliases resolve directly to
the current URL without exposing the private management history.

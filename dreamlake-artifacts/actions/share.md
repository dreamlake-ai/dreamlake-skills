# Share and control access

```bash
dl artifact share get <id>        # inspect: URL, visibility, existing share link
dl artifact share create <id>     # mint a share link (signed-in recipients can read)
dl artifact share revoke <id>     # clear the token
dl artifact visibility <id> public|private
```

Available in CLI 0.32.4 and later; check `dl artifact share --help`
for installed support. These change metadata only — no upload, no new
version. Run the mutating steps only when the user asked to grant or revoke
access, and run `get` before and after a change to verify it. Flags,
`--json` fields and the exact recipe:
[Manage existing share links](../reference/cli-artifacts.md#manage-existing-share-links).

## External customers: latest version only

```bash
dl artifact share get <id> --json
dl artifact share latest-only <id> on
dl artifact share get <id> --json
```

For a request to share only the most recent version, check the installed CLI's
`artifact share latest-only --help`, read the
[version policy and SDK options](../reference/cli-artifacts.md#share-only-the-most-recent-version),
and inspect access before changing it. For a new link, use
`dl artifact share create <id> --latest-only`, then read back the policy
and link. Only run `latest-only <id> off` when the user wants recipient history
restored. Do not change visibility or revoke links as a substitute.

Verify with a recipient identity as well as the namespace member: open the
shared artifact and check the available version. After the next authorized
update, check the same link again. Keep test credentials and private links out of
shared logs. If the user requested SDK integration, use the documented
[TypeScript or Python setter](../reference/docs-artifacts.md#share-it) and read
back metadata with that SDK.

## One version, with or without switching

```bash
dl artifact share create <id> --version 2               # opens v2; recipients may browse versions
dl artifact share create <id> --version 2 --no-switch   # recipients see only v2, even after pushes
dl artifact share list <id>                             # the artifact link plus every locked link
dl artifact share revoke <id> --link <link-id>          # revoke one locked link
```

For "send them version N" or "they must not see other versions", ask which
of the two the user means when the request does not say, then create that
link and read it back with `share list`. Check the installed CLI's
`artifact share create --help` first; flags, defaults and version limits:
[Share one version](../reference/cli-artifacts.md#share-one-version).

- A locked link narrows only recipients it is the sole access for. On a
  public or unlisted artifact it narrows nothing; say so instead of
  presenting the link as a restriction, and change visibility only if asked.
- While **Most recent version only** is on, only `--no-switch` can share an
  earlier version. Do not turn the policy off to make a switchable link work.
- Revoke the one link the user names; plain `share revoke` disables the
  artifact's own link and is a different request.
- An older server answers that version-locked links are unsupported; report
  it rather than falling back to another link type.

Verify as for latest-only: a recipient opens the link and sees only the
expected version. The behavior is described under
[Share one version](../reference/docs-artifacts.md#share-one-version).

## Private bundles stay closed until granted

A page can list entries of private bundles. Sharing the page, by link or by making it
public, does not let readers open those bundles. Before you share, and again after:

```bash
dl artifact bundle-access list <id>                          # what the page lists, and who may read it
dl artifact bundle-access grant <id> --user <username>       # one person
dl artifact bundle-access grant <id> --team <org/team>       # one team
dl artifact bundle-access revoke <id> <grant-id>             # end one grant
```

1. Run `list`. If it shows no private bundle, there is nothing to do.
2. Tell the user which bundles stay closed, and ask who should read them. A request
   to share the page is not a request to grant its bundles.
3. Grant exactly the people or teams the user names. Prefer a team when the readers
   change, such as labelers. Use `--entry <alias>:<entry>` when they need only some.
   If `list` marks an entry `whole bundle`, tell the user first: granting it opens
   every file of that bundle.
4. Run `list` again and report each grant. Then check as one of those readers.

- Do not make a bundle public, or add someone to its namespace, to get around a
  missing grant. Offer that only if the user asks for wider access.
- The user must administer the artifact and be a member of the bundle's namespace.
  If they are not a member, name the bundle and say who must grant it.
- When the user shares one version, pass the same `--version <n>` to `list` and `grant`.
- Removing a bundle from the page does not end its grants: old versions still use them.
  Revoke grants that `list` shows as `active in other versions` if access should end.
- After a page version adds entries, grant again: old grants do not include them.
- Python (0.78.0 or newer): `client.artifacts.grant_bundle_access(namespace, id, team="org/team")`
  or `user="username"`, then `bundle_access(namespace, id)` to list and
  `revoke_bundle_access(namespace, id, grant_id)` to end a grant.
- Check `dl artifact bundle-access --help` first. An older CLI or server has no such
  command; report that instead of choosing another way to share the data.

Rules and error codes:
[Private bundles in a shared page](https://docs.dreamlake.ai/artifacts#private-bundles-in-a-shared-page).

## Visibility and sharing are independent

Artifacts are **private by default**. Check the recipient’s namespace, Project
grants and link access before describing who can open a private artifact.

- **Public** (`--visibility public` at push, `artifact visibility … public`,
  or the dashboard toggle): anyone can view, no login, plain URL.
- **Share link** (`--share` at push, `share create`, or the dashboard Share
  button on a private artifact): a URL of the form
  `https://dreamlake.ai/<namespace>/artifacts/<id>?share=<token>`. Opening
  it requires the recipient to sign in; invalid or revoked tokens grant
  nothing.
- Setting an artifact back to `private` does **not** clear an existing share
  token; revoking a link does not make a public artifact private. Omitting
  `--share` on a later push preserves the existing token — it does not revoke
  it. Use `share revoke` or the dashboard stop-sharing action to kill live
  links.
- Revocation blocks link-derived access while sharing is disabled; recorded
  recipients may regain access if sharing is enabled again. There are no
  per-user revocation endpoints or link roles.
- `shareStatus: unavailable` in `--json` means the server did not expose the
  token to this caller, not that sharing is off.

## Link cards leak before content does

Every artifact page unfurls as an Open Graph card (title, description, cover
— set in [publish](publish.md)). What the card shows follows visibility:

- **Public** — the real title, description and cover (the user's own, or the
  screenshot DreamLake generates).
- **Share link** — the same real card. **Anyone holding the `?share=` URL sees
  it, a chat tool's preview bot included**; only the content still needs a
  signed-in viewer. Warn the user before pasting a share link where the card
  itself would be the leak.
- **Private, no token** — a generic DreamLake card, indistinguishable from a
  dead link; nothing about the artifact leaks.

Platforms cache cards for days: a changed cover or a revoked link can keep
showing in messages already posted. A user's own permissions never reach a
platform's preview bot — rich previews of plain private links are not
available. Source:
[Make the link card yours](../reference/docs-artifacts.md#make-the-link-card-yours).

## Project-derived access

The Project-sharing backend and Web update are released. CLI Project
attachment commands require 0.62.0 or later; Python Project support requires
SDK 0.29.0 or later. Check installed client versions separately from server
support.

- Explicit Project READ grants read current and later attached artifacts;
  WRITE/ADMIN permit supported content updates. A public Project alone does
  not open a private artifact. Independent membership and sharing remain
  valid; detachment or revocation removes only inherited access.
- Project grants never authorize artifact sharing management, deletion or
  ownership transfer. Use the reader's own credentials at the canonical
  address, not a copied share link.
- Project-only uploads require resource-scoped temporary credentials;
  `DELEGATED_UPLOAD_UNSUPPORTED` (403) means the broker cannot safely supply
  them — never request the server's static credentials instead.
- A new Project attachment requires independent sharing-management authority
  on the artifact **and** actual Project WRITE/ADMIN; ordinary
  organization-member READ or public Project visibility is insufficient.
  Grouping an already-live attachment into a Bindr of that same Project needs
  Project write authority and resource readability, without sharing it again.
  Use the server's current `canBind` result, not a role guessed from
  membership
  ([Project choice and grouping](https://docs.dreamlake.ai/api/project-queries/)).
- Contract: [Project attachment access](../reference/docs-artifacts.md#project-attachment-access),
  [CLI project attachment commands](../reference/cli-projects.md#project-attachment-access-cli-0620)
  and the
  [owning access memos](https://docs.dreamlake.ai/dev/notes/project-resource-sharing/).

A private owned artifact can move with its Project in both stream versions if the review passes. See the `projects` action of
`dreamlake-cli`.

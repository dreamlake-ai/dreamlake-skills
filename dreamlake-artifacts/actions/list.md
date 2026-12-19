# List or find artifacts

To find a specific artifact, search instead of listing the whole catalog:

```bash
dl artifact search <text> [--namespace <slug>] [--limit <n>] [--cursor <n>]
dl artifact search <text> --scope me     # yours plus shared with you
```

It matches the title, artifact ID or a tag (not descriptions or content), one
page at a time; follow `more: --cursor <n>` only when the artifact was not on
the first page. Options: `dl artifact search --help`. An older CLI has no `artifact search`, and a server without the search route
answers 404; in either case fall back to `dl artifact list`.

To browse a namespace:

```bash
dl artifact list [--namespace <slug>]
```

Lists the artifacts in a namespace with their latest version and kind.
Authenticated members see all of a namespace's artifacts; without auth only
`public` ones are listed. Options:
[Listing, deleting, restoring](../reference/cli-artifacts.md#listing-deleting-restoring)
or `dl artifact list --help`.

## Verify the result

Confirm the requested namespace is the one listed. The command is read-only;
it does not change visibility or artifact contents. Use the ids it prints for
[share](share.md), [restore](restore.md) and
[notes-references](notes-references.md).

## In the app

`/<namespace>/artifacts` and `/<namespace>/profile?tab=artifacts` show the
same catalog, filtered by the viewer's access; see
[Browsing in the app](../reference/docs-artifacts.md#browsing-in-the-app) and
[Profiles and workspaces](../reference/docs-workspaces.md) for what signed-out
visitors, other-namespace visitors and members each see, and where the detail
header returns them.

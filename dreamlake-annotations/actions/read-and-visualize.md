# Read the catalog and visualize

## Public catalog reads

Use the namespace catalog to find public annotations. A signed-in nonmember
can also see live shares they have accepted. To inspect an unlisted annotation,
open its known detail URL. Public and unlisted annotations allow anonymous
detail and content reads.

For a private annotation, check namespace access, the recipient’s active signed-in
share or an explicit Project grant. If an unauthorized reader gets a 404, keep
the resource private. For upload requests, check write access and the scoped
credential requirements under [Project-derived access](#project-derived-access).
Use the [sharing action](sharing.md) for link or recipient changes.

## Browsing in the app

`/<namespace>/profile?tab=annotations` and `/<namespace>/annotations` share the
same catalog. Personal owners and organization members see the resources and
operations permitted to them; anonymous visitors see the public catalog. Signed-in nonmembers may also
see live shares they have accepted. Profile has an identity rail, while the
application has resource navigation for the URL's namespace.

Public details open without signing in. On a standalone detail page use the
annotation breadcrumb to navigate. Inside a Project use the in-place back control.
See [reference/docs-workspaces.md](../reference/docs-workspaces.md); the owning guide is
[reference/docs-annotations.md](../reference/docs-annotations.md).

## Visualize

Open **Annotations** and select the name. Choose **preset** for the episode
viewer or **raw tracks** to inspect the underlying tracks, including a custom
schema. You can also read the tracks through the SDK. For a local backend:

```bash
npx http-server /abs/path -p 8791 --cors
# open <app>/annotation-debug?space=http://localhost:8791/refs/main
```

## Project-derived access

The backend and Web update are released. CLI Project attachment commands require
0.62.0 or later; Python Project support requires SDK 0.29.0 or later. Check
installed versions separately from server support.

The released Project-sharing backend adds authenticated explicit Project grants to
Annotation content access: READ permits content reads; WRITE/ADMIN permit
supported uploads. Project visibility alone does not open private content.
Independent resource access remains valid after detachment or grant revocation.
Catalog/schema management, deletion and ownership remain separately authorized.
Project-only uploads require resource-scoped temporary credentials; static
custom-S3 identities or an unscoped fallback return
`DELEGATED_UPLOAD_UNSUPPORTED` (403). Do not retry a denial as namespace access.
See [reference/docs-dev-notes-project-resource-sharing.md](../reference/docs-dev-notes-project-resource-sharing.md).

For a new Project attachment, require independent resource sharing-management
authority and actual Project WRITE/ADMIN; ordinary organization-member READ or
public Project visibility is insufficient. Grouping an already-live attachment
into a Bindr of that same Project needs Project write authority and resource
readability, without sharing it again. Use the server's current `canBind` result,
not a role guessed from membership. See
[reference/docs-api-project-queries.md](../reference/docs-api-project-queries.md).

## Whole-Project transfer

Stream v2 admits private owned Annotations that pass the catalog and filing
checks. Stream v1 rejects owned Annotation mounts. Read the exact Project
review in the `projects` action of `dreamlake-cli` before confirming.

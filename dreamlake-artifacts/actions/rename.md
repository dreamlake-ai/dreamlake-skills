# Rename an artifact

Read the existing artifact catalog record and match the user's intended
namespace and identity. Determine whether they asked for a display-title edit,
a URL-slug edit, or both. Follow the product references for the
[display title](../reference/docs-artifacts.md#rename-an-artifact-title) and
[URL slug](../reference/cli-artifacts.md#rename-the-url-slug).

Check the installed client's help for the requested metadata-only edit. Use a
supported management surface or the documented SDK for an integration. Keep the
catalog snapshot observed when presenting a slug edit for review. Use the
resource discovery tools when acting through the built-in agent. Publishing
or registering a new version is a separate workflow.

Read back the record after the edit. For a slug change, check both the old and
new links under the intended access and compare the stable ID and version.
For a conflict or uncertain write, reconcile from a read before attempting
another edit. Report which field changed and which links were verified.

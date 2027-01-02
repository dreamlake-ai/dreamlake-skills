<!-- generated from https://cli.dreamlake.ai/organizations.md at 0.229.0 ca54989a; do not edit -->

# Organizations

An **organization** owns projects and groups people. Members have a role —
`OWNER` or `MEMBER`. Creating an org makes you its first OWNER and creates a
matching namespace.

## Manage organizations

```bash file="terminal"
dl org list
dl org show my-org
dl org create my-org --name "My Org" --description "..."
dl org update my-org --description "..."
dl org delete my-org          # permanently closes the organization and its projects
dl org leave my-org           # at least one owner must remain
```

An organization owner can close an organization that still contains projects. The server checks for active runs, workflows, pending Source cleanup and conflicting ownership operations. It retains tombstones and removes access. A failed Memo cleanup can require recovery before retrying.

## Members

Users are referenced by **email or name** — the CLI resolves them to a user
id (an exact email is unambiguous).

```bash file="terminal"
dl org member list   my-org
dl org member add    my-org alice@example.com --role member
dl org member role   my-org alice@example.com --role owner
dl org member remove my-org alice@example.com
```

### Remove a member

Only an org OWNER can remove a member; a team MAINTAINER manages team
membership, not organization membership. The server refuses to remove the last
OWNER. Removal ends the person's organization membership: org-wide
(workspace-member) access, any OWNER authority over the organization's
namespace, and their memberships in its teams, so Project access shared with
those teams ends too. Project grants they issued on Projects owned by the
organization are deleted.

By default their **direct personal grants** on Projects owned by the
organization are kept, as before. Add `--revoke-direct-project-grants` to delete
those grants in the same removal. Independent resource shares and public
access are not changed either way. The confirmation states which applies;
`--yes` skips it.

```bash cli-help="org member remove"
# Remove a member; their direct Project grants are kept.
dl org member remove my-org alice@example.com
# Also delete their direct personal grants on Projects owned by my-org.
dl org member remove my-org alice@example.com --revoke-direct-project-grants
```

`--revoke-direct-project-grants` needs a server that supports it. An older
server rejects the request and nobody is removed; the CLI reports this and
never retries without the option. Without the option, the CLI sends the same
request as earlier versions.

In TypeScript, the same opt-in is an optional third argument:

```typescript
await client.organizations.removeMember(orgId, userId, { revokeDirectProjectGrants: true })
```

An older server makes this throw `OrganizationMemberRemoveRevokeUnsupportedError`.

## Access rules

**CLI and TypeScript 0.214.0+, with a matching server.** Every member of an
organization may add hosts, launch machines, and change and run CI/CD. An owner
can narrow this with a rule for the whole organization, for one provider, or for
one GitHub repository. Rules apply to everybody, owners too, and to agents, API
tokens and [trusted repositories](https://cli.dreamlake.ai/cicd#trusted-repositories), which act as a person.

```bash cli-help="org rule"
dl org rule list my-org
dl org rule set my-org hosts.add --allow-team robotics
dl org rule set my-org machines.launch --provider my-org/gcp-main --deny-user alice@example.com
dl org rule set my-org cicd.run --repo my-org/sim --allow-team robotics
dl org rule remove my-org hosts.add
```

| Action | What it covers | For one |
| --- | --- | --- |
| `hosts.add` | Enroll a host; launch a machine that registers itself as a host | |
| `machines.launch` | Launch, allocate, associate a host with a provider, start, stop and reboot | `--provider` |
| `cicd.change` | GitHub connections, runner pools, DreamLake GPU, trusted repositories | `--repo` |
| `cicd.run` | Start a workflow with `dl cicd dispatch`, cancel a run, sign in from a trusted repository | `--repo` |

Connections, pools and DreamLake GPU belong to no repository: only the
organization's rule counts for them. Jobs that GitHub starts, such as on a push,
are not a person's request, and rules do not stop them.

```bash cli-help="org rule list"
dl org rule list my-org
dl org rule list my-org --json
```

Every member can see the rules, who set each one last, and when.

```bash cli-help="org rule set"
# Only these teams may add hosts.
dl org rule set my-org hosts.add --allow-team robotics --allow-team vision
# On one provider, everybody but one person and one team.
dl org rule set my-org machines.launch --provider my-org/gcp-main \
  --deny-user alice@example.com --deny-team interns
# Only this team may run workflows of one repository.
dl org rule set my-org cicd.run --repo my-org/sim --allow-team robotics
```

- `--allow-team`: only members of these teams may. Without it, every member may.
- `--deny-user` and `--deny-team`: these may not, whatever else the rule says.
- Name a team by its slug or name, and a member by email, username or name. An ID also works.
- `set` **replaces the whole rule** and prints the old and the new one. Repeat
  what you want to keep.
- `--provider` or `--repo` makes a rule for that one only. It replaces the
  organization's rule there; without any `--allow-` or `--deny-` option, it lets
  every member in.
- `--repo` finds a repository that the organization's GitHub App or a trust
  reaches. For another one, give its number: `gh api repos/OWNER/NAME --jq .id`.

```bash cli-help="org rule remove"
dl org rule remove my-org hosts.add
dl org rule remove my-org machines.launch --provider my-org/gcp-main
```

Only owners set and remove rules, with their own login: an API token cannot. A
person whom a rule stops gets HTTP 403 `access_rule` with a sentence such as
"Only the team robotics may launch machines on gcp-main.", which every command
shows as it is. A rule never stops a person from ending a machine or job that
they started on a provider. A deleted team stays in its rule and lets nobody in, until an
owner changes the rule.

In TypeScript, names work the same way:

```typescript
const rules = client.accessRules('my-org')
await rules.list()
const { rule, previous } = await rules.set({ action: 'machines.launch', provider: 'gcp-main', allowTeams: ['robotics'] })
await rules.set({ action: 'cicd.run', repo: 'my-org/sim', allowTeams: ['robotics'] })
await rules.remove({ action: 'machines.launch', provider: 'gcp-main' })
```

## Permissions

Permissions are **enforced by the server**, not the CLI — it sends the
request with your token and surfaces the result.

| Action | OWNER | MEMBER |
| --- | --- | --- |
| Create / edit project | ✓ | ✓ |
| **Delete project** | ✓ | ✗ |
| Create / delete files & episodes | ✓ | ✓ |
| Change the organization's name and description | ✓ | ✓ |
| Create a team | ✓ | ✓ |
| Add hosts, launch machines, set up and run CI/CD | ✓ | ✓, unless a rule says otherwise |
| End a machine or job | ✓, any | ✓, their own |
| Manage org members and access rules | ✓ | ✗ |

> **Note:** Organization and team commands talk to the server's GraphQL endpoint
> (`POST /graphql`) using the same token as every other command.

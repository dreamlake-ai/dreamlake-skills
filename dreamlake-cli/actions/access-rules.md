# Access rules: who may add hosts, launch machines, and use CI/CD

Every member of an organization may do these four actions without asking anybody:
`hosts.add`, `machines.launch`, `cicd.change` and `cicd.run`. An owner can limit one
with an access rule, for the organization, one provider or one GitHub repository.
Facts, examples and the exact meaning of each action:
https://docs.dreamlake.ai/workspaces/access-rules.

## Before the user acts

Do not tell a member to ask an owner or administrator first, and do not look for an
approval step: there is none. Run the command. Only a refusal shows that a rule applies.

## When a request answers `403 access_rule`

1. Show the user the message (`detail`) as it is. It says who may, for example
   "Only the team robotics may launch machines on gcp-main."
2. Stop that request. Do not repeat it, and do not try another login, token, provider
   or namespace to get past the rule.
3. Read the rule with `dl org rule list ORG --json`, which every member may do. It names
   the teams, the people and who set the rule. A rule with a provider or a repository
   replaces the rule of the organization there.
4. Tell the user the two ways on: join an allowed team, or ask an owner to change the
   rule. Rules bind owners too. If the user is an owner, offer the exact command and
   wait for a yes.

`409 repository_not_visible` is related: some repository has a rule, and DreamLake cannot
see the one named. Check the spelling, or have the repository added to the DreamLake
GitHub App.

Ending a machine, Pod or job that the user started never needs a rule. Any other `403`
is not an access rule: read its own code.

## Set or remove a rule

This changes what other people may do. Do it only when the user asked for this rule.
Only an owner can, with their own login; an API token cannot.

1. Check that `dl org rule --help` works. If not, update the CLI ([setup](setup.md)).
2. Run `dl org rule list ORG` and keep the old rule.
3. `set` replaces the whole rule for that action and scope. Include every team and person
   that must stay, and tell the user in one sentence who can no longer do what:

   ```bash
   dl org rule set ORG machines.launch --provider ORG/PROVIDER --allow-team TEAM
   dl org rule set ORG cicd.run --repo OWNER/REPO --allow-team TEAM
   dl org rule set ORG hosts.add --deny-team TEAM --deny-user USER
   ```

4. Read the list again and report the old and the new rule.
5. To undo, set the old rule again, or run `dl org rule remove` with the same action and
   the same `--provider` or `--repo`. Without any rule, every member may.

If an owner locks themselves out with a rule, they can still change or remove it.

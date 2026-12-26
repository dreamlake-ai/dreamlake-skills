<!-- generated from https://docs.dreamlake.ai/api-tokens.md at 0.1.419 d96349c2a; do not edit -->

# API tokens

  An API token lets a script use DreamLake without your login. It has a name, an
  end date and a list of what it may use. You can revoke it at any time.

A token starts with `dlt_`. Give it to a program in the `DREAMLAKE_API_KEY`
variable, or send it as `Authorization: Bearer`.

| Where the program runs | Use |
| --- | --- |
| Your own computer | `dl login`. You need no token. |
| GitHub Actions | A [trusted repository](https://docs.dreamlake.ai/lakeshore/cicd#trust-a-github-repository). It stores no secret. |
| Another CI system, a server or a scheduled job | An API token with limited access |
| A script that must change things beyond Dash runs | An API token with full access and a short life |

Do not copy the output of `dl auth token` into CI. That is your login: it has no
name, no list of allowed resources, and you cannot revoke it alone.

## Create a token

**Needs:** CLI and TypeScript 0.213.0 or newer, Python 0.71.0 or newer.

Log in first. Only a person's own login can create, list or revoke tokens. An API
token, a machine or an agent's ticket cannot.

**Web page tab:** Limited access is already selected.

**CLI tab:** The token goes to standard output, alone. The explanation goes to
standard error, so a pipe receives only the token.

**Python tab:** Printing the result does not show the secret. Read it from `.token`.

**Web page**

```text
1. Open Settings → API tokens (https://dreamlake.ai/settings/api-tokens).
2. Choose New token.
3. Enter a name, the bundles and Dash projects it may use, and when it ends.
4. Copy the token. The page shows it only once.
```

**CLI**

```bash
# Read one bundle, write to one Dash project, end after 30 days.
# The pipe saves the token without showing it.
dl tokens create nightly-eval \
  --bundle my-team/pick-and-place \
  --dash my-team/evals \
  --expires 30d | gh secret set DREAMLAKE_API_KEY --repo my-org/robot-evals
```

**Python**

```python
from dreamlake import DreamLakeClient

client = DreamLakeClient()
created = client.tokens.create(
    "nightly-eval",
    bundles=["my-team/pick-and-place"],
    dash=["my-team/evals"],
    expires_in_days=30,
)
save_secret(created.token)  # your own secret store
```

**TypeScript**

```ts
import { createClient } from '@dreamlake/dreamlake-cli/api'

// `login` is your own login token, not an API token.
const dl = createClient({ remote: 'https://api.dreamlake.ai', token: login })
const { token, record } = await dl.tokens.create({
  name: 'nightly-eval',
  access: {
    kind: 'limited',
    bundles: ['my-team/pick-and-place'],
    dash: [{ project: 'my-team/evals', mode: 'write' }],
  },
  expiresInDays: 30,
})
await saveSecret(token) // your own secret store
```

**HTTP**

```bash
# Uses your login. The response contains the secret, so save it with care.
curl --fail-with-body -X POST https://api.dreamlake.ai/api-tokens \
  -H "Authorization: Bearer $(dl auth token)" \
  -H 'content-type: application/json' \
  -d '{
    "name": "nightly-eval",
    "access": {
      "kind": "limited",
      "bundles": ["my-team/pick-and-place"],
      "dash": [{ "project": "my-team/evals", "mode": "write" }]
    },
    "expiresInDays": 30
  }'
```

DreamLake shows the token **once**. It stores only a hash, so nobody can show it
to you again. If you lose it, revoke it and create another.

| Rule | Value |
| --- | --- |
| Life | 90 days unless you say otherwise, at most 366 days. Every token ends. |
| Number | At most 50 active tokens for each person, and 100 bundles and projects together in one token |
| Rights | Never more than you have now. If you lose access to a project, so does the token. |
| Closed or suspended account | Its tokens stop working |

## Limited or full access

Choose limited access when it is enough. Someone who finds a limited token can
reach only the resources on its list.

| | Limited | Full |
| --- | --- | --- |
| Read the bundles you list, and the bundles they need when you can read them | Yes | Yes |
| Write runs to the Dash projects you list | Yes, with mode `write` | Yes |
| Read runs in the Dash projects you list | Yes | Yes |
| Read who it acts as (`GET /auth/me`) | Yes | Yes |
| Other things that you can do, such as upload files or edit Memos | No | Yes, except for the next rows |
| Create, list or revoke tokens, or trust a repository | No | No |
| Change your login, account, members, owners or who has access | No | No |
| Read Vault secrets or change billing | No | No |
| Send a message to an agent, run a workflow, or open an interactive terminal | No | No |
| Make another credential, such as enroll a host, bind a service account or connect GitHub | No | No |

In the CLI, `--dash` gives read and write, `--dash-read` gives read only, and
`--full` gives full access. You must choose: without `--bundle`, `--dash`,
`--dash-read` or `--full`, the command stops and names the choices. In Python they
are `dash=`, `dash_read=` and `full=True`. Over HTTP, full access is
`{"kind": "full"}`.

A request outside the list answers `403 token_scope`. The [LLM relay](https://docs.dreamlake.ai/relay),
the [MCP server's](https://docs.dreamlake.ai/mcp) tools and Memos are not on the list, so they need a login
or a full token.

## Use a token

Set `DREAMLAKE_API_KEY`. The CLI and the Python SDK then use it instead of a saved
login. Load it from your secret store, and never write it in a file that you commit.

```yaml
# Map a stored secret to the variable. Other CI systems work the same way.
- name: Evaluate
  env:
    DREAMLAKE_API_KEY: ${{ secrets.DREAMLAKE_API_KEY }}
  run: python evaluate.py
```

Over HTTP:

```bash
curl --fail-with-body https://api.dreamlake.ai/auth/me \
  -H "Authorization: Bearer $DREAMLAKE_API_KEY"
```

In GitHub Actions, prefer a
[trusted repository](https://docs.dreamlake.ai/lakeshore/cicd#trust-a-github-repository). The job then
gets a token that ends within hours, and the repository stores no secret. Use a
stored token there only when a trust cannot do the job, for example because the
workflow needs full access.

## List and revoke

**Web page**

```text
Open Settings → API tokens. Choose Revoke beside the token, and confirm.
```

**CLI**

```bash
dl tokens list          # add --all to include revoked tokens
dl tokens revoke <id>
```

**Python**

```python
for record in client.tokens.list():  # include_revoked=True shows all
    print(record["id"], record["name"], record["expiresAt"], record["lastUsedAt"])
client.tokens.revoke("0123456789abcdef01234567")
```

**TypeScript**

```ts
const tokens = await dl.tokens.list({ includeRevoked: false })
await dl.tokens.revoke(tokens[0].id)
```

**HTTP**

```bash
curl --fail-with-body 'https://api.dreamlake.ai/api-tokens?includeRevoked=false' \
  -H "Authorization: Bearer $(dl auth token)"
curl --fail-with-body -X DELETE https://api.dreamlake.ai/api-tokens/<id> \
  -H "Authorization: Bearer $(dl auth token)"
```

A revoked token stops working at its next request. Revoking it again changes
nothing. The list never contains a secret. The last-used time can be up to 10
minutes old.

**If a token leaks, revoke it first.** Then create another and look for what the
old one changed.

To replace a token without a gap, create the new one, update the secret, check the
next job, and then revoke the old one.

## Ask the built-in agent

The [built-in agent](https://docs.dreamlake.ai/agents/resource-tools#api-tokens) can:

- List your tokens.
- Revoke a token, after you confirm.
- Give you a link to **Settings → API tokens** with the form filled in.

The [MCP server](https://docs.dreamlake.ai/mcp) has the same three tools for other agents.

You always create the token on that page yourself. The agent never sees it, so do not
paste it into the chat.

## API

| Method | Path | Result |
| --- | --- | --- |
| POST | `/api-tokens` | `201 {token, record}`. The body is `{name, access, namespace?, expiresInDays?}`. |
| GET | `/api-tokens?includeRevoked=false` | `200 {tokens: [record]}` |
| DELETE | `/api-tokens/:id` | `200 {record}` |

A record is `{id, name, namespace, access, createdAt, expiresAt, lastUsedAt,
revokedAt, origin, prefix}`. `origin` is `user`, or `github` for a token that a
trusted repository received.

| Error | Meaning |
| --- | --- |
| `400 invalid_token_request` | The name, the access or the number of days is wrong |
| `401` | No valid login |
| `403 login_required` | Log in as a person. A token or a machine cannot manage tokens. |
| `403 token_scope` | The token may not use this resource |
| `404 token_not_found` | You have no token with this ID |
| `409 token_limit` | You have 50 active tokens. Revoke one first. |

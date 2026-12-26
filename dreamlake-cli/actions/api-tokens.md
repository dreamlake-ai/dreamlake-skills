# API tokens and logging in from CI

An API token lets a script use DreamLake without the user's login. What a token
may do, and every limit, is in the [API tokens guide](../reference/docs-api-tokens.md).

**Never print a token into the chat, a log, a Memo or a file.** Do not read one
back to check it. Do not ask the user to paste one. If a token was shown, tell the
user and revoke it.

## Choose the way in

| The program runs in | Do |
| --- | --- |
| GitHub Actions | Trust the repository with `dl cicd github trust`. The job then runs `dl login --github NS`, and the repository stores no secret. Use the `cicd` action of `dreamlake-lakeshore`, section "Log in from GitHub Actions". |
| Another CI system or a server | Create a limited token, below |
| The user's own computer | `dl login`; see [setup](setup.md) |

Never copy `dl auth token` into CI. That is the user's whole login.

## Create a token

Check `dl tokens --help` first. If the command is missing, upgrade `dl`.

1. List what the program really needs: which bundles it reads, and which Dash
   projects it writes. Do not choose `--full` unless the user asks for it and
   knows what it allows. See
   [limited or full access](../reference/docs-api-tokens.md#limited-or-full-access).
2. Tell the user the name, the access and the end date. Wait for a yes.
3. Send the token straight to the place that keeps it. The command prints the
   token alone on standard output, so pipe it:

   ```bash
   dl tokens create nightly-eval --bundle NS/BUNDLE --dash NS/PROJECT --expires 30d \
     | gh secret set DREAMLAKE_API_KEY --repo OWNER/REPO
   ```

   Without such a pipe, let the user create it at
   `https://dreamlake.ai/settings/api-tokens` and copy it there. Do not run
   `dl tokens create` alone or with `--json`: your tool output would hold the secret.
4. Check with `dl tokens list`. It shows no secrets.

The program reads the token from `DREAMLAKE_API_KEY`.

## Revoke or replace

`dl tokens list`, then `dl tokens revoke ID`. Confirm the name with the user first:
programs that use the token stop at once. To replace a token, create the new one,
update the secret, check the next job, then revoke the old one. If a token leaked,
revoke it first.

## Exceptions

| Symptom | Do |
| --- | --- |
| `login_required` | You are using an API token or a machine login. The user must run `dl login`; unset `DREAMLAKE_API_KEY` for this command. |
| `token_scope` | The token does not cover this resource. Create another with the right list. Do not switch to `--full` by yourself. |
| `token_limit` | Show the user their list and ask which to revoke |

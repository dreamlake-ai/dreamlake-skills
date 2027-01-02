<!-- generated from https://docs.dreamlake.ai/lakeshore/secrets.md at 0.1.469 2409760e7; do not edit -->

# Secrets

A function that downloads a private model needs a token. Store the token in your DreamLake Vault and
name it in `RunConfig(secrets=…)`. The function gets it as an environment variable, and your code
holds only the path. Before you use a secret on a shared machine, read
[who can see it](#who-can-see-a-secret).

You need `dreamlake-lakeshore` 0.10.0 or newer. First
[install it, log in and choose a compute connection](docs-lakeshore-function-runs.md#1-install-and-log-in),
as for every function run. The Vault accepts only a login, no API token. A job in GitHub Actions that
uses `dl login --github` has an API token, so it cannot use secrets.

For the login of a private container image, see [Use a private image](docs-lakeshore-own-images.md#use-a-private-image).
For a command on one particular host, see [Run with Vault credentials](https://docs.dreamlake.ai/lakeshore/private-runs).

## Store a secret

```bash file="terminal"
dl profile        # prints your personal namespace
dl vault add --name alice/huggingface/token
```

The second command asks for the value and does not show it. Replace `alice` with your personal
namespace: the path of a personal entry begins with it. A name has letters, digits, `-`, `_` and `/`.

To take the value from a variable or a file, use `--stdin`:

```bash file="terminal"
printf '%s' "$GH_TOKEN" | dl vault add --name alice/github/token --stdin
dl vault add --name alice/ssh/key --stdin < key.pem
```

`--stdin` stores exactly what it gets: also a line break at the end, and an empty value if the variable
is not set.

## Use it in a function

`secrets` names the variable first, then the path in the Vault.

```python file="last_change.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(secrets={"HF_TOKEN": "alice/huggingface/token"})

@dls.udf(config=cfg)
def last_change(model: str) -> str:
    import os, requests
    token = os.environ["HF_TOKEN"]
    url = f"https://huggingface.co/api/models/{model}"
    r = requests.get(url, headers={"Authorization": f"Bearer {token}"})
    r.raise_for_status()
    return r.json()["lastModified"]

if __name__ == "__main__":
    print(last_change.remote("acme/private-model"))
```

Replace `acme/private-model` with a model that your token can read.

The variable is also there in `run_setup`. Write its name there, not the value:

```python
cfg = dls.RunConfig(
    secrets={"GH_TOKEN": "alice/github/token"},
    run_setup=[
        "pip install git+https://alice:$GH_TOKEN@github.com/acme/tools",
    ],
)
```

> **Warning:** A version of the SDK before 0.10.0 refuses `RunConfig(secrets=…)`. If you write
>   `config={"secrets": …}` instead, or name the secrets in a `.dreamrc` file, it ignores them without a
>   message, and the function runs without them.

`last_change.local(…)` and the [local queue](https://docs.dreamlake.ai/lakeshore/quickstart) do not read the Vault. The function
sees the variables of your own program there.

## Many inputs

`.map()` needs nothing more. Every run gets the value when it starts.

```python
for date in last_change.map(["acme/model-a", "acme/model-b"]):
    print(date)
```

## Use it in a sandbox

The variable is there in `run_setup` and in every command.

```python file="download.py"
import dreamlake.lakeshore as dls

cfg = dls.RunConfig(
    secrets={"HF_TOKEN": "alice/huggingface/token"},
    run_setup=["pip install -q huggingface_hub"],
)

with dls.Sandbox.create(config=cfg) as sb:
    download = "hf download acme/private-model --local-dir /tmp/model"
    sb.exec(download, check=True)
    print(sb.exec("ls /tmp/model").stdout)
```

In a [group](docs-lakeshore-sandboxes.md#groups), name the secrets of each sandbox. Each one gets only its
own, so give none to the sandbox that runs a program you do not trust.

**Do not give the log of a group to somebody who controls the program in one of its sandboxes and must
not know the secrets of the others.** In an organization, all members can read the log.

```python file="group.py"
import dreamlake.lakeshore as dls

token = {"HF_TOKEN": "alice/huggingface/token"}
members = {
    "server": dls.RunConfig(secrets=token),
    "client": dls.RunConfig(),
}

with dls.SandboxGroup.create(members) as g:
    for name in g:
        r = g[name].exec('echo "${HF_TOKEN:+has the token}"')
        print(name, r.stdout)
```

The `config` of the whole group takes no `secrets`. A secret is for a whole sandbox, not for one
command: give that command a sandbox of its own.

## One field of an entry

An entry can have several fields. This asks for each of them and stores them together:

```bash file="terminal"
python3 -c '
import getpass, json
fields = ["key_id", "secret_key"]
print(json.dumps({f: getpass.getpass(f + ": ") for f in fields}))
' | dl vault add --name alice/aws --stdin-json
```

Name each field after a dot. `alice/aws` alone is an error.

```python
cfg = dls.RunConfig(secrets={
    "AWS_ACCESS_KEY_ID": "alice/aws.key_id",
    "AWS_SECRET_ACCESS_KEY": "alice/aws.secret_key",
})
```

## Share a secret with a team or an organization

In the code, only the path is different: `"my-team/huggingface/token"`. To store such an entry, choose
the Vault first. `dl vault scopes` lists the ones that you can use, each with its `id` and the `prefix`
that its paths begin with.

```bash file="terminal"
dl vault scopes
dl vault --scope org:<id> add --name my-team/huggingface/token
```

For a team, the ID begins with `team:`. You can also choose the Vault with
[**Save in**](https://docs.dreamlake.ai/vault/shared-scopes) in the dashboard.

Every member of the organization can read, change and delete its entries, and every direct member of a
team those of the team. **When somebody leaves, make a new key:** they may have kept the old one.

A run can read what the person who submits it can read.

## Change or remove a secret

| What you do                                     | Runs that have not started | Runs and sandboxes that have started |
| ----------------------------------------------- | -------------------------- | ------------------------------------ |
| Replace the value                               | Get the new value          | Keep the old value                   |
| Delete the entry, or let it expire              | Fail with `SecretError`    | Keep the value                       |
| Delete it, and restore it before the run starts | Get the value              | Keep the value                       |
| Leave the team or the organization              | Fail with `SecretError`    | Keep the value                       |

To replace a value, name the revision that you replace. `show` prints it, and not the value:

```bash file="terminal"
dl vault show --name alice/huggingface/token
dl vault add --name alice/huggingface/token --if-match <revision>
```

The new value keeps the expiry date of the old one, so an expired entry stays expired. Add
`--expires-in 90d` for a new date, or `--no-expiry` for none. If you saved the entry with `--env`,
repeat it.

To delete an entry, or to bring it back:

```bash file="terminal"
dl vault delete --name alice/huggingface/token
dl vault restore --name alice/huggingface/token
```

A deleted entry keeps its name for 30 days, and you can restore it during that time. To store another
value under this name, restore the entry first, then replace its value.

For a shared entry, begin each of these commands with `dl vault --scope org:<id>`, or `team:<id>`.

**If a key has leaked, revoke it where it was issued.** Deleting the entry does not take it away from a
run that has started.

## Errors

If a path is wrong, the submit raises `dls.SecretError` with all the wrong ones, and nothing runs.
Everything is checked again when the run starts. If a secret is missing then, the function does not
start, and the error names the variable. In a group, no sandbox starts.

| Error                                                                                                          | What to do                                                                                                                                                                                                                                      |
| -------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `dl vault add`: `HTTP 404`                                                                                     | Nothing was stored. The path must begin with your personal namespace, or with the `prefix` of the Vault that you chose with [`--scope`](#share-a-secret-with-a-team-or-an-organization).                                                        |
| `dl vault add`: `HTTP 409`                                                                                     | The name is taken, or the revision is an old one. Usually nothing was stored; `dl vault show` tells you what is there. [Replace the value](#change-or-remove-a-secret). If you deleted the entry, restore it first.                             |
| `SecretError`: `there is no such entry, or your account has no access to it`                                   | Check the path with `dl vault list`. For a shared one, use `dl vault --scope org:<id> list`.                                                                                                                                                    |
| `SecretError`: `the entry has expired`                                                                         | [Replace the value](#change-or-remove-a-secret), with a new expiry date.                                                                                                                                                                        |
| `SecretError`: `the entry has fields`                                                                          | Name [one field](#one-field-of-an-entry).                                                                                                                                                                                                       |
| `SecretError`: `an organization and a team that you are in both have this entry`                               | Store one of the two under another name.                                                                                                                                                                                                        |
| `SecretError`: `takes no API token`                                                                            | Run `dl login`, and remove `DREAMLAKE_API_KEY` from your environment. A job in GitHub Actions that uses `dl login --github` cannot use secrets.                                                                                                 |
| `SecretError`: `asked for secrets too often today`                                                             | You have reached a [daily limit](#limits). Submit again after 00:00 UTC.                                                                                                                                                                        |
| `SecretError`: `gives no secrets to runs`                                                                      | The DreamLake server is too old, or its Vault is off. Ask its operator.                                                                                                                                                                         |
| `SecretError`: `DreamLake does not answer`                                                                     | Nothing was submitted. Try again.                                                                                                                                                                                                               |
| `SecretError` with a run ID                                                                                    | The message has the reason. The entry was deleted, has expired or has other fields now; you lost the access; the values are too large together; the run waited too long; or DreamLake did not answer for 5 minutes. Repair it and submit again. |
| `ValueError` that names `secrets`                                                                              | A name or a path has the wrong form, or the variable is in `env` too. The message says which one.                                                                                                                                               |
| `NotLoggedIn`                                                                                                  | Run `dl login`.                                                                                                                                                                                                                                 |
| `ControlPlaneError` with `NOT_SUPPORTED`, or `Unsatisfiable` with `no machine here can run … with secrets yet` | Ask the operator to update the Lakeshore service or the machines. The message says which.                                                                                                                                                       |

## Limits

| Limit                          | Value                                                                                                                                |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| Variables                      | 50 for each function or sandbox, with 64 KiB of values together                                                                      |
| Names of variables             | As in `env`, but not `DREAMLAKE_…`, and none that bash sets itself, such as `UID`                                                    |
| Different Vaults in one submit | 16. Your own is one, and so is each organization and each team.                                                                      |
| Waiting in the queue           | About 7 days. After that the run fails with `SecretError`.                                                                           |
| Requests for secrets           | 20,000 a day for each person, for 200,000 secrets together. All runs of a program with the same paths share one request for an hour. |
| Not supported                  | Entries that make one-time codes                                                                                                     |

## Who can see a secret

The Lakeshore service stores only the names of the variables with the run and, until the run starts, a
permission to read the values once. Whoever operates the service could use that permission.

The values are in the memory of the machine from the start of the run to its end. The machine may move
memory to its disk (swap). During that time, these can read them:

- **Your code and every package that it uses.** They can also send them anywhere. Use a key with few
  rights and a spending limit.
- **Everybody who can log in to the machine or run commands on it.**
- **The owners of the organization whose compute you use, and a member who added the connection.** They
  can run commands in every open sandbox. Unless
  [the machine forbids commands](docs-lakeshore-hosts-nymph-permissions.md#commands-and-gates), they can run
  them on the machine too.

[Who can see your runs](docs-lakeshore-function-runs.md#who-can-see-your-runs) says what they can read besides
secrets.

The log shows `***` in place of the value. This covers the output, error messages and the commands
that the log shows. It does not cover:

- Values with fewer than 8 characters, and lines of that length in a longer value.
- A value in another form, such as base64, backwards or cut into pieces.
- What the function returns, and the files that it writes. Their names are not covered either.
- What `exec` and `start` give back to your program, and the error that `check=True` raises.

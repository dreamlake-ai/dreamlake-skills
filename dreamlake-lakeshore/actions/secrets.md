# Give a function or a sandbox a secret

A function or a sandbox needs a token, for example for a private model. The user stores it in the
DreamLake Vault, the code names its path, and the run gets it as an environment variable. Limits,
errors and who can read a secret are in
[Secrets](https://docs.dreamlake.ai/lakeshore/secrets.md). Read that page first. For the login of a private
container image, see [own images](own-images.md#a-private-image).

1. Check the setup as in step 1 of [function runs](function-runs.md). The SDK must be 0.10.0 or
   newer: `pip install -U dreamlake-lakeshore`. It needs a `dl login`; the Vault takes no API token.
2. Look for the entry. This prints names and no values:

   ```bash
   dl vault list -p NAMESPACE --to-json
   ```

   Use the name that the entry has. If several fit, ask the user which one to use. Look at `expiresAt`
   too: an entry that has expired stays in the list. Do not use `show` for this: it also finds deleted
   entries. For an entry of an organization or a team, take the `id` and the `prefix` from
   `dl vault scopes`. Begin each of these commands with `dl vault --scope ID`, and write the prefix in
   place of `NAMESPACE`.

   If none fits, ask the user to store it. They run this in their own terminal and type the
   value there:

   ```bash
   dl vault add --name NAMESPACE/huggingface/token
   ```

   `HTTP 409` means that the name is taken, perhaps by an entry that was deleted in the last 30 days.
   Ask the user before you run `dl vault restore`.

   Never ask for the value in the conversation, and never run `dl vault get`. For a key that is in
   `pass`, follow steps 1 to 3 of the `api-keys` action of `dreamlake-cli`. Leave out its step 4, which
   runs `dl vault get`.
3. Name the path in the code. Write it exactly as `list` shows it. Always write
   `RunConfig(secrets=…)`: an SDK before 0.10.0 ignores `config={"secrets": …}` of a function without a
   message.

   ```python
   import dreamlake.lakeshore as dls

   cfg = dls.RunConfig(secrets={"HF_TOKEN": "NAMESPACE/huggingface/token"})

   @dls.udf(config=cfg)
   def check() -> bool:
       import os
       return bool(os.environ["HF_TOKEN"])

   if __name__ == "__main__":
       print(check.remote())
   ```

   - `.map()` and `dls.Sandbox.create(config=cfg)` take the same `cfg`.
   - In `run_setup` and in commands, write `$HF_TOKEN`, never the value.
   - In a [group](sandboxes.md#several-containers-for-one-task), give `secrets` to the sandboxes that
     need them, not to the whole group. Each one gets only its own. Give none to one that runs code
     you do not trust. Do not give the log of the group to anybody who controls the program in one
     sandbox and must not know the secrets of the others.
   - An entry with fields: name one after a dot, `"NAMESPACE/aws.secret_key"`.
   - An entry of a team or an organization: only the path is different.
4. Keep the value out of everything that comes back to you. In a sandbox with secrets, never run `env`,
   `printenv` or `set -x`, and never `cat` a file with credentials: what `exec` returns is not
   covered, and neither is the error of `check=True`. To see whether a variable is there, run
   `echo "${HF_TOKEN:+set}"`. Do not return the value from a function or write it into a file. The log
   shows `***` for it, but not for a value under 8 characters or in another form such as base64.

## When it fails

- `SecretError` without a run ID: nothing was submitted. If the message lists paths, correct them all,
  then submit again. If it is about the login, a daily limit or the server, do what it says.
- `SecretError` with a run ID: the function or the sandbox has not started. The message names the
  variable and the reason, for example that its entry was deleted or has expired. Tell the user, and
  submit again after it is repaired.
- `NOT_SUPPORTED`, or `no machine here can run … with secrets yet`: tell the user who has to
  act. Do not put the value into `env` instead.

## Stop and ask

- Before the first run with a secret on compute that other people use, tell the user who can read the
  value while the run is running: everybody who can log in to the machine or run commands on it. In an
  open sandbox, also the owners of the organization whose compute it is, and a member who added the
  connection. Suggest a key with few rights.
- Before you replace, delete or share an entry. Other programs may use it.
- The value appeared in a log, a file or the conversation: tell the user to revoke the key where it
  was issued. Deleting the entry is not enough.

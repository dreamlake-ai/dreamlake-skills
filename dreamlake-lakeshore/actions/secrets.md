# Give a function or a sandbox a secret

A function or a sandbox needs a token, for example for a private model. The user stores it in the
DreamLake Vault, the code names its path, and the run gets it as an environment variable. Limits,
errors and who can read a secret are in
[Secrets](https://docs.dreamlake.ai/lakeshore/secrets.md). Read that page first.

1. Check the setup as in step 1 of [function runs](function-runs.md). The SDK must be 0.10.0 or
   newer: `pip install -U dreamlake-lakeshore`. It needs a `dl login`; the Vault takes no API token.
2. Look for the entry. `show` prints no value. If the user gave you no path, look in `dl vault list`.

   ```bash
   dl vault show --name NAMESPACE/huggingface/token
   ```

   If there is none, ask the user to store it. They run this in their own terminal and type the
   value there:

   ```bash
   dl vault add --name NAMESPACE/huggingface/token
   ```

   Never ask for the value in the conversation, and never run `dl vault get`. For a key that is in
   `pass`, use the `api-keys` action of `dreamlake-cli`.
3. Name the path in the code. Always write `RunConfig(secrets=…)`: an SDK before 0.10.0 ignores
   `config={"secrets": …}` of a function without a message.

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
     need them, not to the whole group. Give none to one that runs code you do not trust.
   - An entry with fields: name one after a dot, `"NAMESPACE/aws.secret_key"`.
   - An entry of a team or an organization: only the path is different. `dl vault scopes` lists the
     Vaults, and `dl vault --scope ID list` the entries of one.
4. Do not print or return the value, and do not write it into a file. The log shows `***` for it, but
   not for a value under 8 characters or in another form such as base64. Results, files and what
   `exec` returns are not covered.

## When it fails

- `SecretError` without a run ID: nothing was submitted. The message lists every wrong path with the
  reason. Correct them all, then submit again.
- `SecretError` with a run ID: the entry was deleted, made anew or has expired, or the user lost
  access to it. Tell the user, and submit again after it is repaired.
- `NOT_SUPPORTED`, or `no machine here can run … with secrets yet`: tell the user who has to
  act. Do not put the value into `env` instead.

## Stop and ask

- Before the first run with a secret on compute that other people use, tell the user who can read the
  value while the run is running: everybody who can log in to the machine or run commands on it, and
  in an open sandbox the owners of the organization. Suggest a key with few rights.
- Before you replace, delete or share an entry. Other programs may use it.
- The value appeared in a log, a file or the conversation: tell the user to revoke the key where it
  was issued. Deleting the entry is not enough.

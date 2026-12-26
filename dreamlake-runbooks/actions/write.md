# Write or fix a runbook

Put it where people do the work: `runbooks/<name>.md` in the repository, or a Memo
in the Project when it covers several repositories. Keep one copy and link to it.

````markdown
# Release an asset to a client

Use this when a client should receive a tested version. Takes about 30 minutes.

Before you start: write access to the asset repository.

1. Build the files. `make dist`
   Check: `dist/` holds only the files on the release list.
2. **Ask the release owner** to approve the file list.
3. Publish. `dl bundle push dist --release v1.2.0`
   Check: the new version opens from a clean folder.

If step 3 fails: the old version is still live. Nothing needs undoing.
````

1. Write the goal and when to use it first, then what is needed, then the steps.
2. Give every step one action, its command and a check that shows it worked.
3. Mark the steps that need a person in bold.
4. Say how to undo a step that changes something others use.
5. Do the whole runbook once, or ask someone else to, before you call it ready.
   Mark steps you could not try.

After a run, change only what was wrong or missing. Leave out passwords, tokens
and customer details.

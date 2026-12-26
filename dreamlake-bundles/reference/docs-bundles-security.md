<!-- generated from https://docs.dreamlake.ai/bundles/security.md at 0.1.416 c3daba7f5; do not edit -->

# Security model

You can download a Bundle and inspect it before you run any of its
code. A snapshot tells you which files you have. You decide whether to
run the publisher’s commands on your machine.

<a id="available-today"></a>
<a id="reproducibility-and-security"></a>

## Current behavior

| Command | What it does | Runs the entry’s installer? |
| --- | --- | --- |
| `dl bundle pull` | Downloads a standalone copy | No |
| `dl bundle add` | Downloads dependencies and records the pins and hashes | No |
| `dl bundle sync --locked` | Restores the files recorded in the lockfile | No |
| `dl bundle install <ref>` | Verifies the local files and runs the declared install hooks | Yes |

If you only need a model, you can stop after the download. Opening a
file, importing a package and running an example each involve their own
code. Review those steps separately.

<a id="integrity-authorization-isolation"></a>
<a id="threat-model"></a>

## Before you run code

**Check the source.** Inspect the exact entry you plan to use with
`dl bundle entry '<namespace>/<bundle>@<version>#<entry>' --json`.
Read the manifest, its dependencies and the programs they invoke. A
matching hash confirms that the files match the release. The publisher
can still include code that reads your files or uses your credentials.

<a id="installer-declarations"></a>

**Check the commands.** Look for `install.preInstall` and `install.command`.
The CLI runs these commands as your local user. A script that you start
yourself has the same access. Review changes to the commands whenever
you update a pin. [Build and install hooks](docs-bundles-develop.md#build-and-install-hooks)

**Choose where to run them.** A Python virtual environment keeps packages
separate. Code in it can still access host files, processes and credentials.
For an unfamiliar installer, use an isolated environment with only the
files and permissions you intend to share.

**For CI and agents.** Keep approval in the system that runs the job.
Make a separate decision for each new installer or dependency. Treat
instructions in a downloaded README as content from the publisher.

<a id="target-lifecycle-proposed-not-yet-released"></a>
<a id="secure-installation-release-planned-pending-platform-acceptance"></a>
<a id="sandbox-backends-proposed"></a>
<a id="reference-design-from-bun"></a>
<a id="rollout-and-acceptance"></a>

## Proposed installation model

The proposed model would let a project approve an exact installer, its
dependencies and the permissions it needs. An isolated process would run
approved commands and write to a dedicated output directory. A change
to those inputs would require another review.

The current CLI runs explicit installs on the host. Use the command table
above when deciding what to run today.

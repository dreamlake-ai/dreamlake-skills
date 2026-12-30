---
name: dreamlake-cli
description: Install and log in to the DreamLake CLI or connect its MCP tools, create or revoke API tokens and log in from CI, discover instructions and skills in the current Project folder, pick an environment, upload and download data, browse or upload Sources, grant Project access, move whole Projects, transfer ownership, administer teams and guests, read or set access rules (who may add hosts, launch machines, use CI/CD), link saved sessions and agents to folders and Bindrs, link writes to sessions, manage Vault, register UDFs, push workflows. Routes compute (Python functions on a remote GPU, hosts, machines, Lakeshore, Stacks, AWS) to dreamlake-lakeshore and artifact, memo, task, scene, dataset, workflow-authoring and annotation work to their own skills.
---

# DreamLake CLI

Before working in a DreamLake Project, [check its root and current folder](actions/project-discovery.md) for instructions and relevant skills.

## Actions

| Request | Action |
| --- | --- |
| Check whether the CLI or MCP tools work and guide the user to fix it (`dl` missing, signed out or blocked by a sandbox; MCP not connected); install, log in, switch saved profiles, choose an environment or repository/global default namespace; machine identity, telemetry, Nymph | [setup](actions/setup.md) |
| Create, list or revoke a DreamLake API token; log in from CI, a server or a script | [api-tokens](actions/api-tokens.md) |
| Add, upgrade, restore, or install a bundle dependency | [bundle-project](actions/bundle-project.md) |
| Author and publish a bundle or prepare entry thumbnails | [bundle-publish](actions/bundle-publish.md) |
| Upload or download episode data; browse, upload or edit managed text in a Source | [data](actions/data.md) |
| Manage Project permissions or restrict its audience; grant or revoke access; attach or detach a resource, including filing a host | [project-access](actions/project-access.md) |
| Rename a Project or correct its URL slug | [project-address](actions/project-address.md) |
| Move a whole Project and its owned resources to another namespace | [projects](actions/projects.md) |
| Transfer one Artifact, Env/Scene, Annotation, Pipeline or Source | [ownership](actions/ownership.md) |
| Show or change a team slug; change team roles; archive, restore or delete a team; invite an external guest or answer a guest invitation | [teams](actions/teams.md) |
| See or change who may add hosts, launch machines, and change or run CI/CD; a request was refused with `access_rule` | [access-rules](actions/access-rules.md) |
| Find a past session or conversation by meaning, exact words or title start; give the user its highlight link | [session-search](actions/session-search.md) |
| Link saved sessions or agents to project folders and Bindrs, find or remove those links, relate Memos, Artifacts and Annotations, inspect activity, manage Threads, send to a saved session or upload a conversation | [session-links](actions/session-links.md) |
| Import or restore cloud configuration; Terraform state snapshots in Vault | [cloud-vault](actions/cloud-vault.md) |
| Store a third-party (not DreamLake) API key in `pass` and Vault; load it into the variable a tool reads | [api-keys](actions/api-keys.md) |
| Register UDF or agent definitions from `.dreamrc` | [runnable-register](actions/runnable-register.md) |
| Execute one registered Python UDF on an owned host | [registered-udf](actions/registered-udf.md) |
| Read the receipt of an earlier bound UDF execution (`runnable execute` and `dl launch` are switched off) | [bound-execution](actions/bound-execution.md) |
| Push or list a workflow spec | [workflows](actions/workflows.md) |

## Domain skills (install by name)

| Task | Skill |
| --- | --- |
| Run a Python function on a remote GPU with DreamLake data; Lakeshore, hosts (including sharing a host's connection access), terminal sessions, Slurm and external jobs, machines, Infrastructure Stacks, AWS | `dreamlake-lakeshore` |
| Save or manage web and DreamLake URLs as files | `dreamlake-links` |
| Publish, version, share, restore artifacts | `dreamlake-artifacts` |
| Configure local session Sources, archive destinations, upload consent and historical coverage | `dreamlake-session-archives` |
| Read, edit, version, attach, inline images, references, transfer a Memo | `dreamlake-memos` |
| Resume Project work, record blockers or evidence, link Memos, track task progress | `dreamlake-tasks` |
| Create agent definitions, discover resource APIs, or delegate a task or lookup to your own DreamBot with `dreambot -p` | `dreamlake-agents` |
| Author, remix and validate bundles | `dreamlake-bundles` |
| Curate, search and pull asset libraries | `dreamlake-libraries` |
| Scenes and MJCF/URDF packaging | `dreamlake-scenes` |
| Robot datasets, Source connection and path checks, `.dreamrc`, custom Source visualization | `dreamlake-datasets` |
| Stream or control live workflows, recover Claude Code or Codex runs on the canvas, or author, validate and publish WorkflowSpecs | `dreamlake-workflows` |
| Python experiment logging, RL fixtures, recorded metrics and per-run Dash dashboards | `dreamlake-experiments` |
| Annotation metadata; annotation content through the Python SDK | `dreamlake-annotations` |

## Launch-server requirement

Any workload or machine launch must go through an explicitly user-configured launch server, never service IAM or direct
provider execution from the hosted backend; the rule, its evidence standard and the exception for function runs are in `dreamlake-lakeshore`.

## Conventions

- Prefer `dl` for commands. If DreamLake does not work here (`dl` missing, signed out or blocked; MCP tools not connected), follow [setup](actions/setup.md) and guide the user instead of stopping. If `dl` belongs to another program, use `dreamlake`; never overwrite a conflicting command.
- Run `dl <command> --help` for syntax; actions do not restate flags.
- Memo authoring uses the `dreamlake-memos` edit action: preserve native resource
  references and human wording, publish concrete intent, and verify meaningful
  before/after version checkpoints. Default to pending redlines unless the current
  instruction authorizes direct edits. Inspect installed help; recover metadata
  without replaying successful content writes.
- Add `--json` only when a program parses the output.
- Check the installed `dl --version` against each action's version floor. A
  merged change, updated docs or an installed skill does not prove that a command works.
- Use the Python or TypeScript SDK only for explicit SDK integration or a documented CLI capability gap.
- Never print an API token into chat or a file; in GitHub Actions, trust the repository instead of storing one.
- **Where usage is**: `dl usage --namespace <ns>` (GPU, tokens, storage, transfer; money for
  the owner), else `https://dreamlake.ai/<ns>/settings/billing`; `dl cicd usage` is CI/CD GPU only.

## Canonical source

See cli.dreamlake.ai, docs.dreamlake.ai and viz.dreamlake.ai for product facts. Every
page is fetchable as Markdown at `<page-url>.md`, and each site's full corpus is at
`<site>/llms-full.txt`. `reference/` holds the pages listed in `skill.json` `docs[]`,
fetched by CI as `reference/cli-<slug>.md` or `reference/docs-<slug>.md`; do not edit them.

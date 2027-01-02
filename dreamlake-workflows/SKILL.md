---
name: dreamlake-workflows
description: Stream a run to a DreamLake live workflow with Python, TypeScript, CLI or MCP, show this or another Claude Code or Codex session on the canvas while it works, recover a past one, or design, validate and publish a WorkflowSpec v1. Use for agent progress, outputs, live controls, session recovery and spec validation errors. Use video-labeling-workflow for the fixed video template and dreamlake-datasets for source checks.
---

# DreamLake workflows

| User wants | Action |
|---|---|
| Show a program as it runs, watch agents or send a control | [live](actions/live.md) |
| Show this or another agent session while it works | [attach](actions/attach.md) |
| Show a past Claude Code or Codex session as a workflow | [recover](actions/recover.md) |
| A new spec from a description | [design](actions/design.md) — mental model, authoring procedure, the rules generators get wrong, minimal example |
| The designed spec handed over as a file | [deliver](actions/deliver.md) — write `<name>.workflow.json`, check it against `assets/schema.json`, summarize assumptions; do not push |
| Publish a finished spec | [publish](actions/publish.md) — settle the namespace first, push, report version + counts + canvas URL |
| A rejected spec, or a question about versions | [recover-validation](actions/recover-validation.md) — read the JSON-Pointer, common causes, re-push semantics |

Designing and publishing are separate user requests: generate when asked to
design, push only when asked to publish. Never silently publish to the personal
namespace because `--namespace` was omitted.

For SDK-only integrations, verify the documented SDK surface before acting.
Report unsupported operations without switching to the CLI or inventing methods.

## Assets

- `assets/schema.json` — the WorkflowSpec v1 JSON Schema (the machine
  contract the CLI and server validate against).
- `assets/spec-reference.md` — the field reference with the semantic rules the
  schema cannot express (fan-in, sampler/control signatures, permission
  registry, execution, outputBinding).
- `assets/examples/` — two worked NL → spec examples with the decomposition
  reasoning (`README.md`) and the resulting `.workflow.json` files.

## Boundaries

- The fixed manipulation-video subtask-labeling workflow is a template, not a
  design job: `video-labeling-workflow`.
- Every `source` + path a spec names must be proven readable first: the
  `check` action of `dreamlake-datasets`. Raw URLs and local paths never go
  into a spec.
- Registering UDFs/agents, run traces, and other CLI operations:
  `dreamlake-cli`. Moving a whole Project (an owned Workflow mount blocks it): the
  `projects` action of `dreamlake-cli`.
- Use **live** to report work from an existing Python program. For pipeline definitions, see
  [reference/docs-workflows-cjs-vs-python.md](reference/docs-workflows-cjs-vs-python.md).

## Canonical source

Product facts (node vocabulary, permission grammar, CLI flags, validation
output) live on the docs sites, not here: https://docs.dreamlake.ai,
https://cli.dreamlake.ai, https://viz.dreamlake.ai. Any page is readable as
Markdown at `<page-url>.md`; the whole corpus of a site is at
`<site>/llms-full.txt`. `reference/` holds CI-fetched copies of the pages
listed in `skill.json` `docs[]` — read them, never edit them.

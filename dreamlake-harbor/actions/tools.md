# Select an evaluation tool

Inspect the connected MCP server's `tools/list` or the current agent's tool
inventory. Check the input schema on that connection before sending a request.
A skill supplies instructions. The caller's grants determine which tools and
underlying resources are accessible.

| Requested task | Hosted MCP tool to look for |
| --- | --- |
| Discover or resolve a release | `harbor_benchmarks_list`, `harbor_benchmark_resolve` |
| Discover a participant or resolve its pinned definition | `harbor_participants_list`, `harbor_participant_resolve` |
| Inspect profiles or existing runs | `harbor_run_capabilities`, `harbor_runs_list`, `harbor_run_get` |
| Submit an authorized run or recover an unconfirmed submission | `harbor_run_submit`, `harbor_run_retry` |
| Tag an existing immutable snapshot | `harbor_release_publish` |
| Query a pinned snapshot, including a paired comparison | `evaluation_trials_query` |

Built-in agent registrations use the `dreamlake_` prefix. For a read-only
analyst, use the assigned trial query with the released Source and digest.
Follow [query and compare](compare.md) for coverage and missing values. When
the skill catalog tools are assigned, enumerate with `dreamlake_skills_list`
and read the action with `dreamlake_skills_read`.

If the task needs a capability absent from the discovered inventory, give
the matching CLI procedure or identify the missing grant. For SDK callers
follow the typed client in the [CLI reference](../reference/cli-benchmarks.md#typescript-client).
Tool discovery and result reads do not require submitting a new job.

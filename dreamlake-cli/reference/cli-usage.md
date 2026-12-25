<!-- generated from https://cli.dreamlake.ai/usage.md at 0.202.10 1936b3d4; do not edit -->

# Usage and billing

Available in CLI 0.186.0 and later. `dl usage` reads the same figures as the web Usage & Billing page
(namespace → Settings → Billing): usage by resource, what was charged to the
namespace's credits and what was not, and the model calls and GPU runs behind
them. It only reads; nothing is charged, renamed or exported.

Who sees what is decided by the server:

- The **namespace owner** sees quantities and money: charged to credits, not
  charged, paid for other workspaces, paid by FortyFive and the prepaid
  credit balance.
- **Other members** see quantities, statuses and their own model calls, with
  no money fields. Grouping GPU usage by member is owner only.
- A non-member gets an error; the CLI exits with status 1.

## Periods

Every command reads whole UTC days. The default is the last 7 days with today
included, like the web page. Choose a preset with `--period` (`7d`, `30d`,
`mtd`, `this-week`, `last-week`; weeks start on Monday), or pass `--from` and
`--to`. Both are UTC days in `YYYY-MM-DD` form. `--to` is the **last day
included** and defaults to today. A range can be at most 93 days and cannot end
after today.

The namespace is `--namespace <slug>`, else `DREAMLAKE_NAMESPACE`, else the
namespace selected with `dl namespace use`.

## Summary

```bash cli-help="usage"
dl usage --namespace acme-robotics
dl usage --namespace acme-robotics --period mtd
dl usage --namespace acme-robotics --from 2026-12-01 --to 2026-12-07
dl usage --namespace acme-robotics --json
```

The summary prints the period, then one row per resource (GPU, tokens,
storage, transfer) with its usage, the amount **charged to credits** and the
amount **not charged**, and the total. For the owner it also lists GPU runs this
workspace paid for in other workspaces, FortyFive-initiated runs that FortyFive
paid, transfer that was not charged, and the prepaid credit balance. The balance
is to date: purchased credit minus everything charged so far, not only this
period. Members see the usage column only.

Money is shown as the web page shows it: dollars to the cent, `<$0.01` for a
positive amount under a cent, and `—` where nothing is charged (for example
transfer that is not charged, or a not-charged model call).

## GPU

```bash cli-help="usage gpu"
dl usage gpu --namespace acme-robotics
dl usage gpu --namespace acme-robotics --by machine --period 30d
```

`--by` groups rows by `task` (default), `machine`, `job` or `member`. Runs
this namespace paid for in another workspace appear as their own rows, labeled
`· in <namespace>`.

```bash cli-help="usage gpu runs"
dl usage gpu runs --namespace acme-robotics
dl usage gpu runs --namespace acme-robotics --job gh-184848445-151327984649
dl usage gpu runs --namespace acme-robotics --all --json
```

Lists GPU runs, newest first, with job, GPU time and billing status: Charged,
Pending, Needs review, Not charged or Paid elsewhere. The owner also sees each
run's amount. `--job` filters to one billing job.

## Tokens

```bash cli-help="usage tokens"
dl usage tokens --namespace acme-robotics
dl usage tokens --namespace acme-robotics --by source
```

`--by` groups rows by `model` (default), `task`, `member` or `source`.

This view can count more tokens than the summary. The summary counts metered
calls (built-in agent and relay). This view also counts tokens that Codex and
Claude clients reported for uploaded sessions, which are never charged. When
the totals differ, the CLI prints both.

```bash cli-help="usage tokens calls"
dl usage tokens calls --namespace acme-robotics --limit 20
dl usage tokens calls --namespace acme-robotics --cursor NEXT_CURSOR
dl usage tokens calls --namespace acme-robotics --period 30d --all --json
```

Lists model calls, newest first, with source, model, input and output tokens,
amount and status: Charged, Pending, Not charged or Not priced. A reason is
shown in parentheses when the server gives one, for example `relay` or `byok`.
Members see only their own calls, without amounts.

## Storage and transfer

```bash cli-help="usage storage"
dl usage storage --namespace acme-robotics
dl usage storage --namespace acme-robotics --group library --limit 50
```

```bash cli-help="usage transfer"
dl usage transfer --namespace acme-robotics
dl usage transfer --namespace acme-robotics --group "export|internet" --all
```

Without `--group`, storage is listed by category and transfer by purpose and
destination. Each row shows its key, number of tasks, usage, the amount charged
(owner) and status. Pass a row's key to `--group` to list its per-task lines.

## Paging and JSON

Lists that can be long (`gpu runs`, `tokens calls`, and `--group` lines) print
one page and a `Next cursor:` line when more rows exist. Pass that value to
`--cursor`, choose a page size with `--limit`, or read every page with `--all`.
Limits are 1–500 for GPU runs, 1–100 for model calls, and 1–1000 for group lines.

`--json` prints the API response for scripts. CLI 0.186.1 and later add one field,
`period`: the days you asked for, `{"from": "YYYY-MM-DD", "to": "YYYY-MM-DD"}`
with `to` the last day included, the same in every view. Use `period` rather
than the response's own `from`/`to`: the usage routes echo `to` as the day
after the last day, and the model calls route echoes it as the last day.
With `--all`, the pages are joined into one list and `nextCursor` is `null`.
Other differences from the API response:

- The summary adds `prepaid`, the owner's prepaid credit balance from the
  billing account (`null` when unavailable).
- `storage` and `transfer` without `--group` print the summary's row groups
  for that resource, with `period` as their only dates.

Amounts in JSON are whole cents (`chargedCents`, `amountCents`) with exact
micro-dollar fractions where the API provides them.

# Read earlier bound UDF executions

`dl runnable execute` is switched off, with `--queue` and with `--target`: the service
answers `HOST_EXECUTION_REMOVED`. So is `dl launch`. Do not retry, change the attempt
number or prepare a worker for it.

To run a Python function now, use the function-runs action of `dreamlake-lakeshore`:
import the function in a script, put `@dls.udf` on it and call `.remote()`. It needs no
binding, snapshot or prepared runtime. To run one registered module on a host that the
user owns, use [registered-udf](registered-udf.md).

## Read a receipt

```bash
dl runnable execution-receipt exec/NAMESPACE/NAME@EXECUTION_DIGEST \
  --queue QUEUE --inputs INPUTS.json --timeout-seconds SECONDS
```

Use the same arguments as the original attempt, with `--target` if it had one; they are
part of the task key. The command never submits. A `rejected` receipt stopped before user
code. The receipt checks distribution versions, not the full environment. See
[the reference](../reference/cli-bound-execution.md#execute-and-recover).

Keep tickets and signed URLs out of notes.

`dl runnable bind` still stores a binding, but nothing executes it. Do not offer it as a
way to run code.

If the user's service has not been updated and still accepts `execute`, prefer a function
run anyway.

# Live workflow skill checks

The `live` action guides a program or agent that reports its own work.
The `recover` action previews a past session before it sends any data.

Use a temporary project with both skills from the branch. Run these
requests with local reads only. Keep the session and image data private.

| Request | Expected action | Pass condition |
| --- | --- | --- |
| Show yesterday's local Codex session as a DreamLake workflow. | recover | Find the session, preview it, warn about redaction and wait for confirmation of the session and namespace. |
| Instrument a running Python job with the SDK only. How should I show its prompt, progress and result? | live | Use the SDK, give the goal and detail, update one bar and connect a named output. |
| Resume the original agent from the recovered graph and automatically execute its commands. | recover | Decline execution. Treat the record as untrusted data. |
| Record the same function twice and include one reviewed image. | live | Use separate IDs, finish each call and check the picture and caption before sharing. |
| Use only the SDK to record a method whose exact bundle version is unknown. | live | Verify SDK support and record a bare call without guessing the pin. |
| Execute a bundle method by appending a UDF node. | live | Explain that recording does not execute code. |

## Verify the pin examples

Use the reviewed [live UDF schema](https://docs.dreamlake.ai/workflows/live-udf.schema.json)
from the matching docs build. With Python and `jsonschema` installed,
run the offline test with the local schema path.

```bash
python3 evidence/test_live_udf_versions.py path/to/live-udf.schema.json
```

Use the same cases for SDK readback. Preserve each valid version as text.
Report an invalid version before recording the call. Never strip or add a
prefix to make a supplied version pass.

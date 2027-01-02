<!-- generated from https://cli.dreamlake.ai/workflows/reference.md at 0.229.0 ca54989a; do not edit -->

# Workflow reference

## Commands

| Command | Result |
| --- | --- |
| [`dl workflow allow`](cli-workflows-attach.md#step-1--allow-the-namespace), `disallow` | Give or take back the permission to report to a namespace |
| [`dl workflow find`, `attach`](cli-workflows-attach.md) | Find a session on this computer and show it live |
| [`dl workflow status`, `detach`](cli-workflows-attach.md#step-3--check-or-stop-it) | See or stop what this computer reports |
| [`dl workflow recover`](cli-workflows-recover.md) | Turn a past session into a workflow |
| [`dl workflow live start`, `append`](cli-workflows-live.md) | Start a session and send events |
| [`dl workflow live list`, `show`, `watch`](cli-workflows-follow.md#watch-a-run) | Read runs |
| [`dl workflow live send`, `pause`, `resume`, `stop`](cli-workflows-follow.md#send-a-request) | Send a request to the program |
| [`dl workflow live review`](cli-workflows-review.md) | Ask a person about an output |
| [`dl workflow live export`](cli-workflows-follow.md#export-the-history) | Export the events of a run |
| [`dl workflow push`](cli-workflows-push.md), `list`, `show`, `create`, `update`, `delete` | Publish and manage saved workflows |
| `dl workflow push-run`, `watch-run` | Send the record of a `wf_*.json` run file to a saved workflow |

`dl workflow <command> --help` shows all flags.

## Retries and limits

- Send 1 to 256 events at a time, at most 1 MiB.
- Use a new session ID for each run, or omit it on `start` and copy the returned
  ID. Reusing an ID joins the same run.
- `--ref` is your ID for one batch: 8 to 64 letters, digits, underscores or hyphens.
  If you lose a reply, repeat the same batch with the same ref. The server remembers
  the last 500.

## Stages of one session

When one agent goes through several objectives, create a node for each one and give them
the same `stageOf`. The canvas shows the stages in creation order.

```json file="events.json"
[
  {
    "op": "node", "id": "compare", "at": 1780000000000,
    "set": {
      "kind": "agent", "title": "Compare grips",
      "stageOf": "Grasp bowl"
    }
  },
  {
    "op": "node", "id": "lift", "at": 1780000000001,
    "set": {
      "kind": "agent", "title": "Lift the bowl",
      "stageOf": "Grasp bowl"
    }
  }
]
```

- Send the events together with `dl workflow live append`.
- `stageOf` has 1 to 80 characters. Set it to `null` to remove it.
- Leave it out for calls that do not depend on each other.

## Record a function

Use a `udf` node for each call, with a new ID. Update the same ID when the call
finishes. This records the call and does not run any code.

```json file="events.json"
[
  {
    "op": "node", "id": "u1", "at": 1780000000000,
    "set": {
      "kind": "udf", "title": "score_grip", "status": "done",
      "data": {"held": 18}
    }
  },
  {
    "op": "node", "id": "u2", "at": 1780000000001,
    "set": {
      "kind": "udf", "title": "Draw the grip", "status": "working",
      "bundle": "acme/grasp-tools", "version": "7", "method": "render"
    }
  },
  {"op": "node", "id": "u2", "at": 1780000000002, "set": {"status": "done"}}
]
```

The first call is a plain function. The second one comes from a bundle:

- `bundle` — the namespace and name, such as `"acme/grasp-tools"`.
- `version` — a snapshot number as a string, or a release tag such as `"v1.0.0"`.
- `method` — the name of the function.
- `result` — optional, in the last update: an
  [image already uploaded to this workflow](https://docs.dreamlake.ai/workflows/live#record-a-function)
  with `src`, `width`, `height` and, if you like, `caption`. Check it for secrets.

For `acme/grasp-tools@1#pick-block:mjlab`, send `"acme/grasp-tools"` and `"1"`. Leave out
the entry and the backend.

Send `bundle`, `version` and `method` together. If an older server rejects these fields
as unknown, leave out all four and send the batch with a new `--ref`.

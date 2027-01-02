<!-- generated from https://cli.dreamlake.ai/workflows/follow.md at 0.229.0 ca54989a; do not edit -->

# Watch and control a run

Follow a run from the terminal, or send a request to the program behind it. In
these examples `grasp-bowl` is the workflow and `live_12345678` is
[one session of it](https://cli.dreamlake.ai/workflows/concepts#read-a-workflow-address).

## Watch a run

```bash file="terminal" cli-help="workflow live"
dl workflow live list
dl workflow live list grasp-bowl
dl workflow live show grasp-bowl --session live_12345678 --json
dl workflow live watch grasp-bowl --session live_12345678
```

`watch` shows the run as it is, then each change until the run ends or you press
Ctrl+C. With `--json`, each line is a snapshot or an events object. After a
disconnect, a fresh snapshot replaces the previous state.

Use `list --page 1 --page-size 20` to page through workflows (maximum 50).

## Send a request

Each command sends a request. The program must listen for it and answer. Until
then it stays at **sent**. Omit `--node` to address the whole run. Runs that only
show the work, from `attach`, `recover` or the embr plugin, refuse these requests.

```bash file="terminal" cli-help="workflow live send"
dl workflow live send grasp-bowl --session live_12345678 \
  --node a --text "Try the rim first"
dl workflow live pause grasp-bowl --session live_12345678
dl workflow live resume grasp-bowl --session live_12345678
dl workflow live stop grasp-bowl --session live_12345678
dl workflow live export grasp-bowl --session live_12345678 --json
```

Use the same unique `--ref` to [repeat a request safely](cli-workflows-reference.md#retries-and-limits).

## Export the history

`export` reads all stored pages. By default it prints one event per line.
`--json` gives `events` and `complete`. Check `complete` before replay.
History omits heartbeats and contains references to private blobs.

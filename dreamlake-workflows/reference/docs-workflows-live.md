<!-- generated from https://docs.dreamlake.ai/workflows/live.md at 0.1.473 63f2a9bd2; do not edit -->

# Live Workflows

  A live workflow is a graph that your program builds while it runs. Python
  adds agents, their plans and their outputs, and every open canvas shows them
  at once.

Open **Workflows** at `/{namespace}/workflows` to find live sessions.
Your program runs on your machine and sends updates to DreamLake.
Use [Workflow Builder](docs-workflows.md) for versioned graph specs.

See [code and previews for every node](https://docs.dreamlake.ai/workflows/nodes).
[Follow one run through eight views](https://docs.dreamlake.ai/workflows/live/views), see
[what the colors mean](#colors) or [trace an agent swarm](https://docs.dreamlake.ai/workflows/live/swarms).

## Types of work

Use a live workflow when work has more than one step and a person wants to follow it.
These are the types of work in our examples.

| Type of work | One agent for each | What you see |
| --- | --- | --- |
| Rebuild a scene from photos | object in the photo | outlines, renders, the error of the fit, the 3D scene |
| Compare two visits to a room | object that moved | both visits in one 3D space, distances |
| Fit a shape in many steps | shape | pictures that change, a curve with its target |
| Agent swarm on a software release | repository or service | who gave work to whom, pull requests, test results |
| Design study | alternative | stills of each alternative, the choice and its reason |
| Review and acceptance | area to examine | a list of checks, defects, questions to a person |
| Recover a past session | agent in the transcript | the order of the work, and approved pictures |

For these tasks, a simpler tool may fit better.

- The program has one short step. Print the result.
- The graph must run again on a schedule. Use a [WorkflowSpec](docs-workflows.md).
- You compare many training runs by their numbers. Use a Dash.

## Start a session

Install `dreamlake` 0.74.0 or later with Python 3.11 or later.
Sign in with `dl login`. The [Python guide](https://py.dreamlake.ai/workflow)
shows a complete example without images. To use TypeScript, the CLI
or MCP, see [Stream a run](https://docs.dreamlake.ai/workflows/stream).

```python
import dreamlake.workflow as wf

with wf.session("desk", namespace="acme") as s:
    print(s.url)
    photo = s.input("Photo", images=["desk.jpg"])
    planner = s.agent("Planner", intent="Split the photo into objects", input=photo)
    planner.plan(["Outline the objects", "Start the agents"])

    with planner.doing("Outline the objects", focus=photo):
        outline = wf.polygon([(0.2, 0.3), (0.4, 0.3), (0.3, 0.6)], "mug")
        found = planner.segments("desk.jpg", [outline])

    with planner.doing("Start the agents"):
        mug = planner.spawn("Mug", intent="Rebuild the mug", input=found)
    mug.residual(0.8, target=0.01)
    mug.tell(planner, "The handle is hidden.")
    mug.done()
    planner.done()
    s.flush()
```

The workflow is created if it does not exist. Each session is one run of it, and
the page `/{namespace}/workflows/{name}` opens the newest one.
Save the URL printed by the example to reopen that exact session with
`?session=live_…`. Replace `acme` with a namespace you can write to and
`desk.jpg` with a local image you can share.

The following examples use the same handles inside the session before
calling `done()`. Replace sample functions such as `draw` with your own code.

## Stages of one session

A release manager reads the changes, checks the tests for the parts at risk,
then weighs user feedback. Each step needs what the previous step learned.
Give each objective its own agent node and use the same session name for all
three. Your program keeps the context between calls.

The stages share one dashed block. One stage shows as a card, and the others are
small squares under it. The card is the stage that needs a person, or else the one
that works, the one that failed, or the last result.

![The Release manager block shows the Weigh feedback stage as a card, with two small squares for Read changes and Check tests under it.](https://docs.dreamlake.ai/workflows/stages.png)

- Point at a square to see the name, state and newest picture of its stage.
- Click a square to bring its stage to the place of the card.
- Use the button on the dashed line to open the block sideways and see every stage.

Use `dreamlake` 0.75.0 or later for Python or `@dreamlake/dreamlake-cli`
0.223.0 or later for TypeScript. In an open session named `run`, declare
the stages in order before work starts so readers can see what comes next.

```python
changes = run.input("Merged changes")
tests = run.input("Test runs")
feedback = run.input("User feedback")
read = run.agent("Read changes", stage_of="Release manager", input=changes)
check = run.agent("Check tests", stage_of="Release manager", input=tests)
answer = run.agent("Weigh feedback", stage_of="Release manager", input=feedback)
```

```ts
const changes = run.input("Merged changes")
const tests = run.input("Test runs")
const feedback = run.input("User feedback")
const stageOf = "Release manager"
const read = run.agent("Read changes", { stageOf, input: changes })
const check = run.agent("Check tests", { stageOf, input: tests })
const answer = run.agent("Weigh feedback", { stageOf, input: feedback })
```

Python sends `stage_of` as `stageOf`. Use 1 to 80 characters after trimming.
Set `stageOf` to `null` in a node update to clear it. The canvas draws the
context between stages automatically. An optional `inherits` edge can label
what passes between them.

The block takes its status from the stages. An open question on **Check tests**
makes the block show **needs a person**. Independent calls, such as translating
the notes into several languages, get separate agents without `stageOf`.

## What you can show

| To show | Call |
| --- | --- |
| Intent and input | `session.agent(name, intent=…, input=…)` |
| Current action | `with agent.doing(text, skill=…, focus=node)` |
| Future actions | `agent.plan([…])` |
| Relations between agents | `agent.spawn(…, inherits=True)`, `session.connect(a, b, "depends")` |
| Outputs | `agent.image`, `marks`, `segments`, `selection`, `compare`, `data` |
| Residual error, on a log scale | `agent.residual(value, target=…)` |
| Messages between agents | `agent.tell(other, text)` |
| Search results | `session.search(query, images, selected)` |

Images can be paths, bytes, PIL images or numpy arrays. They are private to
people who can read the workflow. Node updates queue in the background. Call `s.flush()` to
wait for delivery and surface errors. To test offline, pass
`sink=wf.MemorySink()` to `wf.session`. For a local recording, use
`sink=wf.FileSink(folder)` and protect that folder like the original inputs.

## Prompts and requests

Choose how much of a prompt to share. Omit sensitive text from all three fields. The canvas shows the summary, and
the panel of the agent opens the other two.

```python
planner.prompt(
    "Split the photo into objects. One agent for each.",
    detail="- Outline every object\n- Skip the table",
    raw=full_prompt,                                   # the exact text the model got
)
```

A request is what a person asked for. Add one yourself, or let people ask on the
canvas and answer each request with `wf.serve`. Start the server outside the example session.

```python
s.request("Rebuild this desk", images=["desk.jpg"])

def rebuild(session, request):                         # called for each request, one at a time
    agent = session.agent("Planner", input=request.node)
    agent.prompt(request.text)
    for photo in request.images:                       # PIL images; request.videos holds bytes
        agent.image(photo)
    agent.done()

wf.serve("desk", rebuild, namespace="acme")
```

Each example below the box fills in a request, **Run** sends it, and a program must listen with `wf.serve`.

In **Workflows**, set **Workflow** to `desk` to send a request to this example.
The field starts at `my-workflow`. A suggested name means someone sent a request
there before. A program may no longer be listening. If no agent answers within
ten seconds, the canvas shows how to start one.

Run one serving process per workflow to avoid picking up the same request twice. If the function raises, its session ends as
failed and the program serves the next request.

## Progress and logs

An agent card shows the name above a status icon and a word. Zoom out
and the icon stays visible. Progress and recent log lines appear below
the card. Select the card to read the plan and agent details. The session retains the latest 100
log lines per node.

```python
mug.progress(0.3, "12 of 40 photos")                   # 0 to 1
mug.log("loss 0.031", "loss 0.027")
```

## Find an agent’s results

Look below the agent for its pictures and for named chips such as **Measurements**.
Select a picture to enlarge it or a chip to inspect its contents. A very wide or
tall picture shows its middle part. Point at it to see more of it. When another
agent uses a result, follow the wire to its separate output card to see who reads it.

![The Fit the mug agent has a picture of the fitted shape and a Measurements chip below it.](https://docs.dreamlake.ai/workflows/agent-results.png)

## Outputs that change

`agent.live` adds an output that you update while the agent works. One update holds
a picture, named numbers, a short text, or all of them.

```python
render = mug.live("Render", show="film")
for step in range(0, 3000, 300):
    render.push(draw(step), step=step, psnr=score(step))
```

The card shows one row of up to four small pictures. For a longer run,
the row includes the first and newest pictures and samples the steps in
between. Click a picture to enlarge it. The counter shows its position,
such as **4 of 10**. Use the arrows to see every picture still in the run.

`show` sets the initial view in the detail panel. You can switch views there
without changing the row on the card.

| `show` | What you see |
| --- | --- |
| `latest` | The newest picture |
| `film` | A strip of pictures over time |
| `wipe` | The first picture against the newest |
| `stack` | The pictures on top of each other |
| `values` | Only the numbers |

An output keeps at most 64 updates. Above that, older ones are thinned out.

## Panels

Select a card to open its panel. A wedge connects the panel to the card.
Pan far enough to break the connection and a small drop bounces and fades.
The panel stays open. At a panel width of 440 px or more, **Progress** and
**Agent details** sit side by side when both are present.

On a single curve, **now** marks the latest value. A dashed line labeled
**target** shows the goal. Read the labels at the ends of the lines.

`dash` sets what the panel of a node shows. Give it charts, or the YAML text of a
`.dashrc`. The keys are the names that you push, or `residual`.

```python
render.dash(
    {"ctype": "line", "title": "Quality", "yKeys": ["psnr"], "target": 30},
    {"ctype": "image", "show": "wipe"},
    {"ctype": "html", "html": "<h4>Setup</h4><p>Two cameras, <mark>one light</mark></p>"},
)
```

| `ctype` | Shows | Fields |
| --- | --- | --- |
| `line` | Numbers over steps or time | `yKeys`, `xKey` (`step`, `time`), `scale` (`linear`, `log`), `yLabel`, `target` |
| `image` | The pictures of this node, or of the node in `from` | `from`, `limit`, `show` (`grid`, `latest`, `film`, `wipe`, `stack`) |
| `metrics` | The newest number of each key | `keys` |
| `table` | Names and values | `rows` |
| `log` | The log of the node | `limit` |
| `html` | Text that you format | `html`, up to 8,000 characters |

Every chart also takes `title`, `nCols` and `nRows`. HTML is limited to text,
lists, tables, `details`, `progress`, `meter` and figures. Scripts, styles, links
and forms are dropped.

## Connections

```python
edge = s.connect(found, mug, "input", cable="objects")
edge.state("running")                                  # None gives the choice back to the canvas
```

Connections with the same `cable` run as one ribbon. `state` is `idle`, `queued`,
`running`, `stalled`, `ok` or `error`. Without it, the canvas uses the state of both ends. See [Colors](#colors).

A message between two agents travels as a short stroke along their connection.

Between its two clips, a wide ribbon is drawn as one thin rope. Drag a clip along
the wires to move the point where they come together. This browser remembers the
position for this run. Moving a clip leaves the connections and everyone else’s view unchanged. You can also
focus a clip and use the arrow keys. Press **Home** or double-click to reset it.

## 3D spaces

`agent.space` shows measured points, cameras and objects in one scene. Units are
metres, and Z points up.

```python
room = mug.space(
    title="Room",
    layers=[wf.layer("Scan", points, colors=colors)],  # N x 3 arrays, or the bytes of a GLB
    cameras=[wf.camera((0, -2, 1.5), rotation, fov=60, image="desk.jpg")],
    objects=[wf.item("mug", center=(0.1, 0.2, 0.8), size=(0.09, 0.09, 0.1), error=0.004)],
)
mug.space(into=room, layers=[wf.layer("Scan", more_points)])     # replaces what the space shows
```

`rotation` is the 3 x 3 camera-to-world matrix, or a quaternion `x y z w`. A layer
holds at most 4 MB, which is about 250,000 points.

Open the 3D result and search the tree on the left for a part. Click its
eye to hide it, or drag down the eyes to hide several parts at once.
Drag again from a hidden part to show them. Select an object to frame it
in the scene. Other names appear as plain text. In a wide view, look
under **From above** on the right for the map.

## Colors

Read the word and icon on an agent card to tell whether it is waiting, working,
blocked, finished or failed. Blue marks active work. A small green check marks completion.
An agent whose heartbeat goes quiet can also appear as **away**.

| State | Card | Wire |
| --- | --- | --- |
| waiting | neutral | neutral, dashed |
| working | blue | blue, moves |
| needs a person | amber | amber, ends in a pause |
| failed | red | red, ends in a cross |
| done | neutral, with a green check | neutral, solid |

Cards carry the state. A wire has a color only while something happens on it.

**Animation (web):** a small run from start to end. Working cards and the wires that feed them are blue. When all is done, the graph is neutral with small green checks.

### Match wires to their endpoints

- A wire never has a color that neither of its ends has.
- A finished run is neutral. Green is only the small check.

### People and data series

An avatar, a cursor and a message have the color of an agent or a person. Curves have colors for data. These
colors are never a state color. Agents and people also have a name, and each curve has its own dash.

**Picture (web):** the colors of agents and people, and four curves with four dash patterns.

You do not set colors. Report what happens, and the canvas shows it. If you set the state of a connection,
the wire shows a color only if one of its ends has that state.

## People at the canvas

If a run only mirrors a session, stopping it on the canvas cannot stop
the agent. On servers that support `control`, a writer can disable requests
to the program by sending this event to the run.

```json
{"op":"session","at":1780000000000,"control":false}
```

While the snapshot has `control: false`, the server refuses the whole batch
if it includes a control such as Stop, a message or an answer to an agent's
question. HTTP returns 409 `not_controllable`. The socket returns `refused`.

Only `approve` and `reject` acts targeting an output with an open review can
still succeed. The program that opened the review waits for the answer.
The usual review permissions and rejection comment requirement apply.
Answered and withdrawn reviews keep their existing errors. Canvas comments
are unaffected.

Send a session event with `control: true` to remove the field and allow acts
again. A snapshot without the field allows acts. Omitting `control` from a
session event leaves the setting unchanged. History records both changes.

On a controllable run, select an agent and use its message box to send it a
question. The **Pause**,
**Resume** and **Stop** buttons apply to the whole run. **Sent** means the
server recorded the request. **Seen** means the program has acknowledged it.
**Done** requires confirmation from the program. A handler can also refuse a request.

Controls are cooperative. Each `with agent.doing(...)` checks for a pause or
stop before the step. In a long operation, call `s.checkpoint()` between units
of work. A pause blocks there until resume. Stop raises `wf.Stopped`. Let it
leave the session context to record the run as `killed`. A running model call
can finish before your program reaches the next checkpoint.

```python
for step in steps:
    s.checkpoint()                     # waits while the session is paused, raises wf.Stopped after a stop
    ...

answer = planner.ask("Use the left gripper?")          # waits for approve, reject or a message
if answer.approved: ...                                # answer.text, answer.by

for message in planner.inbox(timeout=0):               # messages to this agent; without a timeout it waits
    message.done("On it")

@s.on("prompt")                                        # also "retry", "attach", "message", "stop", …
def changed(act):
    restart(act.node, act.fields["prompt"])            # returns: done; raises: refused, with the reason
```

## Request a decision on an output

Finish the result, its logs and incoming connections before submission. Existing
connections stay fixed. You can always add outgoing connections to use the result
as an input or source, even after rejection or withdrawal. A writer signed in through the browser can
approve it or reject it with a comment. A new version gets a new output ID,
so the rejected version remains visible. On the canvas, choose the check mark
to approve. Choose the cross, type a comment and send it to reject.
See [Review by a person](https://docs.dreamlake.ai/workflows/nodes#review-by-a-person). A command-line
login cannot decide.

Only a browser writer on the canvas socket can answer or remove a submitted
output, even at session end. If disconnected, keep the comment and retry after
reconnecting. A browser writer can remove an agent with its reviewed outputs
in one batch. Removed IDs stay retired and late answers are refused.

A submission can include its incoming edges in the same batch in either order.
New outgoing edges must carry work forward. The server refuses `reviews` from
a submitted output and paths back to its maker, including through another stage
of the same agent. You can remove a downstream agent that reads the result.

Here `run` is the live session. Supply your own `revise_crop` and `publish_crop` functions.

```python
out = agent.image(picture)
while True:
    check = agent.review(out, question="Keep this crop?")
    if check.status == "approved":
        publisher = run.agent("Publish", input=out)
        publisher.data({"published": publish_crop(picture)}, sources=[out], final=True)
        publisher.done()
        break
    if check.status != "rejected":
        break
    picture = revise_crop(picture, check.comment)
    out = agent.image(picture, sources=[out])
```

Use `wait=False` and then `check.wait(timeout=30)` to do other work first. A timeout leaves the review open. Read it later with `check.read()`, or
withdraw a pending request with `check.withdraw()`. An ordinary agent question
can be answered in words. A message never settles an output review.

On the wire, append a separate node update to the output. An older server
will reject this update without losing earlier batches.

```json
{"op":"node","id":"crop1","at":1780000000000,"set":{"question":"Keep this crop?","review":{"status":"waiting"}}}
```

Withdraw with `set: {review: null}`. The question remains. The first accepted
approve or reject act wins. The server supplies `review.status`, any
`review.comment` and a separate `reviewAnswer` with act ID, person and epoch
milliseconds. Read the snapshot after reconnecting. History uses ordinary
act, acknowledgement and output events. See the
[output review schema](https://docs.dreamlake.ai/workflows/live-review.schema.json).
Keep credentials, private text and sensitive images out of shared results.

## Sources

```python
scans = s.source("acme/room-scans", path="trial-1/")
mapper = s.agent("Mapper", input=scans)
scans.files()                                         # [SourceFile(path, size), …]
with scans.open("poses.json") as f: ...
scans.download("data/")
```

The files are read with the login of the program. In `wf.serve`, `request.sources` holds the Sources
that the person attached.

## Resource links

Use `link` on a node or the session to point to something that already exists.
A Source node already links to its Source. Use a file path for an inline
preview, or end a folder path with `/` to open it in the browser.

```python
photo.link("source", "acme/trials#trial-1/desk.jpg", role="input")
mug.link("artifact", "acme/fit-report", role="output")
mug.link("dash", "acme/shape-fits", label="Training runs")
s.link("repo", "https://github.com/acme/reconstruction")
```

In the detail panel, select **Preview** for a Source file, artifact or Dash.
Select the link itself to open the full page. Each reader needs independent
access. A restricted resource can appear as a label with **No access**.
Use a safe label and keep credentials out of references.

Other kinds are `memo`, `bundle`, `scene`, `thread` and `url`. Web and
repository links require HTTPS. Each list holds up to 12 links.

## History

Use the playback bar to inspect earlier steps without pausing the running program.
DreamLake records changes in order, omitting heartbeats. The live canvas uses
a WebSocket and can fall back to an event stream. The history holds
up to 64 MB of events, without images. After that, the session goes on and its history ends. Sessions from
before this feature have no history.

## File it in a Project

Choose **Add to project** on the canvas and select a Project in the same
namespace. A check marks each existing attachment. Selecting a checked
Project removes that attachment. Check the audience first because Project
readers can gain access to the workflow and its stored history.

From Python pass `project="acme/my-project"` to `wf.session`. From the CLI
use the workflow database ID, which differs from the session ID.

```bash
dl workflow show desk --namespace acme --json     # the id
dl project attach my-project --namespace acme --type workflow --resource WORKFLOW_ID
```

The Project must allow you to add content and you need permission to share the workflow.

## Limits

One session holds 500 nodes, 2,000 connections, the last 200 messages and 8 MB
without images. Images and GLB layers are limited to 4 MB each and MP4 files
to 32 MB. A node retains at most 400 residual samples. Use the same step
number to add metrics to an existing frame.

### Calls and programs in live events

A `tool` node records a call. Set `of` to the agent or stage that made it.
Use `agent` for the agent a call spawned and `runs` for a `udf` node
representing one program invocation. A UDF's `source` is a filename.
On an output, `madeBy` identifies the successful call that wrote it.
Send each target in the same batch as the reference or in an earlier batch.
Removing an agent removes its calls. Removing a target clears optional links.

#### Record a function

Use a new ID for each invocation, even for repeated calls of one
function. Update that ID to finish. A bare function needs only
`kind: "udf"` and a status. A bundle method also carries all three
fields `bundle` (for example `lab/vision`), `version` (a positive snapshot
number as text, such as `"7"`, or an immutable [release tag](https://docs.dreamlake.ai/bundles/publish)
such as `"v1.0.0"`) and `method` (such as `render`). The leading `v` is
required for a tag. Moving aliases cannot identify a run. These fields describe
a call that your program runs. They grant no access. You can update one
field of an existing pin or clear all three together with `null`.

Either form accepts scalar values in `data` and one picture in `result`.
Use the same image object as one item of `output.images`. Its `src` must
be `blob:` followed by 64 lowercase hex digits. Include `width` and
`height` and optionally a `caption` of up to 4,000 characters. Check pixels
and caption for secrets. Upload a PNG, JPEG or WebP of at most 4 MiB
to this workflow first. Readers need access to this workflow to fetch it.
Clearing a picture does not erase earlier events or the uploaded file.
See the [UDF node JSON schema](https://docs.dreamlake.ai/workflows/live-udf.schema.json) for
merged nodes and the [TypeScript example](https://docs.dreamlake.ai/workflows/typescript#record-a-function).

Record call input and output only with consent. Redact both before sending
and shorten each to 4,000 characters. A denied call has no output, exit
code or program run. A stopped call can keep partial output. Anyone with
read access to the workflow can read stored events, even after a node
leaves the snapshot.

A batch accepts up to 256 events and 1 MiB. The snapshot keeps up to 300
calls within the 500 nodes. Other nodes take priority. When space runs
out, the server removes finished calls first, then working calls, then
calls with `error` status. Within each group the oldest call goes first,
using `start` when present and creation time otherwise.

The server remembers the most recently discarded call IDs, up to 2,000
IDs or 64 KiB within the 8 MiB session limit. It ignores updates and
resends for those IDs and clears links to them. An output keeps its
content even when its `madeBy` link is cleared.

Once older IDs fall off the list, the server also ignores updates without
`kind` for missing nodes and clears unresolved `madeBy`, `runs` and `agent`
links. A full resend of a forgotten call goes through the capacity check
again. At that point an incoming call can displace an existing call
only if it is at least as new. Use a fresh ID for each new call and
preserve `start` on resends.
Request Markdown can exceed 4,000 characters within the batch and session
limits.

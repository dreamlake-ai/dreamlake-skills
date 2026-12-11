# Give it a body: embedded mesh or a URDF

Two ways to get the mesh onto the skeleton. Pick one.

| | **(a) Embed the mesh** | **(b) Point at a URDF** |
|---|---|---|
| where the mesh lives | inside the `.mcap`, on `/robot` | an external `.urdf` named in the `.dreamrc` |
| `.dreamrc` binding | `geometry: ["/robot::*"]` | `models: ["…/robot.urdf"]` |
| file size | larger (carries geometry) | smaller (tf-only rollout) |
| self-contained | ✅ one file, no external dep | needs the URL reachable + link names = tf frame names |

**(a) Embed a mesh.** The MCAP reader recognizes GLB, glTF, OBJ and STL.
For embedded bytes, set the matching `ModelPrimitive.media_type`, such as
`model/obj` or `model/stl` (legacy `application/sla` also works for STL).
The bundled [MuJoCo template](../tools/render_mcap.py) applies each geom’s
local pose and exports one OBJ per body with `media_type="model/obj"`.

**(b) Reuse a URDF preset.** If DreamLake's robot registry
(`live9080/dreamlake-robots`) has your robot and its link names match your tf
frame names, skip embedding entirely — emit a tf-only MCAP and let the
`.dreamrc` load the URDF:
`models: ["https://huggingface.co/datasets/live9080/dreamlake-robots/resolve/main/g1/g1_29dof.urdf"]`.
How the viewer resolves a URDF and its package paths:
[reference/viz-dataset-viz-robots.md](../reference/viz-dataset-viz-robots.md).

Both are covered as complete, validated `.dreamrc` files in
[`assets/dreamrc/`](../assets/dreamrc/README.md).

Next: [handoff](handoff.md).

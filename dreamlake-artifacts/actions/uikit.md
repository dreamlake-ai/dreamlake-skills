# Design an artifact interface

For a new interface, implement a **Vike page in TypeScript and React with DreamLake UIKit**.
A request for an “artifact” leaves this default in effect, even for a small review tool.
Aim for a meticulously polished interface, excellent UX and a high-quality visual experience.
Honor explicit choices of style, stack and format. Preserve the design when editing.

- **Compose the page.** Make the task title the first visible text. Omit branding bars, category
  labels above the title, slogans and repeated explanations. Use spacing and alignment before
  frames and borders. Start the page and title area on `background: var(--bg)` with
  `color: var(--ink)`. Let the heading inherit both. Use UIKit tokens for panels,
  controls, focus and selection. Keep illustration colors inside the illustration.
- **Offer System, Light and Dark.** Start in System unless the reader has
  chosen an override. Use the [UIKit theme controls](https://uikit.dreamlake.ai/components/theme.md).
  Keep the choice separate from the resolved colors. In System, follow changes
  without a reload. Apply the result to the page, overlays and canvas together.
  Preserve the recorded colors of camera feeds and model materials.
- **Choose what to show.** For alternative visual items, use selectable image
  thumbnails and one active detail. Keep synchronized signals together. Use a list
  or disclosure for text records.
- **Reuse controls.** Read the [setup](https://uikit.dreamlake.ai/index.md), search the
  [component index](https://uikit.dreamlake.ai/llms.txt), and check the installed public
  package's exports and README before implementing a control. Bundle its components
  and CSS as documented. Preserve tab state and width when switching views.
- **Polish the result.** Inspect the rendered interface at desktop and narrow widths
  in both themes. Complete its main task by pointer and keyboard. Refine hierarchy,
  contrast, focus and clipping until the selection and next action are clear.
  Compare the first visible text with the main heading and remove anything above it.
  Verify the heading and its nearest painted background against the UIKit theme
  in both modes, including any header or banner wrapped around it.

## Replay and 3D views

- **Stage the first view.** Frame the subject and the area where the action
  takes place. Leave room for controls. Use [lighting and staging](../reference/viz-components-staging.md)
  to separate surfaces and ground the subject with soft shadows. Show a
  measurement grid only when the task calls for one. Check scale, line
  contrast and aliasing at typical zoom levels in both themes.
- **Fit playback to the cell.** Measure the available width and height, including
  fractional grid sizes. In a small tile, keep Play, time and a way to expand.
  Reuse [Media Transport](https://uikit.dreamlake.ai/components/media-transport.md).
  In the expanded view, add seeking, frame steps and speed. Let the reader
  open the [Waterfall](https://uikit.dreamlake.ai/components/waterfall.md)
  when there are signals or phases to inspect. Start with it folded.
- **Test the transitions.** Switch the system appearance during playback.
  Check both manual overrides, then return to System. Resize and expand a
  running tile. Verify that playback, camera and selection survive, keyboard
  commands affect only the active player, and viewer controls stay clear of
  the artifact's buttons. Repeat in the hosted frame.

## Delivery

Before delivery, locate the actual Vike page, its UIKit component imports and the
prerendered client entry. Complete missing parts unless the user chose another format.
For publication, use the [static build workflow](publish.md#static-builds).
For an explicitly requested standalone file, bundle its dependencies and check it in the sandbox.

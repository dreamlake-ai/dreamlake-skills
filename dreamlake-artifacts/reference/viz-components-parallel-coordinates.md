<!-- generated from https://viz.dreamlake.ai/components/parallel-coordinates.md at 0.39.0 931f411f; do not edit -->

# Parallel coordinates

Compare experiment settings and outcomes in one plot. Each line is a run;
its axes can mix continuous values such as learning rate with categories such
as optimizer.

## Compose a chart with a synced list

`ParallelCoordinates` renders only the chart. This example uses the existing
UIKit [zebra-list pattern](https://uikit.dreamlake.ai/style-guide/zebra-lists) alongside it. The example owns the
shared selection, hover and focus state; Viz has no list component.

```tsx file="ExperimentComparisonSpec.tsx"

const axes: ParallelCoordinatesAxis[] = [
  {
    id: "rate",
    label: "Learning rate",
    type: "continuous",
    formatValue: (v) => v.toExponential(1),
  },
  {
    id: "batch",
    label: "Batch size",
    type: "categorical",
    categories: ["32", "64", "128", "256"],
  },
  { id: "width", label: "Hidden units", type: "continuous" },
  {
    id: "optimizer",
    label: "Optimizer",
    type: "categorical",
    categories: ["SGD", "AdamW", "Adam"],
  },
  { id: "score", label: "Eval score", type: "continuous" },
];
// Synthetic fixed observations, shared by the independent list and enhanced view.
const experimentData: ParallelCoordinatesSeries[] = [
  {
    id: "run-a",
    label: "run-a",
    values: {
      rate: 0.001,
      batch: "64",
      width: 256,
      optimizer: "AdamW",
      score: 84,
    },
  },
  {
    id: "run-b",
    label: "run-b",
    values: {
      rate: 0.0002,
      batch: "128",
      width: 512,
      optimizer: "Adam",
      score: 93,
    },
  },
  {
    id: "run-c",
    label: "run-c",
    values: {
      rate: 0.008,
      batch: "32",
      width: 128,
      optimizer: "SGD",
      score: 65,
    },
  },
  {
    id: "run-d",
    label: "run-d",
    values: {
      rate: 0.004,
      batch: "256",
      width: 384,
      optimizer: "AdamW",
      score: 78,
    },
  },
  {
    id: "run-e",
    label: "run-e",
    values: {
      rate: 0.0005,
      batch: "64",
      width: null,
      optimizer: "Adam",
      score: 89,
    },
  },
  {
    id: "run-f",
    label: "run-f",
    values: {
      rate: 0.002,
      batch: "128",
      width: 192,
      optimizer: "SGD",
      score: 72,
    },
  },
];
const experiments = experimentData.map((row, i) => ({
  ...row,
  zebra: i % 2 ? "odd" : "even",
  color: Object.values(EPISODE_LINE_CHART_PALETTE)[
    i % Object.values(EPISODE_LINE_CHART_PALETTE).length
  ],
}));
const controlClass =
  "rounded px-2 py-1 text-xs hover:bg-black/[0.04] dark:hover:bg-white/[0.05] focus-visible:outline-2 focus-visible:outline-[#3388aa]";

export function ExperimentComparisonSpec() {
  const [showChart, setShowChart] = useState(true);
  const [visibleAxisIds, setVisibleAxisIds] = useState(
    axes.map((axis) => axis.id),
  );
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [hoveredId, setHoveredId] = useState<string | null>(null);
  const [focusedId, setFocusedId] = useState<string | null>(null);
  const [onlySelected, setOnlySelected] = useState(false);
  const rows = useMemo(
    () =>
      (onlySelected
        ? experiments.filter((row) => selectedIds.includes(row.id))
        : experiments
      ).map((row) => ({
        ...row,
        description: axes
          .map((axis) => `${axis.label}: ${row.values[axis.id] ?? "Missing"}`)
          .join("; "),
      })),
    [onlySelected, selectedIds],
  );
  const focus = (id: string | null) => {
    setFocusedId(id);
    if (id !== null) setHoveredId(null);
  };
  const toggle = (id: string) =>
    setSelectedIds((ids) =>
      ids.includes(id) ? ids.filter((value) => value !== id) : [...ids, id],
    );
  return (
    <div data-testid="parallel-comparison-demo" className="min-w-0 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <label className="flex items-center gap-2">
          <input
            type="checkbox"
            checked={showChart}
            onChange={(event) => setShowChart(event.target.checked)}
          />
          Show comparison chart
        </label>
        <div className="flex items-center gap-1">
          <button
            className={controlClass}
            type="button"
            onClick={() =>
              setSelectedIds(
                [...experiments]
                  .sort(
                    (a, b) => Number(b.values.score) - Number(a.values.score),
                  )
                  .slice(0, 2)
                  .map((row) => row.id),
              )
            }
          >
            Select top 2
          </button>
          <button
            className={controlClass}
            type="button"
            onClick={() => setSelectedIds([])}
          >
            Clear selection
          </button>
        </div>
      </div>
      {showChart ? (
        <>
          <fieldset className="flex flex-wrap items-center gap-x-4 gap-y-2 border-0 p-0 text-[11px]">
            <legend className="mb-2 font-medium">Visible dimensions</legend>
            {axes.map((axis) => (
              <label key={axis.id} className="flex items-center gap-1.5">
                <input
                  type="checkbox"
                  checked={visibleAxisIds.includes(axis.id)}
                  onChange={() =>
                    setVisibleAxisIds((ids) =>
                      ids.includes(axis.id)
                        ? ids.filter((id) => id !== axis.id)
                        : [...ids, axis.id],
                    )
                  }
                />
                {axis.label}
              </label>
            ))}
          </fieldset>
          <ParallelCoordinates
            title="Training sweep · 6 experiments"
            axes={axes}
            series={experiments}
            selectedIds={selectedIds}
            onSelectionChange={setSelectedIds}
            visibleAxisIds={visibleAxisIds}
            hoveredId={hoveredId}
            onHoverChange={setHoveredId}
            focusedId={focusedId}
            onFocusChange={focus}
          />
        </>
      ) : (
        <p className="rounded bg-black/[0.025] px-3 py-4 text-xs dark:bg-white/[0.035]">
          The independent list stays usable when the chart is hidden.
        </p>
      )}
      <div className="flex flex-wrap items-center justify-between gap-2 text-[11px]">
        <output aria-live="polite">
          {selectedIds.length} selected · {rows.length} shown
        </output>
        <label className="flex items-center gap-1.5">
          <input
            type="checkbox"
            checked={onlySelected}
            onChange={(event) => setOnlySelected(event.target.checked)}
          />
          Selected experiments only
        </label>
      </div>
      <section
        aria-label="Synced zebra list"
        className="border-t border-black/10 pt-3 dark:border-white/10"
      >
        <h3 className="mb-2 text-xs font-medium">Synced zebra list</h3>
        <div
          data-zebra-list
          className="flex flex-col gap-[2px]"
          role="listbox"
          aria-label="Experiments"
          aria-multiselectable="true"
        >
          {rows.map((row) => (
            <div
              key={row.id}
              role="option"
              tabIndex={0}
              aria-selected={selectedIds.includes(row.id)}
              aria-label={row.label}
              data-experiment-id={row.id}
              data-previewed={(hoveredId ?? focusedId) === row.id}
              data-zebra={row.zebra}
              title={row.description}
              className={[
                "grid grid-cols-[16px_minmax(0,1fr)_auto] items-center gap-3 px-2.5 py-1.5 rounded-[12px] font-mono text-[11.5px] text-uikit-ink",
                "bg-uikit-row-base data-[zebra=odd]:bg-uikit-row-zebra transition-[background-color,border-radius] duration-[120ms]",
                "focus-visible:outline-2 focus-visible:outline-uikit-accent focus-visible:-outline-offset-2",
                selectedIds.includes(row.id)
                  ? "bg-uikit-row-selected! data-[zebra=odd]:bg-uikit-row-selected! rounded-[10px]! text-uikit-row-selected-fg [&>span]:text-uikit-row-selected-fg [&>span]:opacity-100"
                  : (hoveredId ?? focusedId) === row.id
                    ? "bg-uikit-row-hover! data-[zebra=odd]:bg-uikit-row-hover!"
                    : "",
              ].join(" ")}
              onClick={() => toggle(row.id)}
              onPointerEnter={(event) => {
                if (event.pointerType !== "touch") setHoveredId(row.id);
              }}
              onPointerLeave={() => setHoveredId(null)}
              onFocus={() => focus(row.id)}
              onBlur={() => focus(null)}
              onKeyDown={(event) => {
                if (event.key === " " || event.key === "Enter") {
                  event.preventDefault();
                  toggle(row.id);
                }
              }}
            >
              <span
                aria-hidden="true"
                style={{ width: 12, height: 3, background: row.color }}
              />
              <span className="truncate font-medium">{row.label}</span>
              <span className="text-[9.5px] text-uikit-muted">
                Score {row.values.score}
              </span>
            </div>
          ))}
        </div>
      </section>
      <p className="text-[11px] leading-relaxed opacity-65">
        Synthetic data. run-e has no recorded hidden-unit value: its trace
        breaks at that axis. The chart and existing UIKit zebra list share
        selection, hover and keyboard focus. Axis visibility and list filtering
        preserve selection.
      </p>
    </div>
  );
}
```

Link the two views by passing the same selected IDs to the chart and rows.
Publish row hover/focus to the chart, and use the chart's preview callbacks to
highlight the matching row. The full example above also demonstrates filtering
and hiding the chart while retaining selection.

```tsx

const [selectedIds, setSelectedIds] = useState<string[]>([]);
const [hoveredId, setHoveredId] = useState<string | null>(null);
const [focusedId, setFocusedId] = useState<string | null>(null);
const toggle = (id: string) => setSelectedIds((ids) =>
  ids.includes(id) ? ids.filter((value) => value !== id) : [...ids, id],
);
const focus = (id: string | null) => {
  setFocusedId(id);
  if (id !== null) setHoveredId(null);
};

<>
  <ParallelCoordinates
    axes={axes}
    series={experiments}
    selectedIds={selectedIds}
    onSelectionChange={setSelectedIds}
    hoveredId={hoveredId}
    onHoverChange={setHoveredId}
    focusedId={focusedId}
    onFocusChange={focus}
  />
  <div className="flex flex-col gap-[2px]" role="listbox" aria-label="Experiments" aria-multiselectable="true">
    {experiments.map((row, sourceIndex) => (
      <div
        key={row.id}
        role="option"
        tabIndex={0}
        aria-selected={selectedIds.includes(row.id)}
        data-zebra={sourceIndex % 2 ? "odd" : "even"}
        className={[
          "rounded-[12px] px-2.5 py-1.5 font-mono text-[11.5px] text-uikit-ink",
          "bg-uikit-row-base data-[zebra=odd]:bg-uikit-row-zebra",
          selectedIds.includes(row.id)
            ? "bg-uikit-row-selected! data-[zebra=odd]:bg-uikit-row-selected! text-uikit-row-selected-fg"
            : (hoveredId ?? focusedId) === row.id
              ? "bg-uikit-row-hover! data-[zebra=odd]:bg-uikit-row-hover!" : "",
        ].join(" ")}
        onClick={() => toggle(row.id)}
        onPointerEnter={(event) => {
          if (event.pointerType !== "touch") setHoveredId(row.id);
        }}
        onPointerLeave={() => setHoveredId(null)}
        onFocus={() => focus(row.id)}
        onBlur={() => focus(null)}
        onKeyDown={(event) => {
          if (event.key === " " || event.key === "Enter") {
            event.preventDefault();
            toggle(row.id);
          }
        }}
      >
        {row.label}
      </div>
    ))}
  </div>
</>;
```

Pass explicit colors to keep chart and row colors stable when filtering or
sorting. Keep zebra parity attached to the source record when filtering.
Selected fill takes precedence over hover and zebra bands, using UIKit row
tokens in both themes. The shared state belongs to the parent; neither component renders the
other. Use your application's existing list selection controller when you need
range or drag selection.

## Smooth exploration of a larger comparison

Hovering or focusing a run raises its trace without moving the pointer targets.
The example toggles use UIKit’s `Checkbox`: an accent-color checkmark at rest, with the box visible on hover or keyboard focus.

Selection remains controlled by stable IDs. Traces stay fully bright at rest.
Hover or keyboard preview dims background curves to 20% opacity, close to the
16% opacity used when a visible run is selected. Selected and previewed traces
stay bright. Clearing selection and preview restores full brightness immediately;
IDs outside the visible data do not dim
the chart. Emphasis changes immediately, without a fade animation. Width and a
contrast halo distinguish the active trace. Recorded positions and
missing-value gaps update immediately, without interpolating research data.

```tsx file="DenseComparisonSpec.tsx"

const axes: ParallelCoordinatesAxis[] = [
  { id: "rate", label: "Learning rate", type: "continuous", domain: [0, 0.01] },
  {
    id: "optimizer",
    label: "Optimizer",
    type: "categorical",
    categories: ["SGD", "Adam", "AdamW"],
  },
  {
    id: "batch",
    label: "Batch",
    type: "categorical",
    categories: ["32", "64", "128"],
  },
  { id: "score", label: "Score", type: "continuous", domain: [0, 100] },
  { id: "hours", label: "Hours", type: "continuous", domain: [0, 24] },
];
// Synthetic demonstration records, not measured research results.
const experiments: ParallelCoordinatesSeries[] = Array.from(
  { length: 100 },
  (_, i) => ({
    id: `sweep-${i}`,
    label: `Run ${i + 1}`,
    values: {
      rate: (((i * 17) % 100) + 1) / 10000,
      optimizer: ["SGD", "Adam", "AdamW"][i % 3],
      batch: ["32", "64", "128"][Math.floor(i / 3) % 3],
      score: i % 17 === 0 ? null : 40 + ((i * 23) % 60),
      hours: 1 + ((i * 7) % 23),
    },
  }),
);

export function DenseComparisonSpec() {
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  return (
    <div data-testid="parallel-dense-demo" className="min-w-0 space-y-3">
      <p className="text-xs opacity-65">
        100 synthetic runs. Move across traces, or Tab through runs and press
        Space to select. Escape dismisses the preview. Open an axis label to
        configure its scale. The plot fits the available width.
      </p>
      <button
        type="button"
        className="rounded border border-black/15 px-2 py-1 text-xs dark:border-white/15"
        onClick={() => setSelectedIds([])}
      >
        Clear selection
      </button>
      <ParallelCoordinates
        title="Synthetic training sweep · 100 runs"
        axes={axes}
        series={experiments}
        selectedIds={selectedIds}
        onSelectionChange={setSelectedIds}
      />
    </div>
  );
}
```

In this chart-only example, use Tab to focus a trace, Space or Enter to toggle
it, and Escape to dismiss its preview. Pointer hover takes precedence over a
focused trace; moving away restores the focused trace. Touch users can tap
traces and axis labels. Set `minAxisSpacing`
when you want a horizontally scrollable plot. Hovering never selects a run. Keep `axes` and `series` references
stable when their contents have not changed so cached geometry can be reused.

This example uses 100 synthetic records. For larger studies, filter the comparison
set in the host table; every run still has an SVG trace. Plot geometry is not virtualized or numerically smoothed.

## Line width and active emphasis

Runs default to **2 CSS pixels**, matching `EpisodeLineChart`. Set chart-wide
`lineWidth` or override one run with `series.width`; 1.5–3px are useful explicit
choices, with 2px the recommended starting point. Stroke widths stay in CSS
pixels when the chart resizes or scrolls, rather than scaling with SVG viewBox
units. Dense plots retain readable traces; filter the comparison set when needed.

```tsx file="LineWidthSpec.tsx"

const axes: ParallelCoordinatesAxis[] = [
  { id: "score", label: "Score", type: "continuous", domain: [0, 100] },
  { id: "hours", label: "Hours", type: "continuous", domain: [0, 24] },
  {
    id: "size",
    label: "Model",
    type: "categorical",
    categories: ["Small", "Medium", "Large"],
  },
];
const experiments: ParallelCoordinatesSeries[] = [
  {
    id: "run-a",
    label: "Run A",
    values: { score: 72, hours: 6, size: "Small" },
  },
  {
    id: "run-b",
    label: "Run B",
    values: { score: 89, hours: 18, size: "Large" },
  },
  {
    id: "run-c",
    label: "Run C",
    values: { score: 84, hours: 12, size: "Medium" },
  },
];

export function LineWidthSpec() {
  const [lineWidth, setLineWidth] = useState(2);
  const [activeWidth, setActiveWidth] = useState("auto");
  const [override, setOverride] = useState(false);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const series = useMemo(
    () =>
      experiments.map((experiment, index) => ({
        ...experiment,
        width: override && index === 0 ? 3 : undefined,
      })),
    [override],
  );
  return (
    <div data-testid="parallel-line-width-demo" className="min-w-0 space-y-3">
      <div className="flex flex-wrap items-center gap-4 text-xs">
        <label className="flex items-center gap-2">
          Line width
          <select
            aria-label="Line width"
            value={lineWidth}
            onChange={(event) => setLineWidth(Number(event.target.value))}
          >
            {[1.5, 2, 2.5, 3].map((width) => (
              <option key={width} value={width}>
                {width}px
              </option>
            ))}
          </select>
        </label>
        <label className="flex items-center gap-2">
          Active width
          <select
            aria-label="Active width"
            value={activeWidth}
            onChange={(event) => setActiveWidth(event.target.value)}
          >
            <option value="auto">Auto · 1.65×</option>
            <option value="3">3px floor</option>
            <option value="4">4px floor</option>
          </select>
        </label>
        <label className="flex items-center gap-2">
          <input
            type="checkbox"
            checked={override}
            onChange={(event) => setOverride(event.target.checked)}
          />
          Run A: 3px override
        </label>
      </div>
      <ParallelCoordinates
        title="Line width · three synthetic runs"
        axes={axes}
        series={series}
        lineWidth={lineWidth}
        activeLineWidth={
          activeWidth === "auto" ? undefined : Number(activeWidth)
        }
        selectedIds={selectedIds}
        onSelectionChange={setSelectedIds}
      />
      <p className="text-xs opacity-65">
        Hover or focus a run to preview it. Select a run to keep its emphasis.
        Width controls change only presentation; recorded values and stable
        pointer targets stay the same.
      </p>
    </div>
  );
}
```

```tsx
<ParallelCoordinates
  axes={axes}
  series={[
    { ...runA, width: 3 }, // Per-run override.
    runB, // Inherits 2px.
  ]}
  lineWidth={2}
  activeLineWidth={4}
  selectedIds={selectedIds}
  onSelectionChange={setSelectedIds}
/>
```

Hovered, focused and selected runs use 1.65 times their resolved base width by
default. Set `activeLineWidth` for an explicit CSS-pixel width: the final width
is `max(baseWidth, activeLineWidth)`, so activation cannot thin a wider run.
The example's 3px Run A becomes 4px when active. Selection and hover still use
stable IDs and pointer targets; a wider painted stroke does not move those targets.

A zero base width hides the stroke even when active, while recorded values,
isolated recorded point markers and experiment controls remain available. Negative or non-finite per-run widths
inherit the chart width; an invalid chart width falls back to 2px, and an invalid
active width uses the automatic multiplier. Line widths never alter axis domains,
recorded positions or missing-value gaps.

## Curves, padding and axis values

Smooth connectors (`curve="smooth"`) use the original Vuer parallel-axis
Catmull–Rom curve with tension **0.5**. Two connected points use a straight
segment; three or more use cubic Bézier segments through the exact recorded
axis positions. Missing values split the trace into separate connected runs.
The curve can overshoot between axes; those connectors are not additional
measurements. Set `curve="linear"` for straight segments. Hover and focus update immediately
without fades or animated geometry. Neither style creates observations or
numerically smooths research data.

The control points match Vuer's [`generateSmoothPath`](https://github.com/vuer-ai/vuer-viz/blob/8a8b988f6763d079743a4e4733214900428c1b07/vuer-viz/src/charts/parallel-axis/ParallelAxis.tsx):
for a segment from `p1` to `p2`, use `c1 = p1 + (p2 - p0) / 6 * 0.5`
and `c2 = p2 - (p3 - p1) / 6 * 0.5`, duplicating the nearest endpoint
when `p0` or `p3` is absent. The formula operates on screen coordinates; it
does not alter the stored observations, domains or ticks.

```tsx
// Default: original Vuer curve and immediate hover feedback.
<ParallelCoordinates axes={axes} series={series} />
// Optional straight connectors, with independent explicit insets.
<ParallelCoordinates axes={axes} series={series} curve="linear" paddingLeft={17} paddingRight={39} />
```

Normal strokes default to 2px and highlights retain the proportional width contract above. The active trace
has a wider surface-colored halo; `activeHaloColor` matches a custom host surface
without adding a chart background.

Both `paddingLeft` and `paddingRight` default to **0**. The first and last axes
sit at the edges of the available plot, including after a resize. Insets are
independent pixels and clamp to fit. Labels align inward at the edges; long
labels expose their full text through the button title and accessible name.
`minAxisSpacing={112}` opts into a minimum gap and horizontal scrolling; its
zero default keeps all axes within the available width.

Hover or focus shows the raw formatted value at **every visible axis**, including
values whose points are outside the displayed limits. The full text below the
plot explains missing, nonnumeric, nonpositive-log and out-of-domain values.
`labelPlacement` is `"above"` or `"below"`; `hoverLayout` accepts `"above"`,
`"below"`, or `"auto"` (opposite the labels).

## Axis modes and custom functions

Click or tap an axis line or its label to advance to the next axis mode.
Focus its label and press Enter or Space for the same action. Hold Shift while
clicking or pressing Enter/Space to cycle backward. Custom functions
and exact limits are supplied by the caller through axis definitions or
`axisModes`.

From the default linear mode, the cycle is **linear automatic → categorical →
log automatic → linear uniform automatic → repeat**. A distinct configured/default
mode (for example, explicit limits) starts its cycle, followed by categories,
linear automatic, log automatic and linear uniform automatic. A categorical
default starts with categories followed by those numeric modes. Named
`axisModeOptions` follow the built-ins; duplicate effective modes are skipped. Log is skipped when there are no positive numeric values;
wholly nonnumeric axes omit numeric modes unless a caller's `numericValue`
accessor supplies numeric positions.

```tsx file="AxisModesSpec.tsx"

const axes: ParallelCoordinatesAxis[] = [
  { id: "rate", label: "Learning rate", type: "continuous" },
  {
    id: "batch",
    label: "Batch",
    type: "categorical",
    categories: ["32", "64", "128"],
  },
  {
    id: "optimizer",
    label: "Optimizer",
    type: "categorical",
    categories: ["SGD", "Adam", "AdamW"],
  },
  {
    id: "score",
    label: "Score",
    type: "continuous",
    formatValue: (v) => `${v}%`,
  },
  { id: "hours", label: "Hours", type: "continuous" },
];
const series: ParallelCoordinatesSeries[] = [
  {
    id: "a",
    label: "Synthetic A",
    values: {
      rate: 0.001,
      batch: "32",
      optimizer: "SGD",
      score: 81.25,
      hours: 0,
    },
  },
  {
    id: "b",
    label: "Synthetic B",
    values: {
      rate: 0.01,
      batch: "128",
      optimizer: "AdamW",
      score: 93.75,
      hours: 12,
    },
  },
  {
    id: "c",
    label: "Synthetic C",
    values: {
      rate: 0.0001,
      batch: "64",
      optimizer: "Adam",
      score: 76.5,
      hours: 8,
    },
  },
  {
    id: "d",
    label: "Synthetic D",
    values: {
      rate: 0.003,
      batch: "64",
      optimizer: "AdamW",
      score: null,
      hours: 3,
    },
  },
];
const strategies: ParallelAxisModeOption[] = [
  {
    id: "sqrt",
    label: "Square root + function limits",
    mode: {
      type: "continuous",
      domain: ({ extent }) => [0, Math.max(1, extent?.[1] ?? 1)],
      scale: {
        label: "Square root",
        transform: Math.sqrt,
        inverse: (v) => v * v,
      },
    },
  },
  {
    id: "categories",
    label: "Reverse distinct categories",
    mode: {
      type: "categorical",
      categories: ({ values }) =>
        [
          ...new Set(
            values.filter(
              (v): v is string | number =>
                typeof v === "string" ||
                (typeof v === "number" && Number.isFinite(v)),
            ),
          ),
        ].reverse(),
    },
  },
  {
    id: "numeric-text",
    label: "Parse numeric text explicitly",
    mode: {
      type: "continuous",
      scale: "linear",
      domain: "auto",
      numericValue: (value) =>
        typeof value === "number"
          ? value
          : typeof value === "string" &&
              value.trim() !== "" &&
              Number.isFinite(Number(value))
            ? Number(value)
            : null,
    },
  },
];

export function AxisModesSpec() {
  const [modes, setModes] = useState<ParallelAxisModes>({
    score: { domain: [60, 100] },
  });
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [padding, setPadding] = useState(false);
  const [below, setBelow] = useState(false);
  const [linear, setLinear] = useState(false);
  return (
    <div data-testid="parallel-modes-demo" className="min-w-0 space-y-3">
      <p className="text-xs opacity-65">
        Synthetic records. Click an axis or its label to cycle modes. Caller
        strategies demonstrate category, domain and transform functions; exact
        limits are configured in the host.
      </p>
      <div className="flex flex-wrap gap-3 text-xs">
        <label className="inline-flex items-center gap-1.5">
          <Checkbox checked={padding} onCheckedChange={setPadding} />
          Left 20px / right 44px
        </label>
        <label className="inline-flex items-center gap-1.5">
          <Checkbox checked={below} onCheckedChange={setBelow} />
          Labels below
        </label>
        <label className="inline-flex items-center gap-1.5">
          <Checkbox checked={linear} onCheckedChange={setLinear} />
          Straight connectors
        </label>
        <button
          type="button"
          onClick={() => {
            setModes({ score: { domain: [60, 100] } });
            setSelectedIds([]);
          }}
          className="rounded border border-black/15 px-2 dark:border-white/15"
        >
          Reset example
        </button>
      </div>
      <ParallelCoordinates
        title="Axis modes and caller strategies"
        axes={axes}
        series={series}
        selectedIds={selectedIds}
        onSelectionChange={setSelectedIds}
        axisModes={modes}
        onAxisModesChange={setModes}
        axisModeOptions={strategies}
        paddingLeft={padding ? 20 : 0}
        paddingRight={padding ? 44 : 0}
        labelPlacement={below ? "below" : "above"}
        hoverLayout="auto"
        curve={linear ? "linear" : "smooth"}
      />
    </div>
  );
}
```

Axis modes keep local component state by default. To control them, pass
`axisModes` and `onAxisModesChange`; the callback receives the next complete
map keyed by axis ID. A controlled map without a callback is read-only.
`defaultAxisModes` seeds uncontrolled settings. Modes survive hiding an axis
and are scoped to this component instance; they do not write browser storage.
Caller updates to limits or strategies take effect directly.

```tsx
const [axisModes, setAxisModes] = useState<ParallelAxisModes>({
  rate: { type: "continuous", scale: "log", domain: "auto" },
  score: { domain: [60, 100] },
});

<ParallelCoordinates
  axes={axes}
  series={experiments}
  axisModes={axisModes}
  onAxisModesChange={setAxisModes}
/>;
```

Numeric mode accepts finite numbers. Strings remain categorical unless a caller
explicitly supplies `numericValue`. Log mode leaves zero and negative values as
gaps while retaining their raw readouts. A logarithmic axis with nonpositive
explicit or uniform limits reports an unavailable scale: choose positive limits
or per-axis automatic limits. Uniform mode pools the finite numeric observations
of all visible numeric axes; use it when comparing compatible units. When a uniform log axis
participates and every pooled value is positive, all uniform axes share positive
decade bounds. Nonpositive pooled values cannot be displayed on that log axis.

Automatic linear limits use the shared [Numeric axes](https://viz.dreamlake.ai/components/numeric-axis)
1/2/5 grid. Explicit bounds stay exact. An invalid explicit tuple follows that
contract's automatic fallback; a failing custom strategy reports an unavailable
axis rather than inventing positions.

Functions are first-class strategies in `ParallelAxisMode`:

```tsx
const rootScale: ParallelAxisMode = {
  type: "continuous",
  domain: ({ extent }) => [0, Math.max(1, extent?.[1] ?? 1)],
  scale: {
    label: "Square root",
    transform: Math.sqrt,
    inverse: (value) => value * value,
    // Optional ticks are raw numeric positions, not normalized fractions.
    ticks: ({ domain }) => [domain[0], domain[1] / 4, domain[1]],
  },
};
const ordered: ParallelAxisMode = {
  type: "categorical",
  categories: ({ values }) =>
    [
      ...new Set(
        values.filter((value): value is string => typeof value === "string"),
      ),
    ].reverse(),
};

<ParallelCoordinates
  axes={axes}
  series={experiments}
  axisModeOptions={[
    { id: "root", label: "Square-root strategy", mode: rootScale },
    { id: "ordered", label: "Reverse category order", mode: ordered },
  ]}
/>;
```

These caller options apply the supplied functions to geometry and ticks. `categories` receives the original axis and raw values.
`domain` and custom `ticks` receive the axis, finite numeric values, their
`extent`, and the pooled `uniformExtent`; `ticks` also receives the resolved
domain. A transform must be finite and strictly increasing throughout that
domain, with a matching inverse. Bounds, observations and supplied ticks are
validated. Keep strategy objects and data references stable between changes.
Ticks, curves, point markers and pointer hit targets all use the resolved scale;
hover descriptions continue to use the original observations and formatter.

## Data and controlled state

Define axes in display order and key each run's values by axis ID:

```tsx
const axes: ParallelCoordinatesAxis[] = [
  { id: 'rate', label: 'Learning rate', type: 'continuous' },
  { id: 'optimizer', label: 'Optimizer', type: 'categorical', categories: ['SGD', 'Adam'] },
  { id: 'score', label: 'Score', type: 'continuous', domain: [0, 100] },
]
const experiments = [{
  id: 'run-a', label: 'Run A',
  values: { rate: 0.001, optimizer: 'Adam', score: 89 },
}]
const [selectedIds, setSelectedIds] = useState<string[]>([])

<ParallelCoordinates
  axes={axes} series={experiments}
  selectedIds={selectedIds} onSelectionChange={setSelectedIds}
/>
```

Keep axis and experiment IDs unique and stable. Continuous values must be
numbers; convert numeric strings before rendering. Categorical values follow
`categories` from bottom to top.

<span id="behavior-contract" />

## Axes and missing values

Continuous axes fit finite data with [readable ticks](https://viz.dreamlake.ai/components/numeric-axis).
Set a finite, increasing `domain` for a fixed scale. Invalid domains fall back
to automatic fitting; constant and empty data still receive a finite range.

Missing or non-finite values, unknown categories, and values outside a fixed
domain break the trace. A lone valid value appears as a point. Each trace exposes its values as accessible text and supports keyboard focus.
When composing a list, supply its row descriptions from the same observations.

Wire both `selectedIds` and `onSelectionChange` to apply selection changes.
Without the callback, selection is read-only. `visibleAxisIds` filters the axes
without changing their declared order.

## Props

| Prop                               | Default                   | Meaning                                                                  |
| ---------------------------------- | ------------------------- | ------------------------------------------------------------------------ |
| `axes`, `series`                   | required                  | Stable-ID axis definitions and raw observations.                         |
| `selectedIds`, `onSelectionChange` | `[]`, absent              | Controlled experiment multi-selection.                                   |
| `hoveredId`, `onHoverChange`       | local state               | Controlled pointer preview and next-ID callback; null clears it.         |
| `focusedId`, `onFocusChange`       | local state               | Controlled keyboard preview; pointer preview takes precedence.           |
| `visibleAxisIds`                   | all                       | Visible subset, in declared axis order.                                  |
| `axisModes`, `onAxisModesChange`   | uncontrolled              | Controlled mode map and next-map callback.                               |
| `defaultAxisModes`                 | `{}`                      | Initial uncontrolled mode map.                                           |
| `axisModeOptions`                  | `[]`                      | Named caller strategies included in direct axis cycling.                 |
| `paddingLeft`, `paddingRight`      | `0`, `0`                  | Independent horizontal pixel insets.                                     |
| `minAxisSpacing`                   | `0`                       | Optional minimum pixel gap; enables horizontal scrolling when necessary. |
| `curve`                            | `"smooth"`                | Original Vuer Catmull–Rom connectors; `"linear"` uses straight segments. |
| `lineWidth`, `activeLineWidth`     | `2`, base × 1.65          | Normal and highlighted stroke widths in pixels.                          |
| `activeHaloWidth`                  | active width + 4          | Full active halo stroke width, at least the active stroke width.         |
| `activeHaloColor`                  | white / dark surface      | CSS color override for a custom host surface.                            |
| `labelPlacement`                   | `"above"`                 | Axis labels `"above"` or `"below"`.                                      |
| `hoverLayout`                      | `"auto"`                  | Values `"above"`, `"below"`, or opposite the labels.                     |
| `title`                            | `"Experiment comparison"` | Visible and accessible chart name.                                       |
| `className`                        | `""`                      | Root CSS classes.                                                        |

`ParallelAxisMode` accepts optional `type`, `scale`, `domain`, `categories` and
`numericValue` fields. `scale` is `"linear"`, `"log"`, or a
`ParallelScaleTransform`; `domain` is `"auto"`, `"uniform"`, a two-number tuple,
or a function. Categories can be a typed string/number array or a function.
All related types are exported from `@dreamlake/viz` and
`@dreamlake/viz/parallel-coordinates`.

Omit preview IDs for local chart behavior. Passing an ID (including `null`) makes that preview controlled; provide its callback to update it. Traces support Tab, Enter/Space selection, and Escape to dismiss preview without a list.

Use at least two visible axes. Brushing and axis-reordering controls are not
included. For dense studies, filter the comparison set in the host table.

### ParallelCoordinatesSeries

| Field    | Type                                                    | Default                 | Purpose                                                           |
| -------- | ------------------------------------------------------- | ----------------------- | ----------------------------------------------------------------- |
| `id`     | `string`                                                | required                | Stable experiment identity for hover and selection.               |
| `label`  | `string`                                                | required                | Visible experiment label.                                         |
| `values` | `Record<string, number \| string \| null \| undefined>` | required                | Recorded values keyed by axis ID; missing values break the trace. |
| `color`  | `string`                                                | palette                 | Optional CSS trace color.                                         |
| `width`  | `number`                                                | chart `lineWidth` (`2`) | Per-run width in CSS pixels; zero hides its stroke.               |

## Related API comparison

See the [current two-site API comparison](https://viz.dreamlake.ai/guides/api-comparison) for source-linked contracts, migration examples, intentional differences, and remaining capabilities.

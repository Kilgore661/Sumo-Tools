import assert from "node:assert/strict";
import { LEGEND_ISOLATION_CONFIG } from "../src/products/make_site89/runtime/site-refactor/ui/charts/legend.js";

import { groupedLineVisibility } from "../src/products/make_site89/runtime/site-refactor/ui/charts/generic.js";
import { renderStandingWinProbabilityPlot } from "../src/products/make_site89/runtime/site-refactor/ui/charts/standing-win-probability.js";

const artifact = {
  data_sources: [{ id: "observed" }, { id: "rating" }],
  traces: [{ x: "opponent_chii", y: "p_selected_wins", group_by: "selected_chii" }],
  provenance: {
    selected_order_field: "selected_ordinal", x_order_field: "opponent_ordinal",
  },
  x_axis: { label: "Opponent rank" },
  y_axis: { label: "Win probability", minimum: 0, maximum: 1 },
};
const rowsBySource = { observed: ["M1", "M2", "J1"].map((chii, index) => ({
  selected_chii: chii, opponent_chii: chii,
  selected_ordinal: index, opponent_ordinal: index, p_selected_wins: 0.5,
})) };
rowsBySource.rating = rowsBySource.observed.map(row => ({
  ...row,
  selected_ordinal: 2 - row.selected_ordinal,
  p_selected_wins: 0.6,
}));
const handlers = {};
const host = { on(event, callback) { handlers[event] = callback; } };
let categoryOrder;
globalThis.document = { getElementById: () => host };
globalThis.window = globalThis;
globalThis.Plotly = {
  async react(_host, traces, layout, config) {
    assert.equal(config.doubleClickDelay, LEGEND_ISOLATION_CONFIG.doubleClickDelay);
    host.data = traces;
    categoryOrder = layout.xaxis.categoryarray;
  },
  async restyle(_host, { visible }) {
    host.data.forEach((trace, index) => { trace.visible = visible[index]; });
    handlers.plotly_restyle();
  },
  relayout(_host, update) {
    categoryOrder = update["xaxis.categoryarray"];
  },
};

renderStandingWinProbabilityPlot(artifact, { division: "All" }, rowsBySource);
await Promise.resolve();
assert.equal(handlers.plotly_legenddoubleclick({ curveNumber: 2 }), false);
await Promise.resolve();
assert.deepEqual(host.data.map(trace => trace.visible), ["legendonly", "legendonly", true]);
assert.deepEqual(categoryOrder, ["J1"]);

handlers.plotly_legenddoubleclick({ curveNumber: 0 });
await Promise.resolve();
assert.deepEqual(host.data.map(trace => trace.visible), [true, "legendonly", "legendonly"]);
assert.deepEqual(categoryOrder, ["M1"]);

renderStandingWinProbabilityPlot(artifact, { division: "Makuuchi" }, rowsBySource);
await Promise.resolve();
assert.deepEqual(host.data.map(trace => trace.name), ["M1", "M2"]);
handlers.plotly_legenddoubleclick({ curveNumber: 1 });
await Promise.resolve();
assert.deepEqual(host.data.map(trace => trace.visible), ["legendonly", true]);
assert.deepEqual(categoryOrder, ["M2"]);

// A source change carries over both visible and hidden ranks by name.
renderStandingWinProbabilityPlot(artifact, { division: "All", source: "observed" }, rowsBySource);
await Plotly.restyle(host, { visible: ["legendonly", true, true] });
const rankVisibility = groupedLineVisibility(host);
renderStandingWinProbabilityPlot(artifact, {
  division: "All", source: "rating", rank_visibility: rankVisibility,
}, rowsBySource);
assert.deepEqual(host.data.map(trace => trace.name), ["J1", "M2", "M1"]);
assert.deepEqual(host.data.map(trace => trace.visible), [true, true, "legendonly"]);
assert.ok(host.data.every(trace => trace.y[0] === 0.6));
assert.deepEqual(categoryOrder, ["M2", "J1"]);

await Plotly.restyle(host, { visible: ["legendonly", "legendonly", "legendonly"] });
renderStandingWinProbabilityPlot(artifact, {
  division: "All", source: "observed", rank_visibility: groupedLineVisibility(host),
}, rowsBySource);
assert.ok(host.data.every(trace => trace.visible === "legendonly"));

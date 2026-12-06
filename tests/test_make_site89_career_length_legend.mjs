import assert from "node:assert/strict";
import { LEGEND_ISOLATION_CONFIG } from "../src/products/make_site89/runtime/site-refactor/ui/charts/legend.js";

import { renderCareerLengthPlot } from "../src/products/make_site89/runtime/site-refactor/ui/charts/career-length.js";

const artifact = { provenance: { views: {
  distribution: {
    kind: "stacked_bar", x: "years", y: ["retired", "active"],
    series_labels: ["Retired", "Active"],
  },
  pmf: { kind: "line", x: "years", y: "probability" },
} } };
const rows = {
  distribution: [{ years: 8, retired: 12, active: 5 }],
  pmf: [{ years: 8, probability: 0.2 }],
};
let host;
let plotConfig;
let legend;
globalThis.document = { getElementById: () => host };
globalThis.window = globalThis;
globalThis.Plotly = {
  async react(plot, traces, layout, config) {
    plot.data = traces;
    plotConfig = config;
    legend = layout.legend;
  },
  restyle(plot, { visible }) {
    plot.data.forEach((trace, index) => { trace.visible = visible[index]; });
  },
};

const handlers = new Map();
host = { on: (event, callback) => handlers.set(event, callback) };
renderCareerLengthPlot(artifact, { view: "distribution" }, rows);
await Promise.resolve();
assert.equal(plotConfig.doubleClickDelay, LEGEND_ISOLATION_CONFIG.doubleClickDelay);
assert.equal(legend.itemclick, "toggle");
assert.equal(legend.itemdoubleclick, false);
assert.deepEqual(host.data.map(trace => trace.name), ["Retired", "Active"]);
const isolate = handlers.get("plotly_legenddoubleclick");
for (const curveNumber of [1, 1, 0]) {
  assert.equal(isolate({ curveNumber }), false);
  assert.deepEqual(host.data.map(trace => trace.visible),
    curveNumber === 1 ? ["legendonly", true] : [true, "legendonly"]);
}

handlers.clear();
host = { on: (event, callback) => handlers.set(event, callback) };
renderCareerLengthPlot(artifact, { view: "pmf" }, rows);
await Promise.resolve();
assert.equal(host.data.length, 1);
assert.equal(handlers.size, 0);

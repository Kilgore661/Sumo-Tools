import assert from "node:assert/strict";
import { LEGEND_ISOLATION_CONFIG } from "../src/products/make_site89/runtime/site-refactor/ui/charts/legend.js";

import { renderCareerComparisonsPlot } from "../src/products/make_site89/runtime/site-refactor/ui/charts/career-comparisons/plot.js";
import { careerComparisonsState } from "../src/products/make_site89/runtime/site-refactor/ui/charts/career-comparisons/state.js";

const artifact = { provenance: {} };
const data = { points_by_rikishi: {
  "1": [["2020/01", "Alpha", "M1e", 1600]],
  "2": [["2020/01", "Beta", "M2w", 1500]],
} };
const handlers = new Map();
const host = {
  classList: { toggle() {} },
  querySelector: () => null,
  on: (event, callback) => handlers.set(event, callback),
};
let plotConfig;
const eyes = ["1", "2"].map(id => ({ dataset: { rikishiVisibleId: id } }));
globalThis.document = {
  getElementById: id => id === "career-comparisons-chart" ? host : null,
  querySelector: () => ({ querySelectorAll: () => eyes }),
};
globalThis.window = globalThis;
globalThis.Plotly = {
  async react(_host, traces, _layout, config) {
    host.data = traces;
    plotConfig = config;
  },
  restyle(_host, { visible }) {
    host.data.forEach((trace, index) => { trace.visible = visible[index]; });
    handlers.get("plotly_restyle")();
  },
  purge() { handlers.clear(); },
};

for (const skill of ["rating", "chii", "both"]) {
  const state = { skill, x_base: "date", log: false };
  careerComparisonsState.selectedRikishiIds = ["1", "2"];
  careerComparisonsState.hiddenRikishiIds = [];
  renderCareerComparisonsPlot(artifact, state, data);
  await Promise.resolve();
  assert.equal(plotConfig.doubleClickDelay, LEGEND_ISOLATION_CONFIG.doubleClickDelay);
  assert.equal(host.data.length, skill === "both" ? 4 : 2);
  assert.equal(handlers.get("plotly_legenddoubleclick")({ curveNumber: 1 }), false);
  assert.deepEqual(host.data.map(trace => trace.visible),
    skill === "both" ? ["legendonly", true, "legendonly", "legendonly"] : ["legendonly", true]);
  assert.deepEqual(eyes.map(eye => eye.checked), skill === "both" ? [true, false] : [false, true]);
  careerComparisonsState.selectedRikishiIds = [];
  renderCareerComparisonsPlot(artifact, state, data);
  assert.equal(handlers.size, 0);
}

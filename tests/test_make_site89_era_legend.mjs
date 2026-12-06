import assert from "node:assert/strict";
import { LEGEND_ISOLATION_CONFIG } from "../src/products/make_site89/runtime/site-refactor/ui/charts/legend.js";

import { renderStackedBarPlot } from "../src/products/make_site89/runtime/site-refactor/ui/charts/generic.js";

let host;
let handler;
globalThis.document = { getElementById: () => host };
globalThis.window = globalThis;
globalThis.Plotly = {
  async react(plot, traces, layout, config) {
    plot.data = traces;
    assert.equal(config.doubleClickDelay, LEGEND_ISOLATION_CONFIG.doubleClickDelay);
    assert.equal(layout.legend.itemclick, "toggle");
    assert.equal(layout.legend.itemdoubleclick, false);
  },
  restyle(plot, { visible }) {
    plot.data.forEach((trace, index) => { trace.visible = visible[index]; });
  },
};

for (const [id, groupBy, groups, x] of [
  ["banzuke_division_by_era", "division", ["Makuuchi", "Juryo"], "era"],
  ["makuuchi_rank_by_era", "era", ["1989-1998", "1999-2008"], "rank"],
]) {
  host = { on: (_event, callback) => { handler = callback; } };
  renderStackedBarPlot({
    id,
    data_binding: { sources: ["data"] },
    traces: [{ kind: "stacked_bar", x, y: "count", group_by: groupBy }],
    x_axis: { order_values: [] },
    y_axis: {},
    provenance: {},
  }, { data: groups.map(group => ({ [groupBy]: group, [x]: "label", count: 10 })) });
  await Promise.resolve();
  assert.deepEqual(host.data.map(trace => trace.name), groups);
  for (const index of [1, 1, 0]) {
    assert.equal(handler({ curveNumber: index }), false);
    assert.deepEqual(host.data.map(trace => trace.visible),
      index === 1 ? ["legendonly", true] : [true, "legendonly"]);
  }
}

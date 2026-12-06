// Legend interaction policy for the site's multi-trace Plotly charts.
import { PLOTLY_CONFIG } from "./shared.js";

// Plotly also waits this long before committing a single legend click.
const LEGEND_ISOLATION_CONFIG = { ...PLOTLY_CONFIG, doubleClickDelay: 500 };
const LEGEND_BEHAVIOR = { itemclick: "toggle", itemdoubleclick: false, groupclick: "togglegroup" };
const attachedPlots = new WeakSet();

function strictLegendVisibility(traces, selectedIndex) {
  if (!Number.isInteger(selectedIndex) || selectedIndex < 0 || selectedIndex >= traces.length) {
    return null;
  }
  // A named Plotly legend group is one entry, including any companion markers.
  const group = traces[selectedIndex].legendgroup;
  return traces.map((trace, index) =>
    index === selectedIndex || (group && trace.legendgroup === group) ? true : "legendonly"
  );
}

function attachLegendIsolationHandler(host, onVisibilityChange) {
  if (!host?.on || attachedPlots.has(host)) return;
  attachedPlots.add(host);
  if (onVisibilityChange) {
    // Plotly emits restyle after its single-click toggle and after our isolation.
    host.on("plotly_restyle", () => onVisibilityChange(host));
  }
  host.on("plotly_legenddoubleclick", event => {
    const visibility = strictLegendVisibility(host.data || [], event.curveNumber);
    if (visibility) Plotly.restyle(host, { visible: visibility });
    return false;
  });
}

function purgeLegendPlot(host) {
  if (host.on) Plotly.purge(host);
  attachedPlots.delete(host);
}

export {
  LEGEND_BEHAVIOR,
  LEGEND_ISOLATION_CONFIG,
  attachLegendIsolationHandler,
  purgeLegendPlot,
  strictLegendVisibility,
};

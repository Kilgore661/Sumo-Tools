// Full-map P89 ratings, with a trace for each division.

import { LEGEND_BEHAVIOR, LEGEND_ISOLATION_CONFIG, attachLegendIsolationHandler } from "./legend.js";
import { DIVISION_COLOURS, divisionForChii } from "./division-colours.js";

const divisionLabels = ["M", "J", "Ms", "Sd", "Jd", "Jk"];
const config = { ...LEGEND_ISOLATION_CONFIG, modeBarButtonsToRemove: ["lasso2d", "select2d"] };

function renderP89Chart(data) {
  const supportText = data.support_available
    ? "Larger markers represent more banzuke appearances in the fit. Open diamonds indicate fewer than 50 appearances."
    : "Fit support is unavailable for this version of the prior.";
  return [
    '<div class="p89-chart">',
    `<p>${data.rows.length} paired chii in banzuke order. ${supportText}</p>`,
    '<p>Double-click a division in the legend to isolate it. Click a division once to toggle it. Use the Plotly controls to zoom into a particular region.</p>',
    '<div class="plotly-chart" data-p89-overview aria-label="P89 ratings for all paired chii"></div>',
    '</div>',
  ].join("");
}

async function drawP89Chart(host, artifact, data) {
  const { rows, support_available: hasSupport } = data;
  const groups = new Map(Object.keys(DIVISION_COLOURS).map(name => [name, []]));
  rows.forEach((row, index) => {
    groups.get(divisionForChii(row.rank)).push({ ...row, index });
  });
  const supports = hasSupport ? rows.map(row => Math.log1p(row.support)) : [];
  const minSupport = Math.min(...supports);
  const supportSpan = Math.max(...supports) - minSupport || 1;
  const keys = divisionLabels.filter(key => groups.get(divisionForChii(key)).length);
  const traces = keys.map(key => {
    const name = divisionForChii(key);
    const color = DIVISION_COLOURS[name];
    const points = groups.get(name);
    return {
      type: "scatter", mode: "lines+markers", name,
      x: points.map(row => row.index),
      y: points.map(row => row.rating),
      customdata: points.map(row => [row.rank, row.support]),
      line: { color, width: 1.6 },
      marker: {
        color,
        size: hasSupport ? points.map(row => 5 + 9 * (Math.log1p(row.support) - minSupport) / supportSpan) : 7,
        symbol: hasSupport ? points.map(row => row.support < 50 ? "diamond-open" : "circle") : "circle",
        line: { width: 1.2 },
      },
      hovertemplate: "<b>%{customdata[0]}</b><br>Rating %{y:.2f}"
        + (hasSupport ? "<br>Support %{customdata[1]:,.0f}" : "") + "<extra></extra>",
    };
  });

  await window.Plotly.newPlot(host, traces, {
    autosize: true,
    margin: { l: 56, r: 8, t: 32, b: 52 },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent",
    font: { color: "#dbe6fa" },
    showlegend: true,
    legend: { orientation: "v", x: 1.02, xanchor: "left", y: 1, yanchor: "top", ...LEGEND_BEHAVIOR },
    xaxis: {
      title: artifact.x_axis.label, showgrid: false, zeroline: false,
      tickmode: "array", ticktext: keys,
      tickvals: traces.map(trace => trace.x[Math.floor(trace.x.length / 2)]),
    },
    yaxis: { title: artifact.y_axis.label, automargin: true, zeroline: false, gridcolor: "#334669" },
  }, config);
  attachLegendIsolationHandler(host);
}

export { drawP89Chart, renderP89Chart };

import { PLOTLY_CONFIG, axisTitle } from "./shared.js";

function drawEloWinProbabilityChart(host) {
  const q = 400;
  const deltas = Array.from({ length: 81 }, (_, index) => -400 + index * 10);
  const probabilities = deltas.map(delta => 1 / (1 + 10 ** (-delta / q)));

  return window.Plotly.newPlot(host, [{
    type: "scatter",
    mode: "lines",
    x: deltas,
    y: probabilities,
    hovertemplate: "Rating gap %{x:+d}<br>Win probability %{y:.1%}<extra></extra>",
  }], {
    autosize: true,
    title: { text: "Elo win probability (q = 400)" },
    margin: { l: 64, r: 20, t: 44, b: 52 },
    paper_bgcolor: "transparent",
    plot_bgcolor: "transparent",
    font: { color: "#dbe6fa" },
    showlegend: false,
    xaxis: {
      title: axisTitle("Rating difference Eᵣ − Eₛ"),
      range: [-400, 400],
      dtick: 200,
      automargin: true,
      gridcolor: "#334669",
      zerolinecolor: "#334669",
    },
    yaxis: {
      title: axisTitle("Probability that r wins"),
      range: [0, 1],
      tickformat: ".0%",
      automargin: true,
      gridcolor: "#334669",
    },
  }, { ...PLOTLY_CONFIG, modeBarButtonsToRemove: ["lasso2d", "select2d"] });
}

export { drawEloWinProbabilityChart };

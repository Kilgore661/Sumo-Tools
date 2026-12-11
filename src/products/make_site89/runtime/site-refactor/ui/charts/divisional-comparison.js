import { escapeHtml } from "../../utils/html.js";
import { PLOTLY_CONFIG } from "./shared.js";

const surfaceNotes = {
  nominal: "This toy division has 42 equally spaced ratings from 2600 to 2200. The colour changes smoothly, and diagonals parallel to the centre line have the same shade throughout.",
  "november-2026": "In chii order, compare Takayasu’s row with Fujiseiun’s immediately above it. Green to the left of the diagonal means Elo-89 favours the row rikishi against someone ranked above him.",
};

function renderDivisionalComparison(data) {
  const options = data.surfaces.map(surface => (
    `<option value="${escapeHtml(surface.id)}">${escapeHtml(surface.label)}</option>`
  )).join("");
  return `<section class="divisional-surface">
    <p>Each square shows the chance that the row rikishi beats the column rikishi. Green favours the row rikishi, red favours the column rikishi, and the neutral diagonal marks 50–50. Hover over a square for the probability and rating gap.</p>
    <div class="divisional-surface-controls">
      <span><label for="divisional-surface-choice">Surface</label>
        <select id="divisional-surface-choice" data-surface>${options}</select></span>
      <span><label for="divisional-surface-order">Order</label>
        <select id="divisional-surface-order" data-order>
          <option value="rating">Elo-89 rating</option>
          <option value="chii">Chii (banzuke)</option>
        </select></span>
      <span class="divisional-surface-contours">
        <label><input type="checkbox" data-contours> Show contours (10 percentage points)</label>
        <label><input type="checkbox" data-contour-labels disabled> Label contours</label>
      </span>
    </div>
    <p data-surface-note></p>
    <div class="divisional-surface-scroll">
      <div class="plotly-chart divisional-surface-chart" data-surface-chart aria-label="Makuuchi bout-probability heat map"></div>
    </div>
  </section>`;
}

async function wireDivisionalComparison(root, data) {
  const surfaceInput = root.querySelector("[data-surface]");
  const orderInput = root.querySelector("[data-order]");
  const contoursInput = root.querySelector("[data-contours]");
  const labelsInput = root.querySelector("[data-contour-labels]");
  const note = root.querySelector("[data-surface-note]");
  const host = root.querySelector("[data-surface-chart]");

  function draw(resetOrder = false) {
    const surface = data.surfaces.find(item => item.id === surfaceInput.value);
    if (resetOrder) orderInput.value = surface.default_order;
    orderInput.disabled = surface.id === "nominal";
    labelsInput.disabled = !contoursInput.checked;
    const [first, second] = surface.rating_order.slice(1, 3).map(i => surface.rikishi[i]);
    note.textContent = surface.id === "may-1990"
      ? `Scan down the green side in rating order. The ${Math.round(first.rating - second.rating)}-point drop from ${first.shikona} to ${second.shikona} marks the end of the dark band at the top. The broad pale block farther down shows a much more closely rated part of the division.`
      : surfaceNotes[surface.id]
      || "Use the order control to compare the same ratings against the order of the banzuke.";
    return drawSurface(host, data.colorscale, surface, orderInput.value, {
      showContours: contoursInput.checked, showLabels: labelsInput.checked,
    });
  }

  surfaceInput.addEventListener("change", () => draw(true));
  orderInput.addEventListener("change", () => draw());
  contoursInput.addEventListener("change", () => draw());
  labelsInput.addEventListener("change", () => draw());
  await draw(true);
}

function drawSurface(host, colorscale, surface, order, { showContours, showLabels }) {
  const indices = surface.rikishi.map((_, i) => i);
  const positions = order === "rating" ? surface.rating_order : indices;
  const rows = positions.map(i => surface.rikishi[i]);
  const labels = rows.map(row => escapeHtml(`${row.chii} ${row.shikona}`.trim()));
  const z = positions.map(i => positions.map(j => surface.probabilities[i][j]));
  const traces = [{
    type: "heatmap", x: indices, y: indices, z, zmin: 0, zmax: 1,
    colorscale, zsmooth: false,
    customdata: rows.map((row, i) => rows.map((column, j) => {
      const gap = row.rating - column.rating;
      const ratingGap = (gap >= 0 ? "+" : "") + gap.toFixed(2);
      return [labels[i], labels[j], escapeHtml(row.shikona), ratingGap];
    })),
    hoverlabel: { align: "left" },
    hovertemplate: "%{customdata[0]} vs %{customdata[1]}<br>p(%{customdata[2]} wins ) = %{z:.1%}<br>Rating gap: %{customdata[3]}<extra></extra>",
    colorbar: {
      orientation: "h",
      tickmode: "array", tickvals: [0, 0.5, 1], tickformat: ".0%", thickness: 13,
      len: 0.5, x: 0.5, xanchor: "center", xpad: 0, y: -0.018, yanchor: "top", ypad: 0,
      title: { text: "Probability of Winning", side: "bottom", font: { size: 12 } },
    },
  }];
  if (showContours) {
    for (const [start, end] of [[0.1, 0.4], [0.6, 0.9]]) {
      traces.push({
        type: "contour", x: indices, y: indices, z, autocontour: false,
        contours: {
          start, end, size: 0.1, coloring: "none",
          showlabels: showLabels, labelformat: ".0%", labelfont: { size: 10, color: "#14221f" },
        },
        line: { color: "rgba(20, 34, 31, 0.82)", width: 1, smoothing: 0 },
        hoverinfo: "skip", showscale: false, showlegend: false,
      });
    }
  }

  const axis = {
    tickmode: "array", tickvals: indices, ticktext: labels,
    tickfont: { size: 9 }, showgrid: false, zeroline: false, fixedrange: true,
  };
  const edge = indices.length - 0.5;
  return window.Plotly.react(host, traces, {
    autosize: true,
    // Equal total margins keep the map square and centred over the legend.
    margin: { l: 102, r: 64, t: 99, b: 67, autoexpand: false },
    paper_bgcolor: "transparent", plot_bgcolor: "transparent",
    font: { color: "#dbe6fa" },
    xaxis: { ...axis, side: "top", tickangle: -55, range: [-0.5, edge] },
    yaxis: { ...axis, range: [edge, -0.5], scaleanchor: "x", scaleratio: 1, constrain: "domain" },
  }, { ...PLOTLY_CONFIG, displayModeBar: false });
}

export { renderDivisionalComparison, wireDivisionalComparison };

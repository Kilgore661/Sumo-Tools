// ContentPanel orchestration by published artifact kind.

import { contentPanel } from "../core/dom.js";
import { getRuntimeManifest } from "../core/manifest-store.js";
import { readFilterUrlState, writePanelUrl } from "../core/url-state.js";
import { fetchCsv, fetchJson, fetchText } from "../data/http.js";
import { groupedLineVisibility, renderCareerComparisonsChart, renderCareerComparisonsControls, renderCareerLengthArtifact, renderCareerLengthPlot, renderCategoryBarChart, renderCategoryBarPlot, renderFinishByChiiChart, renderFinishByChiiPlot, renderGroupedLineChart, renderGroupedLinePlot, renderOrderedPointChart, renderOrderedPointPlot, renderProspectsChart, renderProspectsControls, renderStackedBarChart, renderStackedBarPlot, renderStandingWinProbabilityChart, renderStandingWinProbabilityPlot, resolveCareerLengthView, resolveFilterValue, resolveSelectedDataSourceId, wireCareerComparisonsControls, wireProspectsControls } from "../ui/charts.js";
import { drawP89Chart, renderP89Chart } from "../ui/charts/p89-chart.js";
import { drawEloWinProbabilityChart } from "../ui/charts/elo-win-probability.js";
import { renderDivisionalComparison, wireDivisionalComparison } from "../ui/charts/divisional-comparison.js";
import { buildBashoResultsPresentationModel, renderBashoResultsPresentationTable, wireBashoResultsPresentationSorting } from "../ui/basho-results-table.js";
import { buildRatingChangesPresentationModel, renderRatingChangesPresentationTable, selectedRatingChangesEntry, wireRatingChangesPresentationSorting } from "../ui/rating-changes-table.js";
import { filterValueLabel, monthLabel, renderFilterSection, resolveBanzukeChangesDivision, resolveBashoCalendarState, resolveFilterState, resolveSelectedDataValue, resolveSelectedDivision, resolveSelectedFilterValueFromSource, resolveStandingsDivision, resolveStandingsWindow, selectedIndexEntry, selectedStandingsSource, wireFilterSection } from "../ui/filters.js";
import { hideHelpPopover } from "../ui/help.js";
import { renderFastestRisersControls } from "../ui/fastest-risers/controls.js";
import { buildFastestRisersPresentationModel } from "../ui/fastest-risers/model.js";
import { renderFastestRisersTable } from "../ui/fastest-risers/render.js";
import { wirePAPanelLayout } from "../ui/layout.js";
import { renderNotes, wireNotesPanel } from "../ui/notes.js";
import { renderTorikumiSummary, renderTorikumiTable, selectedTorikumiEntry } from "../ui/torikumi.js";
import { banzukeScanColumns, renderBanzukeChangesTable, renderGenericTable, renderIndexedTable, renderSectionedTable, renderStandingsTable, standingsRowsForState, wireTableSorting } from "../ui/tables.js";
import { escapeHtml } from "../utils/html.js";

// Dispatch a manifest-declared ContentPanel to the renderer for its PA kind.
async function renderContentPanel(panel, overrideState = null, contactOrigin = null) {
  hideHelpPopover();
  const artifactId = panel.contents.pa_panel.pa.artifact_id;
  const declaredArtifact = getRuntimeManifest().artifacts[artifactId];
  if (!declaredArtifact) throw new Error(`Unknown artifact: ${artifactId}`);
  const artifact = artifactForPAPanel(panel, declaredArtifact);
  if (artifact.id === "torikumi") {
    await renderTorikumiContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.kind === "indexed_table") {
    await renderIndexedTableContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.kind === "sectioned_table") {
    await renderSectionedTableContentPanel(panel, artifact);
    return;
  }
  if (artifact.kind === "table") {
    if (artifact.renderer === "fastest_risers_table") {
      await renderFastestRisersContentPanel(panel, artifact, overrideState);
      return;
    }
    await renderGenericTableContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.kind === "banzuke_changes") {
    await renderBanzukeChangesContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.kind === "standings") {
    await renderStandingsContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.kind === "chart") {
    await renderChartContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.kind === "prose") {
    await renderProseContentPanel(panel, artifact, contactOrigin);
    return;
  }
  throw new Error(`Unsupported artifact kind: ${artifact.kind}`);
}

// Render historical or forthcoming torikumi for the selected basho and day.
async function renderTorikumiContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const index = await fetchJson(artifact.indexed_source.index_path);
  const selectedBasho = resolveBashoCalendarState(index, state);
  state.basho_year = selectedBasho.year;
  state.basho_month = selectedBasho.month;
  const bashoEntry = selectedBasho.entry;
  const divisionIds = (index.divisions || []).map(division => division.id);
  const requestedDivision = state.division || index.default_division;
  const selectedDivision = divisionIds.includes(requestedDivision)
    ? requestedDivision
    : (divisionIds[0] || "makuuchi");
  state.division = selectedDivision;
  const selectedDay = bashoEntry
    ? selectedTorikumiEntry(bashoEntry, state.torikumi_day)
    : null;
  state.torikumi_day = selectedDay ? String(selectedDay.day) : "";
  writePanelUrl(panel.page_id, filters, state, { replace: true });

  let artifactContent = "";
  let notesContent = "";
  if (!bashoEntry) {
    artifactContent = `<p>There was no basho in ${escapeHtml(monthLabel(selectedBasho.month))} ${escapeHtml(selectedBasho.year)}</p>`;
  } else if (selectedDay) {
    const dataRoot = artifact.indexed_source.index_path.replace(/[^/]+$/, "");
    const payloadPath = bashoEntry[artifact.indexed_source.payload_path_field];
    const rows = await fetchCsv(`${dataRoot}${payloadPath.replace(/^data\//, "")}`);
    const divisionRows = rows.filter(row => (
      String(row.day) === String(selectedDay.day) && row.division_id === selectedDivision
    ));
    const division = (index.divisions || []).find(candidate => candidate.id === selectedDivision);
    const divisionLabel = division?.label || selectedDivision;
    const ratingsNote = selectedDay.ratings_cutoff
      ? `Odds use Elo89 ratings at ${escapeHtml(selectedDay.ratings_cutoff)}.`
      : "Elo89 rating cutoff is unavailable.";
    const summary = selectedDay.summaries?.[selectedDivision];
    artifactContent = [
      '<div class="artifact-title-block">',
      `<h4>${escapeHtml(divisionLabel)} Torikumi for ${escapeHtml(bashoEntry.label)}, Day ${escapeHtml(selectedDay.day)}</h4>`,
      `<p>${ratingsNote}</p>`,
      renderTorikumiSummary(summary),
      '</div>',
      renderTorikumiTable(divisionRows),
    ].join("");
    notesContent = renderNotes(artifact, state);
  }

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderFilterSection(panel.contents.filter_section, state, index),
    '<section class="pa-panel"><div class="pa-slot">',
    artifactContent,
    '</div>',
    notesContent,
    '</section></div></section>',
  ].join("");
  wireFilterSection(panel, state, renderContentPanel, index);
  if (selectedDay) wireNotesPanel();
  wirePAPanelLayout();
}
// Restrict artifact notes to the note ids owned by the current PAPanel.
function artifactForPAPanel(panel, artifact) {
  const noteIds = new Set(panel.contents.pa_panel.notes.note_ids || []);
  return {
    ...artifact,
    notes: (artifact.notes || []).filter(note => noteIds.has(note.id)),
  };
}

function renderContentSummary(summary) {
  if (!summary) return "";
  return `<h3 class="content-summary">${summary}</h3>`;
}

// Render indexed-table panels, including the specialized Basho Results table.
async function renderIndexedTableContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const index = await fetchJson(artifact.indexed_source.index_path);
  let selectedEntry = null;

  if (artifact.id === "basho_results_browser") {
    const selectedBasho = resolveBashoCalendarState(index, state);
    state.basho_year = selectedBasho.year;
    state.basho_month = selectedBasho.month;
    state.basho_date = selectedBasho.basho;
    selectedEntry = selectedBasho.entry;
    if (!selectedEntry) {
      writePanelUrl(panel.page_id, filters, state, { replace: true });
      renderNoBashoContentPanel(selectedBasho);
      return;
    }
  } else if (artifact.id === "rating_changes") {
    selectedEntry = selectedRatingChangesEntry(index, state[artifact.selector_filter_id]);
    if (!selectedEntry) {
      throw new Error("No Rating Changes data sources are available");
    }
    state[artifact.selector_filter_id] = String(selectedEntry.n);
  } else {
    selectedEntry = selectedIndexEntry(index, state[artifact.selector_filter_id]);
    state[artifact.selector_filter_id] = selectedEntry.basho;
  }

  const payloadPath = selectedEntry[artifact.indexed_source.payload_path_field];
  const dataRoot = artifact.indexed_source.index_path.replace(/[^/]+$/, "");
  const rows = await fetchCsv(`${dataRoot}${payloadPath.replace(/^data\//, "")}`);

  let filteredRows = rows;
  let presentationModel = null;
  if (artifact.id === "basho_results_browser") {
    state.division = resolveSelectedDivision(rows, state.division);
    filteredRows = rows.filter(row => row.division_id === state.division);
    presentationModel = buildBashoResultsPresentationModel({
      rows: filteredRows,
      state,
      entry: selectedEntry,
      title: bashoResultsTitle(state, selectedEntry, filters),
    });
  } else if (artifact.id === "rating_changes") {
    state.division = resolveFilterValue(filters, "division", state.division);
    filteredRows = state.division === "all"
      ? rows
      : rows.filter(row => row.division_id === state.division);
    presentationModel = buildRatingChangesPresentationModel({
      artifact,
      rows: filteredRows,
      state,
      entry: selectedEntry,
      title: ratingChangesTitle(state, selectedEntry, filters),
    });
  } else {
    state.division = resolveSelectedDivision(rows, state.division);
    filteredRows = rows.filter(row => row.division_id === state.division);
  }

  writePanelUrl(panel.page_id, filters, state, { replace: true });

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderFilterSection(panel.contents.filter_section, state, index),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    artifact.id === "rating_changes"
      ? renderRatingChangesPresentationTable(presentationModel)
      : presentationModel
      ? renderBashoResultsPresentationTable(presentationModel)
      : [
        renderArtifactTitleBlock(artifact, state, selectedEntry, filters),
        renderIndexedTable(artifact, filteredRows, state),
      ].join(""),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  wireFilterSection(panel, state, renderContentPanel, index);
  if (artifact.id === "rating_changes") {
    wireRatingChangesPresentationSorting(panel, presentationModel, renderContentPanel);
  } else if (presentationModel) {
    wireBashoResultsPresentationSorting(panel, presentationModel, renderContentPanel);
  } else {
    wireTableSorting(panel, artifact, renderContentPanel);
  }
  wireNotesPanel();
  wirePAPanelLayout();
}
function renderNoBashoContentPanel(selectedBasho) {
  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<p>There was no basho in ${escapeHtml(monthLabel(selectedBasho.month))} ${escapeHtml(selectedBasho.year)}</p>`,
    '</section>'
  ].join("");
}
// Render the Banzuke Changes panel from config and row data.
async function renderBanzukeChangesContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const config = await fetchJson(artifact.config_source.path);
  const rows = await fetchCsv(artifact.rows_source.path);
  state.division = resolveBanzukeChangesDivision(config, state.division);
  writePanelUrl(panel.page_id, filters, state, { replace: true });
  const filteredRows = rows.filter(row => row.division_id === state.division);

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderFilterSection(panel.contents.filter_section, state),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderBanzukeChangesTable(artifact, filteredRows, state, config),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  wireFilterSection(panel, state, renderContentPanel);
  if (!state.banzuke_style) {
    wireTableSorting(panel, artifact, renderContentPanel, banzukeScanColumns(state));
  }
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderSectionedTableContentPanel(panel, artifact) {
  const rowsBySource = await fetchArtifactCsvSet(artifact);
  const rows = rowsBySource[artifact.primary_source] || [];

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body content-body-no-filters">',
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderSectionedTable(artifact, rows),
    '</div>',
    renderNotes(artifact, {}),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  wireTableSorting(panel, artifact, renderContentPanel);
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderGenericTableContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section?.filters || [];
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const rows = await fetchCsv(artifact.rows_source.path);
  writePanelUrl(panel.page_id, filters, state, { replace: true });
  const contentBodyClass = filters.length ? "content-body" : "content-body content-body-no-filters";

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    `<div class="${contentBodyClass}">`,
    renderFilterSection(panel.contents.filter_section, state),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderGenericTable(artifact, rows, state),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  wireFilterSection(panel, state, renderContentPanel);
  wireTableSorting(panel, artifact, renderContentPanel);
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderFastestRisersContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const requestedState = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const data = await fetchJson(artifact.rows_source.path);
  const model = buildFastestRisersPresentationModel(data, requestedState);
  const state = model.state;
  writePanelUrl(panel.page_id, filters, state, { replace: true });

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderFastestRisersControls(model),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderFastestRisersTable(artifact, model),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>',
  ].join("");
  wireFilterSection(panel, state, renderContentPanel);
  wireTableSorting(panel, artifact, renderContentPanel);
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderProseContentPanel(panel, artifact, contactOrigin = null) {
  const html = await fetchText(artifact.path);
  writePanelUrl(panel.page_id, [], {}, { replace: true });

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body content-body-no-filters">',
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    `<article class="prose">${html}</article>`,
    '</div>',
    renderNotes(artifact, {}),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  if (contactOrigin) {
    const form = contentPanel.querySelector(".contact-form");
    form.querySelector("[data-contact-origin]").hidden = false;
    for (const [key, value] of Object.entries(contactOrigin)) {
      const input = document.createElement("input");
      input.type = "hidden";
      input.name = `origin_${key}`;
      input.value = value;
      form.append(input);
    }
  }
  await typesetMathJax(contentPanel);
  wireNotesPanel();
  wirePAPanelLayout();
  const eloProbabilityChart = contentPanel.querySelector("[data-elo-win-probability-chart]");
  if (eloProbabilityChart && window.Plotly) {
    await drawEloWinProbabilityChart(eloProbabilityChart);
  }
  const fragment = window.location.hash.slice(1);
  if (fragment) {
    let headingId;
    try {
      headingId = decodeURIComponent(fragment);
    } catch {
      return;
    }
    const target = document.getElementById(headingId);
    if (target && contentPanel.contains(target)) target.scrollIntoView();
  }
}

async function typesetMathJax(root) {
  if (!window.MathJax?.typesetPromise) return;
  await window.MathJax.typesetPromise([root]);
}
// Render the Standings panel with source, window and division filters.
async function renderStandingsContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const config = await fetchJson(artifact.config_source.path);
  state.current_num_basho = resolveStandingsWindow(config, state.current_num_basho);
  state.division = resolveStandingsDivision(config, state.division);
  const source = selectedStandingsSource(artifact, state, config);
  const rows = await fetchCsv(source.path);
  writePanelUrl(panel.page_id, filters, state, { replace: true });
  const filteredRows = standingsRowsForState(rows, state);

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderFilterSection(panel.contents.filter_section, state),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderStandingsTable(artifact, filteredRows, filteredRows, state),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  wireFilterSection(panel, state, renderContentPanel);
  wireTableSorting(panel, artifact, renderContentPanel);
  wireNotesPanel();
  wirePAPanelLayout();
}
// Dispatch chart panels to the chart-family renderer selected by artifact metadata.
async function renderChartContentPanel(panel, artifact, overrideState = null) {
  if (artifact.renderer === "divisional_comparison_surface") {
    await renderDivisionalComparisonContentPanel(panel, artifact);
    return;
  }
  if (artifact.renderer === "p89_chart") {
    await renderP89ContentPanel(panel, artifact);
    return;
  }
  if (artifact.renderer === "stacked_bar_chart") {
    await renderStackedBarChartContentPanel(panel, artifact);
    return;
  }
  if (artifact.renderer === "grouped_line_chart") {
    await renderGroupedLineChartContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.renderer === "ordered_point_chart") {
    await renderOrderedPointChartContentPanel(panel, artifact);
    return;
  }
  if (artifact.renderer === "category_bar_chart") {
    await renderCategoryBarChartContentPanel(panel, artifact);
    return;
  }
  if (artifact.renderer === "finish_by_chii_chart") {
    await renderFinishByChiiContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.renderer === "standing_win_probability_chart") {
    await renderStandingWinProbabilityContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.renderer === "career_length") {
    await renderCareerLengthContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.renderer === "career_comparisons") {
    await renderCareerComparisonsContentPanel(panel, artifact, overrideState);
    return;
  }
  if (artifact.renderer === "prospects") {
    await renderProspectsContentPanel(panel, artifact);
    return;
  }
  throw new Error(`Unsupported artifact renderer: ${artifact.renderer}`);
}

async function renderDivisionalComparisonContentPanel(panel, artifact) {
  const data = await fetchJson(artifact.data_sources[0].path);
  writePanelUrl(panel.page_id, [], {}, { replace: true });
  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body content-body-no-filters"><section class="pa-panel"><div class="pa-slot">',
    renderDivisionalComparison(data),
    '</div></section></div></section>',
  ].join("");
  await wireDivisionalComparison(contentPanel, data);
}

async function renderP89ContentPanel(panel, artifact) {
  const data = await fetchJson(artifact.data_sources[0].path);
  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body content-body-no-filters"><section class="pa-panel"><div class="pa-slot">',
    renderP89Chart(data),
    '</div></section></div></section>',
  ].join("");
  await drawP89Chart(contentPanel.querySelector("[data-p89-overview]"), artifact, data);
}

async function renderProspectsContentPanel(panel, artifact) {
  const data = await fetchJson(artifact.data_sources[0].path);
  const axis = new URLSearchParams(window.location.search).get("x") === "date" ? "date" : "age";
  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderProspectsControls(axis),
    '<section class="pa-panel"><div class="pa-slot">',
    renderProspectsChart(artifact),
    '</div>', renderNotes(artifact, {}), '</section></div></section>',
  ].join("");
  wireProspectsControls(artifact, data);
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderCareerComparisonsContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  state.skill = resolveFilterValue(filters, "skill", state.skill);
  state.x_base = resolveFilterValue(filters, "x_base", state.x_base);
  const rikishiParam = new URLSearchParams(window.location.search).get("rikishi");
  writePanelUrl(panel.page_id, filters, state, { replace: true });
  if (rikishiParam) {
    const url = new URL(window.location.href);
    url.searchParams.set("rikishi", rikishiParam);
    history.replaceState(null, "", `${url.pathname}${url.search}${url.hash}`);
  }
  const source = artifact.data_sources[0];
  const data = await fetchJson(source.path);

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderCareerComparisonsControls(state),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderCareerComparisonsChart(artifact, data),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  wireCareerComparisonsControls(panel, artifact, state, data, (targetPanel, nextState) => {
    writePanelUrl(targetPanel.page_id, filters, nextState, { replace: false });
  });
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderStandingWinProbabilityContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  state.source = resolveSelectedDataSourceId(artifact, state.source);
  state.division = resolveFilterValue(filters, "division", state.division);
  writePanelUrl(panel.page_id, filters, state, { replace: true });
  const rowsBySource = await fetchArtifactCsvSet(artifact);

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderFilterSection(panel.contents.filter_section, state),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderStandingWinProbabilityChart(artifact, state, rowsBySource),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  renderStandingWinProbabilityPlot(artifact, state, rowsBySource);
  wireFilterSection(panel, state, (targetPanel, nextState) => {
    if (nextState.division === state.division) {
      const host = document.getElementById("standing-win-probability-chart");
      nextState.rank_visibility = groupedLineVisibility(host);
    } else {
      delete nextState.rank_visibility;
    }
    return renderContentPanel(targetPanel, nextState);
  });
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderCareerLengthContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const rowsBySource = await fetchArtifactCsvSet(artifact);
  state.view = resolveCareerLengthView(artifact, state.view);
  writePanelUrl(panel.page_id, filters, state, { replace: true });

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderFilterSection(panel.contents.filter_section, state),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderCareerLengthArtifact(artifact, state, rowsBySource),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  renderCareerLengthPlot(artifact, state, rowsBySource);
  wireFilterSection(panel, state, renderContentPanel);
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderFinishByChiiContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section.filters;
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const rowsBySource = await fetchArtifactCsvSet(artifact);
  state.division = resolveSelectedDataValue(
    rowsBySource[artifact.data_binding.sources[0]] || [],
    "division",
    state.division,
    "division_id",
  );
  state.chii = resolveSelectedFilterValueFromSource(
    filters.find(filter => filter.id === "chii"),
    state,
    rowsBySource,
  );
  writePanelUrl(panel.page_id, filters, state, { replace: true });

  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body">',
    renderFilterSection(panel.contents.filter_section, state, null, rowsBySource),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderFinishByChiiChart(artifact, state, filters, rowsBySource),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  renderFinishByChiiPlot(artifact, state, rowsBySource);
  wireFilterSection(panel, state, renderContentPanel);
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderStackedBarChartContentPanel(panel, artifact) {
  const rowsBySource = await fetchArtifactCsvSet(artifact);
  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body content-body-no-filters">',
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderStackedBarChart(artifact, rowsBySource),
    '</div>',
    renderNotes(artifact, {}),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  renderStackedBarPlot(artifact, rowsBySource);
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderGroupedLineChartContentPanel(panel, artifact, overrideState = null) {
  const filters = panel.contents.filter_section?.filters || [];
  const state = overrideState || resolveFilterState(filters, readFilterUrlState(filters));
  const rowsBySource = await fetchArtifactCsvSet(artifact);
  writePanelUrl(panel.page_id, filters, state, { replace: true });
  const contentBodyClass = filters.length ? "content-body" : "content-body content-body-no-filters";
  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    `<div class="${contentBodyClass}">`,
    renderFilterSection(panel.contents.filter_section, state),
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderGroupedLineChart(artifact, rowsBySource),
    '</div>',
    renderNotes(artifact, state),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  renderGroupedLinePlot(artifact, rowsBySource, state);
  wireFilterSection(panel, state, (targetPanel, nextState) => {
    const host = document.getElementById(`${artifact.id}-chart`);
    nextState.group_visibility = groupedLineVisibility(host);
    return renderContentPanel(targetPanel, nextState);
  });
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderOrderedPointChartContentPanel(panel, artifact) {
  const rowsBySource = await fetchArtifactCsvSet(artifact);
  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body content-body-no-filters">',
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderOrderedPointChart(artifact, rowsBySource),
    '</div>',
    renderNotes(artifact, {}),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  renderOrderedPointPlot(artifact, rowsBySource);
  wireNotesPanel();
  wirePAPanelLayout();
}
async function renderCategoryBarChartContentPanel(panel, artifact) {
  const rowsBySource = await fetchArtifactCsvSet(artifact);
  contentPanel.innerHTML = [
    '<section class="content-panel">',
    `<h2 id="content-title">${escapeHtml(panel.heading.title)}</h2>`,
    renderContentSummary(panel.heading.summary),
    '<div class="content-body content-body-no-filters">',
    '<section class="pa-panel">',
    '<div class="pa-slot">',
    renderCategoryBarChart(artifact, rowsBySource),
    '</div>',
    renderNotes(artifact, {}),
    '</section>',
    '</div>',
    '</section>'
  ].join("");
  renderCategoryBarPlot(artifact, rowsBySource);
  wireNotesPanel();
  wirePAPanelLayout();
}
// Load all CSV sources declared by an artifact data binding.
async function fetchArtifactCsvSet(artifact) {
  const entries = await Promise.all(
    artifact.data_sources.map(async source => [source.id, await fetchCsv(source.path)])
  );
  return Object.fromEntries(entries);
}
function renderArtifactTitleBlock(artifact, state, entry, filters) {
  const title = artifactTitle(artifact, state, entry, filters);
  if (!title) return "";
  return [
    '<div class="artifact-title-block">',
    `<h4>${escapeHtml(title)}</h4>`,
    '</div>'
  ].join("");
}
function artifactTitle(artifact, state, entry, filters) {
  if (artifact.id !== "basho_results_browser") return "";
  return bashoResultsTitle(state, entry, filters);
}
function ratingChangesTitle(state, entry, filters) {
  const windowLabel = filterValueLabel(filters, "n", state.n) || entry.label || state.n;
  return `Latest ${windowLabel}-basho rating changes`;
}
function bashoResultsTitle(state, entry, filters) {
  const division = filterValueLabel(filters, "division", state.division) || state.division || "";
  const label = entry.label || entry.basho || "";
  if (entry.latest_day && Number(entry.latest_day) < 15) {
    return `${division} Results (Day ${entry.latest_day}) for ${label}`;
  }
  return `${division} Results for ${label}`;
}

export { renderContentPanel, renderTorikumiContentPanel, renderIndexedTableContentPanel, renderBanzukeChangesContentPanel, renderSectionedTableContentPanel, renderGenericTableContentPanel, renderFastestRisersContentPanel, renderProseContentPanel, renderStandingsContentPanel, renderChartContentPanel, renderStandingWinProbabilityContentPanel, renderCareerLengthContentPanel, renderCareerComparisonsContentPanel, renderProspectsContentPanel, renderFinishByChiiContentPanel, renderStackedBarChartContentPanel, renderGroupedLineChartContentPanel, renderOrderedPointChartContentPanel, renderCategoryBarChartContentPanel, fetchArtifactCsvSet, renderArtifactTitleBlock, artifactTitle, bashoResultsTitle, renderNoBashoContentPanel, artifactForPAPanel };

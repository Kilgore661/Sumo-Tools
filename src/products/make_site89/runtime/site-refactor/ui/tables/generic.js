// Generic indexed and sectioned table renderers.

import { escapeHtml } from "../../utils/html.js";
import { dateLikeDisplay } from "../../utils/display.js";
import {
  currentTableSortState,
  renderBashoDateLink,
  renderRatingChartLink,
  renderTableHeading,
  renderRikishiLink,
  sortRows,
  tableCellAttributes,
} from "./shared.js";

// Render a table artifact as independent section tables.
function renderSectionedTable(artifact, rows) {
  const sortState = currentTableSortState(artifact);
  return [
    '<div class="artifact-title-block">',
    `<h4>${escapeHtml(artifact.heading)}</h4>`,
    '</div>',
    '<div class="sectioned-table-grid" style="display: flex; flex-direction: row; align-items: flex-start; justify-content: center; gap: 2rem; flex-wrap: nowrap;">',
    ...artifact.sections.map(section =>
      renderTableSection(section, rows, artifact.columns || [], sortState)
    ),
    '</div>',
  ].join("");
}

function renderTableSection(section, rows, columns, sortState = null) {
  const sectionRows = sortRows(
    [...rows]
    .filter(row => String(row[section.source_field]) === String(section.source_value))
    .sort((left, right) =>
      compareValues(Number(left[section.order_by]) || 0, Number(right[section.order_by]) || 0)
    ),
    columns,
    sortState
  );
  return [
    '<section class="table-section" style="flex: 0 0 auto;">',
    '<table class="artifact-table sectioned-table">',
    '<thead>',
    `<tr><th colspan="${columns.length}">${escapeHtml(section.heading)}</th></tr>`,
    '<tr>',
    ...columns.map(column => renderTableHeading(column, sortState)),
    '</tr>',
    '</thead>',
    '<tbody>',
    ...sectionRows.map((row, index) => [
      '<tr>',
      ...columns.map(column =>
        `<td ${tableCellAttributes(column)}>${escapeHtml(cellValue(column, row, index))}</td>`
      ),
      '</tr>'
    ].join("")),
    '</tbody>',
    '</table>',
    '</section>',
  ].join("");
}

// Render a flat indexed-table artifact with filter-controlled column visibility.
function renderIndexedTable(artifact, rows, state) {
  const groups = new Map(artifact.column_groups.map(group => [group.id, group]));
  const visibleColumns = artifact.columns.filter(column => isColumnVisible(column, groups, state));
  const sortState = currentTableSortState(artifact);
  const sortedRows = sortRows(rows, visibleColumns, sortState);
  return [
    '<table class="artifact-table brb-table">',
    '<thead><tr>',
    ...visibleColumns.map(column => renderTableHeading(column, sortState)),
    '</tr></thead>',
    '<tbody>',
    ...sortedRows.map((row, index) => [
      '<tr>',
      ...visibleColumns.map(column => `<td ${tableCellAttributes(column)}>${escapeHtml(cellValue(column, row, index))}</td>`),
      '</tr>'
    ].join("")),
    '</tbody>',
    '</table>'
  ].join("");
}

// Render a flat sortable table artifact.
function renderGenericTable(artifact, rows, state) {
  const sortState = currentTableSortState(artifact);
  const visibleRows = genericRowsForState(rows, state, artifact);
  const sortedRows = sortRows(visibleRows, artifact.columns || [], sortState);
  return [
    '<div class="artifact-title-block">',
    `<h4>${escapeHtml(artifact.heading)}</h4>`,
    '</div>',
    '<table class="artifact-table generic-table">',
    '<thead><tr>',
    ...artifact.columns.map(column => renderTableHeading(column, sortState)),
    '</tr></thead>',
    '<tbody>',
    ...sortedRows.map((row, index) => [
      '<tr>',
      ...artifact.columns.map(column =>
        `<td ${tableCellAttributes(column)}>${genericCellValue(column, row, index, artifact)}</td>`
      ),
      '</tr>'
    ].join("")),
    '</tbody>',
    '</table>'
  ].join("");
}

function genericRowsForState(rows, state, artifact = null) {
  if (artifact?.id === "rikishi_bio_data") return rikishiBioRowsForState(rows, state);
  if (artifact?.id === "most_career_wins") return careerWinsRowsForState(rows, state);
  if (artifact?.id === "most_career_losses") return careerLossesRowsForState(rows, state);
  if (artifact?.id === "highest_rating") return highestRatingRowsForState(rows, state);
  if (artifact?.id === "longest_careers") return longestCareersRowsForState(rows, state);
  if (!state?.clean_only) return rows;
  return rows.filter(row => String(row.clean) === "True");
}

function rikishiBioRowsForState(rows, state) {
  if (!state?.division || state.division === "all") return rows;
  return rows.filter(row => String(row.division) === String(state.division));
}

function longestCareersRowsForState(rows, state) {
  const population = state?.show_active === false ? "non_active" : "all";
  return rows.filter(row => String(row.longest_population || "all") === population);
}

function highestRatingRowsForState(rows, state) {
  if (!state?.current_only) return rows;
  return rows.filter(row => String(row.active) === "True");
}

function careerWinsRowsForState(rows, state) {
  const includeRetired = state?.include_retired !== false;
  const suffix = state?.count_fusen_results === false ? "actual" : "all";
  const positionField = includeRetired ? `position_${suffix}` : `active_position_${suffix}`;
  return rows
    .filter(row => includeRetired || String(row.active) === "True")
    .filter(row => String(row[positionField] || "") !== "")
    .map(row => ({
      ...row,
      position: row[positionField],
      wins: row[`wins_${suffix}`],
      losses: row[`losses_${suffix}`],
      bouts: row[`bouts_${suffix}`],
      win_rate: row[`win_rate_${suffix}`],
      start: row[`start_${suffix}`],
      end: row[`end_${suffix}`],
    }));
}

function careerLossesRowsForState(rows, state) {
  const includeRetired = state?.include_retired !== false;
  const suffix = state?.count_fusen_results === false ? "actual" : "all";
  const positionField = includeRetired ? `position_${suffix}` : `active_position_${suffix}`;
  return rows
    .filter(row => includeRetired || String(row.active) === "True")
    .filter(row => String(row[positionField] || "") !== "")
    .map(row => ({
      ...row,
      position: row[positionField],
      losses: row[`losses_${suffix}`],
      wins: row[`wins_${suffix}`],
      bouts: row[`bouts_${suffix}`],
      win_rate: row[`win_rate_${suffix}`],
      start: row[`start_${suffix}`],
      end: row[`end_${suffix}`],
    }));
}

function genericCellValue(column, row, index, artifact = null) {
  if (column.id === "row_number") return escapeHtml(String(index + 1));
  if (column.id === "clean") return String(row[column.source_field || column.id]) === "True" ? "✓" : "";
  if (artifact?.id === "most_consecutive_bouts_refined" && column.id === "bouts") {
    const value = escapeHtml(row[column.source_field || column.id] || "");
    if (String(row.precision) !== "ambiguous") return value;
    const help = escapeHtml(row.uncertainty_help || "This total is a guaranteed lower bound.");
    return `<span class="help-popover" data-help="${help}" aria-label="${value} appearances: ${help}">${value}*</span>`;
  }
  if (column.id === "win_rate") {
    const value = row[column.source_field || column.id] || "";
    return value ? `${escapeHtml(value)}%` : "";
  }
  if (artifact?.id === "longest_careers" && column.id === "participation_years") {
    const value = Number(row[column.source_field || column.id]);
    return Number.isFinite(value) ? escapeHtml(value.toFixed(2)) : "";
  }
  if (column.id === "shikona") {
    return renderRikishiLink(row[column.source_field || column.id] || "", row.rikishi_id);
  }
  if (artifact?.id === "rikishi_bio_data") {
    const value = row[column.source_field || column.id];
    return value === "" || value === null || value === undefined
      ? "—"
      : escapeHtml(value);
  }
  const value = row[column.source_field || column.id] || "";
  if (artifact?.id === "highest_rating" && column.id === "date") {
    return renderBashoDateLink(value);
  }
  if (artifact?.id === "highest_rating" && column.id === "rating") {
    return renderRatingChartLink(value, row.rikishi_id);
  }
  return escapeHtml(isDateLikeColumn(column) ? dateLikeDisplay(value) : value);
}

// Apply generic column/group visibility rules from the runtime manifest.
function isColumnVisible(column, groups, state) {
  if (column.always_visible) return true;
  const group = groups.get(column.group);
  if (!group) return false;
  if (group.always_visible) {
    if (column.id === "rating" || column.id === "rating_delta") return Boolean(state.rating_context);
    return true;
  }
  if (group.controlling_filter_id) return Boolean(state[group.controlling_filter_id]);
  return false;
}

function cellValue(column, row, index) {
  if (column.id === "row_number") return String(index + 1);
  if (column.id === "previous_result") return resultWithMovement(
    row[column.source_field || column.id],
    row.previous_rank_level_movement,
  );
  return row[column.source_field || column.id] || "";
}

function isDateLikeColumn(column) {
  return ["start", "end", "first_appearance", "last_appearance"].includes(column.id);
}

function resultWithMovement(result, movement) {
  const marker = rankLevelMovementMarker(movement);
  return [result || "", marker].filter(Boolean).join(" ");
}

function rankLevelMovementMarker(value) {
  if (value === "↑" || value === "↓") return value;
  return "";
}

function compareValues(left, right) {
  const leftNumber = Number(left);
  const rightNumber = Number(right);
  if (!Number.isNaN(leftNumber) && !Number.isNaN(rightNumber)) {
    return leftNumber - rightNumber;
  }
  return String(left).localeCompare(String(right));
}

export {
  renderSectionedTable,
  renderTableSection,
  renderIndexedTable,
  renderGenericTable,
  genericRowsForState,
  rikishiBioRowsForState,
  longestCareersRowsForState,
  genericCellValue,
  isColumnVisible,
  cellValue,
  isDateLikeColumn,
  resultWithMovement,
  rankLevelMovementMarker,
};

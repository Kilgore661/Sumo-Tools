from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from src.analysis.site89.basho_results import FIELDS as BASHO_RESULTS_FIELDS
from src.products.make_site89.manifest.artifacts.standings import BASHO_RESULTS_ARTIFACT
from src.products.make_site89.manifest.filters import BRB_FILTERS


ROOT = Path(__file__).resolve().parents[1]
NODE = (
    Path.home()
    / ".cache"
    / "codex-runtimes"
    / "codex-primary-runtime"
    / "dependencies"
    / "node"
    / "bin"
    / "node.exe"
)
MODULE = (
    ROOT
    / "src/products/make_site89/runtime/site-refactor/ui/basho-results-table.js"
)
LAYOUT_MODULE = ROOT / "src/products/make_site89/runtime/site-refactor/ui/layout.js"


def test_basho_results_public_model_excludes_ratings_fit_and_nu_chii() -> None:
    assert "analysis_context" not in {item.id for item in BRB_FILTERS}
    assert "changes_context" not in {item.id for item in BRB_FILTERS}
    assert "nu_chii" not in {item.id for item in BRB_FILTERS}
    assert "nu_chii" not in {column.id for column in BASHO_RESULTS_ARTIFACT.columns}
    assert "nu_chii" not in BASHO_RESULTS_FIELDS
    assert "nu_chii_ordinal" not in BASHO_RESULTS_FIELDS
    surprise = next(item for item in BRB_FILTERS if item.id == "surprise_context")
    assert surprise.default is False
    assert surprise.url_key == "surprise"


def test_basho_results_surprise_option_renders_label_and_context() -> None:
    notes_module = MODULE.parent / "notes.js"
    note = next(note for note in BASHO_RESULTS_ARTIFACT.notes if note.id == "note_result")
    script = f"""
import {{ buildBashoResultsPresentationModel, renderBashoResultsPresentationTable }} from {json.dumps(MODULE.as_uri())};
import {{ renderNotes }} from {json.dumps(notes_module.as_uri())};

const model = buildBashoResultsPresentationModel({{
  rows: [{{
    shikona: "Test Rikishi",
    chii: "K1e",
    score: "4-1",
    surprise_label: "Exceptionally good",
    surprise_tier: "2",
    surprise_score: "2.314",
    surprise_percentile: "0.981",
    surprise_rated_fights: "5",
    surprise_latest_day: "5",
  }}, {{
    shikona: "Negative example",
    chii: "M1w",
    score: "0-5",
    surprise_label: "Astonishingly bad",
    surprise_tier: "-3",
    surprise_score: "-3.2",
    surprise_percentile: "0.001",
    surprise_rated_fights: "5",
  }}],
  state: {{
    previous_context: false,
    rating_context: false,
    surprise_context: true,
  }},
  entry: {{ latest_day: 5 }},
  title: "Makuuchi Results, May 2026",
}});
console.log(renderBashoResultsPresentationTable(model));
console.log(renderNotes({{ notes: [{json.dumps(vars(note))}] }}, {{}}));
"""
    result = subprocess.run(
        [str(NODE), "--input-type=module", "-e", script],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
        text=True,
    )
    html = result.stdout
    assert "Against Expectation" not in html
    heading_paths = re.findall(r'<th [^>]*data-column-path="([^"]+)"', html)
    assert heading_paths.index("selected.result.surprise") == heading_paths.index("selected.result.prizes") + 1
    assert 'data-basho-results-sort-path="selected.result.surprise" aria-label="Surprise"' in html
    assert "😮" in html
    assert 'title="Exceptionally good:' in html
    assert 'aria-hidden="true">!!</span>' in html
    assert 'title="Astonishingly disappointing:' in html
    assert 'aria-hidden="true">???</span>' in html
    assert "+2.31 wins versus Elo-89 expectation after 5 rated fights" in html
    assert "Fusen and non-appearances are excluded" in html
    assert 'href="prose/surprise-methodology.html"' in html
    assert "! means above expectation and ? means below expectation" in html


def test_basho_results_surprise_sort_breaks_tier_ties_by_score() -> None:
    modules = MODULE.parent / "basho-results"
    script = f"""
import {{ buildBashoResultsPresentationModel }} from {json.dumps(MODULE.as_uri())};
import {{ terminalNodes }} from {json.dumps((modules / "render.js").as_uri())};
import {{ sortBashoResultsRows }} from {json.dumps((modules / "sorting.js").as_uri())};

const model = buildBashoResultsPresentationModel({{
  rows: [
    {{ shikona: "Mudoho", surprise_tier: "1", surprise_score: "2.526" }},
    {{ shikona: "Tochimusashi", surprise_tier: "1", surprise_score: "2.613" }},
    {{ shikona: "Shosei", surprise_tier: "1", surprise_score: "2.631" }},
    {{ shikona: "Higher tier", surprise_tier: "2", surprise_score: "2.400" }},
    {{ shikona: "No measurement" }},
    {{ shikona: "Neutral", surprise_tier: "0", surprise_score: -0.5 }},
  ],
  state: {{ surprise_context: true }},
}});
const leaves = terminalNodes(model.table_spec, [], new Set(model.projection.visible_paths));
const path = "selected.result.surprise";
const orders = ["descending", "ascending"].map(direction =>
  sortBashoResultsRows(model.values, leaves, {{ path, direction }})
    .map(row => row["reference.shikona"])
);
console.log(JSON.stringify(orders));
"""
    result = subprocess.run(
        [str(NODE), "--input-type=module", "-e", script],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
        text=True,
    )
    assert json.loads(result.stdout) == [
        ["Higher tier", "Shosei", "Tochimusashi", "Mudoho", "Neutral", "No measurement"],
        ["Neutral", "No measurement", "Mudoho", "Tochimusashi", "Shosei", "Higher tier"],
    ]


def test_basho_results_hides_removed_ratings_fit_and_nu_chii_columns() -> None:
    script = f"""
import {{ buildBashoResultsPresentationModel, renderBashoResultsPresentationTable }} from {json.dumps(MODULE.as_uri())};

const model = buildBashoResultsPresentationModel({{
  rows: [{{
    shikona: "Test Rikishi",
    chii: "M13w",
    chii_ordinal: "1027002",
    rating: "1800",
    score: "5-10",
  }}],
  state: {{
    previous_context: false,
    rating_context: true,
  }},
  entry: {{ latest_day: 15 }},
  title: "Makuuchi Results, May 2026",
}});
console.log(renderBashoResultsPresentationTable(model));
"""
    result = subprocess.run(
        [str(NODE), "--input-type=module", "-e", script],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
        text=True,
    )

    assert "Ratings Fit" not in result.stdout
    assert "Elo Chii" not in result.stdout
    assert "nuChii" not in result.stdout


def test_basho_result_counts_are_centred_with_hyphen_columns() -> None:
    script = f"""
import {{ buildBashoResultsPresentationModel, renderBashoResultsPresentationTable }} from {json.dumps(MODULE.as_uri())};

const model = buildBashoResultsPresentationModel({{
  rows: [{{
    shikona: "Test Rikishi",
    previous_chii: "M1e",
    previous_result: "10-5",
    chii: "S1e",
    score: "8-6-1",
  }}],
  state: {{
    previous_context: true,
    rating_context: false,
  }},
  entry: {{ latest_day: 15 }},
  title: "Makuuchi Results, May 2026",
}});
console.log(renderBashoResultsPresentationTable(model));
"""
    result = subprocess.run(
        [str(NODE), "--input-type=module", "-e", script],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
        text=True,
    )
    html = result.stdout

    for context in ("before", "selected"):
        for count in ("wins", "losses", "absences"):
            assert re.search(
                rf'data-column-path="{context}\.result\.{count}"[^>]*'
                r'style="text-align: center;"[^>]*'
                r'data-column-role="record-count"',
                html,
            )

        assert (
            f'data-column-path="{context}.result.wins_losses_separator" '
            'style="text-align: center;" '
            'data-column-role="record-separator">-</td>'
        ) in html

    assert (
        'data-column-path="before.result.losses_absences_separator" '
        'style="text-align: center;" '
        'data-column-role="record-separator"></td>'
    ) in html
    assert (
        'data-column-path="selected.result.losses_absences_separator" '
        'style="text-align: center;" '
        'data-column-role="record-separator">-</td>'
    ) in html

    for heading in ("W", "L", "A"):
        assert f'style="text-align: center;"' in html
        assert f'>{heading}<' in html
        assert (
            'class="table-sort-width-reserver" aria-hidden="true" '
            'style="grid-area: 1 / 1; visibility: hidden; white-space: nowrap;">'
            f'{heading}</span>'
        ) in html

    assert html.count('data-column-role="record-separator">-</th>') == 4

    assert html.count("margin: 0; text-align: center;") >= 6


def test_table_width_synchronizer_allows_result_columns_to_use_intrinsic_width() -> None:
    script = f"""
import {{ minimumSyncedColumnWidth }} from {json.dumps(LAYOUT_MODULE.as_uri())};

const widths = [
  minimumSyncedColumnWidth({{ dataset: {{ columnRole: "record-count" }} }}),
  minimumSyncedColumnWidth({{ dataset: {{ columnRole: "record-separator" }} }}),
  minimumSyncedColumnWidth({{ dataset: {{}} }}),
];
console.log(JSON.stringify(widths));
"""
    result = subprocess.run(
        [str(NODE), "--input-type=module", "-e", script],
        cwd=ROOT,
        check=True,
        capture_output=True,
        encoding="utf-8",
        text=True,
    )

    assert json.loads(result.stdout) == [1, 1, 24]

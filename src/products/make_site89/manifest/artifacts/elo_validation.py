"""Elo89 winner-accuracy comparison for the research menu."""

from ...artifact_model import ChartArtifact, ChartAxis, ChartTrace, DataBinding, DataSource, Note


ELO_VALIDATION_ARTIFACT = ChartArtifact(
    id="elo_validation",
    heading="Elo89 prediction vs Banzuke Favourite",
    kind="chart",
    renderer="grouped_line_chart",
    data_binding=DataBinding(kind="csv", sources=("elo_validation_windows",)),
    data_sources=(
        DataSource(
            id="elo_validation_windows",
            label="12-basho accuracy gaps",
            path="ratings-models/ratings/elo-validation/data/elo-validation.csv",
            media_type="text/csv",
        ),
    ),
    traces=(
        ChartTrace(
            id="accuracy_gap",
            label="Elo89 accuracy edge",
            kind="scatter",
            x="end",
            y="gap_pp",
            group_by="division",
        ),
    ),
    x_axis=ChartAxis(id="x", source_field="end", label="Basho ending the window"),
    y_axis=ChartAxis(
        id="y", source_field="gap_pp", label="Elo89 accuracy edge (percentage points)",
    ),
    provenance={
        "x_axis_type": "date",
        "nticks": 12,
        "legend_title": "Division",
        "default_visible": ("Makuuchi",),
        "group_colours": {"All divisions": "#d7e0ef"},
        "group_order": (
            "All divisions", "Makuuchi", "Juryo", "Makushita", "Sandanme", "Jonidan", "Jonokuchi",
        ),
        "hover_fields": ("start", "bouts"),
        "hover_y_decimal_places": 2,
        "hover_template": (
            "<b>%{fullData.name}</b><br>%{customdata[0]} to %{x|%Y/%m}<br>"
            "Elo89 accuracy edge: %{text} pp<br>Matched bouts: %{customdata[1]:,d}<extra></extra>"
        ),
    },
    notes=(
        Note(
            id="elo_validation_window",
            applies_to=("all",),
            text=(
                "Each point averages the accuracy gaps from 12 basho with matched bouts, ending "
                "on the date shown. Each basho counts equally. Positive values favour Elo89. "
                "All divisions pools the matched bouts within each basho, including cross-division bouts."
            ),
        ),
        Note(
            id="elo_validation_scope",
            applies_to=("all",),
            text=(
                "The chart starts with January 1989 and includes represented bouts where both "
                "rules picked a winner. The latest basho may be in progress. The Elo89 entrant "
                "prior was fitted using much of the historical record, so the full series is "
                "a retrospective comparison."
            ),
        ),
    ),
)

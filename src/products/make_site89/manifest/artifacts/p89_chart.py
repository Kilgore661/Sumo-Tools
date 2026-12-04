"""Accepted Elo-89 entrant prior research chart."""

from ...artifact_model import ChartArtifact, ChartAxis, ChartTrace, DataBinding, DataSource
from ...p89_chart import P89_CHART_ID, P89_CHART_PATH, P89_CHART_TITLE


P89_CHART_ARTIFACT = ChartArtifact(
    id=P89_CHART_ID,
    heading=P89_CHART_TITLE,
    kind="chart",
    renderer="p89_chart",
    data_binding=DataBinding(kind="json", sources=("p89_prior",)),
    data_sources=(DataSource(
        id="p89_prior", label="Accepted entrant prior", path=P89_CHART_PATH,
        media_type="application/json",
    ),),
    traces=(ChartTrace(
        id="entrant_rating", label="Entrant rating", kind="scatter",
        x="ordinal", y="rating",
    ),),
    x_axis=ChartAxis(id="x", source_field="ordinal", label="Paired chii in banzuke order"),
    y_axis=ChartAxis(id="y", source_field="rating", label="Entrant rating"),
)

"""Generate the research chart data for the accepted entrant prior."""

import csv
import json
import re
from pathlib import Path

from .technical_account import ACCOUNT_SOURCE


P89_CHART_ID = "p89_ratings_by_chii"
P89_CHART_TITLE = "P89 ratings by chii"
P89_CHART_PATH = "ratings-models/rating-and-rank/p89-ratings-by-chii/data/prior.json"
ACCEPTED_PRIOR_PATH = Path("src/analysis/equelo_prior_aggregation/results/priors.csv")
P89_PROTOTYPE = ACCOUNT_SOURCE / "assets/p89-chart-prototype.html"


def load_p89_rows(repo_root: Path) -> list[dict]:
    with (repo_root / ACCEPTED_PRIOR_PATH).open(encoding="utf-8", newline="") as source:
        rows = [
            {"rank": row["rank_pair"], "ordinal": int(row["ordinal"]), "rating": float(row["rating"])}
            for row in csv.DictReader(source)
        ]
    rows.sort(key=lambda row: row["ordinal"])
    if not rows:
        raise ValueError("The accepted P89 table is empty")
    return rows


def render_p89_chart_data(repo_root: Path, rows: list[dict]) -> str:
    # The prototype preserves fit support alongside the original ratings. Only
    # carry those counts forward when the entire fitted map still matches.
    prototype = (repo_root / P89_PROTOTYPE).read_text(encoding="utf-8")
    payload = re.search(r"^const rows = (\[.*\]);$", prototype, re.MULTILINE)
    if payload is None:
        raise ValueError(f"Missing fit-support data in {P89_PROTOTYPE}")
    snapshot = sorted(json.loads(payload[1]), key=lambda row: row["ordinal"])
    support_available = rows == [
        {key: row[key] for key in ("rank", "ordinal", "rating")} for row in snapshot
    ]
    if support_available:
        for row, previous in zip(rows, snapshot, strict=True):
            row["support"] = previous["support"]

    return json.dumps({"rows": rows, "support_available": support_available}, allow_nan=False) + "\n"

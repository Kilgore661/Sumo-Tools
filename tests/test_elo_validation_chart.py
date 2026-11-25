import csv

import pytest

from src.analysis.chii_prediction.export_validation_chart import export_production_chart_data


def test_production_chart_adds_a_window_and_weights_each_basho_equally(tmp_path):
    dates = [f"{year}/{month:02d}" for year in (2025, 2026, 2027) for month in range(1, 12, 2)][:13]

    def forecast(date, probability=0.75, a_won=True, chii_b="M1e"):
        return {
            "date": date,
            "chii_a": "M2e",
            "chii_b": chii_b,
            "probability_a_wins": str(probability),
            "a_won": str(a_won),
        }

    rows = [forecast(date) for date in dates[:12]]
    rows.extend(forecast(dates[-1], a_won=False) for _ in range(4))
    rows.append(forecast(dates[-1], probability=0.5))
    rows.append(forecast(dates[-1], chii_b="M2e"))
    rows.append(forecast(dates[-1], chii_b=""))
    rows.append(forecast(dates[-1], chii_b="J1e"))

    output = tmp_path / "elo-validation.csv"
    export_production_chart_data(rows, output)
    with output.open(newline="", encoding="utf-8") as stream:
        windows = list(csv.DictReader(stream))

    first, latest = [row for row in windows if row["division"] == "Makuuchi"]
    assert float(first["gap_pp"]) == 100
    assert latest["start"] == "2025/03"
    assert latest["end"] == "2027-01-01"
    assert int(latest["bouts"]) == 15
    assert float(latest["gap_pp"]) == pytest.approx(100 * 10 / 12)
    pooled = [row for row in windows if row["division"] == "All divisions"][-1]
    assert int(pooled["bouts"]) == 16
    assert float(pooled["gap_pp"]) == pytest.approx((1100 - 80) / 12)
    assert all(row["gap_pp"] == "" for row in windows if row["division"] == "Juryo")

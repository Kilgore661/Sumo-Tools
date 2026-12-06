from pathlib import Path

import pytest

from src.analysis.elo89.api import Elo89Artifacts
from src.analysis.elo89.config import ACCEPTED_PRIOR_PATH
from src.analysis.elo89.prior_loader import load_paired_prior
from src.analysis.site89.typical_rating_values import produce_typical_rating_values


@pytest.fixture
def ratings(tmp_path: Path) -> Elo89Artifacts:
    return Elo89Artifacts(
        root=tmp_path,
        manifest={},
        prior=dict(load_paired_prior(ACCEPTED_PRIOR_PATH).rating_by_pair),
        basho_start_ratings={},
        day_end_ratings={},
        basho_end_ratings={},
        bout_ledger=(),
    )


def test_installed_introductory_ratings_are_strictly_descending(ratings, tmp_path):
    path = produce_typical_rating_values(ratings=ratings, output_root=tmp_path)

    assert path.is_file()


@pytest.mark.parametrize("increase", [0, 1], ids=["tie", "reversal"])
def test_introductory_rank_order_violation_stops_publication(ratings, tmp_path, increase):
    ratings.prior["Jk1"] = ratings.prior["Jd1"] + increase

    with pytest.raises(ValueError, match=r"strictly descending: Jd1e .* greater than Jk1e"):
        produce_typical_rating_values(ratings=ratings, output_root=tmp_path)

    assert not (tmp_path / "typical_rating_values.csv").exists()

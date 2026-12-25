import numpy as np
import pytest
from fairlearn.metrics import (demographic_parity_difference, equalized_odds_difference,
                               true_positive_rate, MetricFrame)
from core import fairness_engine as fe


@pytest.fixture()
def data():
    r = np.random.default_rng(5)
    g = r.choice(["A", "B", "C"], 1000)
    y = r.integers(0, 2, 1000)
    p = np.where(r.random(1000) < 0.8, y, 1 - y) ^ (g == "A") * (r.random(1000) < 0.2)
    return y, p, g


def test_demographic_parity_matches_fairlearn(data):
    y, p, g = data
    assert fe.fairness_metrics(y, p, g)["Demographic parity difference"] == pytest.approx(
        demographic_parity_difference(y, p, sensitive_features=g))


def test_equal_opportunity_matches_fairlearn_tpr_gap(data):
    y, p, g = data
    mf = MetricFrame(metrics=true_positive_rate, y_true=y, y_pred=p, sensitive_features=g)
    assert fe.fairness_metrics(y, p, g)["Equal opportunity difference"] == pytest.approx(mf.difference())


def test_equalized_odds_is_max_of_tpr_and_fpr_gaps(data):
    y, p, g = data
    m = fe.fairness_metrics(y, p, g)
    assert max(m["Equal opportunity difference"], m["False positive rate gap"]) == pytest.approx(
        equalized_odds_difference(y, p, sensitive_features=g))


def test_perfectly_fair_predictions_give_zero_gap():
    y = np.array([1, 0, 1, 0]); g = np.array(["a", "a", "b", "b"])
    assert fe.fairness_metrics(y, y, g)["Demographic parity difference"] == 0


def test_four_fifths_ratio():
    p = np.array([1, 1, 1, 1, 1, 0, 0, 0, 0, 0]); g = np.array(["a"] * 5 + ["b"] * 5)
    assert fe.four_fifths_ratio(p, g) == 0.0

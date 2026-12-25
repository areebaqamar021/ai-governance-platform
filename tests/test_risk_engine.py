from core import risk_engine as r
from core import evidence_engine as ev


def test_score_and_bands():
    assert r.score(3, 4) == 12
    assert [r.band(x) for x in (1, 4, 5, 9, 10, 16, 17, 25)] == ["Low", "Low", "Medium", "Medium", "High", "High", "Critical", "Critical"]


def test_residual_bounds():
    assert r.residual(20, 0) == 20
    assert r.residual(20, 1) == 10
    assert r.residual(20, 5) == 10  # ratio clamped


def test_suggestions_cover_all_categories_in_range(fresh_db):
    s = r.suggest(fresh_db.get_system(1))
    assert set(s) == set(r.CATEGORIES)
    assert all(1 <= v["likelihood"] <= 5 and 1 <= v["impact"] <= 5 and v["rationale"] for v in s.values())


def test_no_owner_raises_accountability_likelihood(fresh_db):
    assert r.suggest(fresh_db.get_system(2))["Accountability"]["likelihood"] == 5  # CreditLens has no owner


def test_save_assessment_and_residual_after_verified_controls(fresh_db):
    ev.generate_controls(1)
    r.save_assessment(1, "Human oversight", 4, 4, "test", True)
    assert r.assessment_table(1).iloc[0].residual == 16
    for c in ev.controls_df(1).query("risk_category=='Human oversight'").itertuples():
        ev.update_control(c.id, 1, "Reviewer", "Implemented", "policy.pdf", "2026-12-31", "Verified")
    assert r.assessment_table(1).iloc[0].residual == 8

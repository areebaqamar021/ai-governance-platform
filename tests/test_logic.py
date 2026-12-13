import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import db, logic
from questions import QUESTIONS

ALL = lambda v: {q[0]: v for q in QUESTIONS}


def test_most_severe_tier_wins():
    assert logic.classify(["x"], ["y"], ["z"])[0] == "Unacceptable"
    assert logic.classify([], ["y"], ["z"])[0] == "High"
    assert logic.classify([], [], ["z"])[0] == "Limited"
    assert logic.classify([], [], [])[0] == "Minimal"


def test_scores():
    assert logic.score(ALL(3))["overall"] == 3.0
    assert logic.score({})["overall"] == 0.0 and logic.score({})["answered"] == 0


def test_gaps_by_tier():
    assert len(logic.gaps(ALL(2), "High")) == len(QUESTIONS)
    assert logic.gaps(ALL(1), "Minimal") == []
    assert logic.gaps(ALL(0), "Unacceptable") == []


def test_every_question_has_a_source():
    from questions import SOURCES
    assert all(q[0] in SOURCES for q in QUESTIONS)


def test_db_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB", str(tmp_path / "t.db"))
    db.save("Sys A", "me", "High", 1.5, ALL(1))
    df = db.all_assessments()
    assert len(df) == 1 and df.loc[0, "tier"] == "High"

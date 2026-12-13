import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import evidence, incidents, pakistan
from questions import QUESTIONS

IDS = {q[0] for q in QUESTIONS}


def test_evidence_finds_and_judges():
    found = evidence.find_evidence("We tested for demographic bias across subgroups every release.")
    assert found["ME2"] and not found["G3"]
    assert evidence.verdict(3, found["ME2"]) == "Supported"
    assert evidence.verdict(3, found["G3"]) == "Unsupported claim"
    assert evidence.verdict(0, found["ME2"]) == "Evidence, not claimed"


def test_incident_controls_are_valid_and_sorted():
    assert all(set(i["failed"]) <= IDS for i in incidents.INCIDENTS)
    out = incidents.relevant([], [])
    assert not any(i["match"] for i in out)


def test_pakistan_rows():
    assert len(pakistan.ROWS) >= 5 and all(len(r) == 3 for r in pakistan.ROWS)


def test_control_map_complete():
    assert set(pakistan.CONTROL_MAP) == IDS
    ok = {pakistan.STATED, pakistan.PARTLY, pakistan.NONE}
    assert all(v[0] in ok and v[2] for v in pakistan.CONTROL_MAP.values())

from core import change_engine as ce
from core import evidence_engine as ev
from core import report_engine as rp
from core import risk_engine as r


def test_generate_controls_is_idempotent(fresh_db):
    n = ev.generate_controls(1)
    assert n > 0 and ev.generate_controls(1) == 0


def test_cannot_verify_without_evidence(fresh_db):
    ev.generate_controls(1)
    c = ev.controls_df(1).iloc[0]
    ev.update_control(c.id, 1, "Owner", "Implemented", "  ", "", "Verified")
    assert ev.controls_df(1).iloc[0].verification == "Unverified"


def test_trace_chain_columns(fresh_db):
    ev.generate_controls(1); r.save_assessment(1, "Human oversight", 3, 4)
    t = ev.trace(1)
    assert {"framework", "source", "requirement", "risk_score", "description", "evidence_ref", "review_date"} <= set(t.columns)
    assert (t[t.requirement == "Human oversight"].risk_score == 12).all()


def test_automation_change_triggers_oversight_and_art22(fresh_db):
    s = fresh_db.get_system(1)  # recruitment, EU, human-on-the-loop
    trig, new_sys, newly = ce.simulate(s, "Automate a previously human-reviewed decision")
    areas = {t["area"] for t in trig}
    assert {"Human oversight", "Accountability", "Fairness and discrimination", "Regulatory classification"} <= areas
    assert any(m["id"] == "GDPR-22" for m in newly)
    assert all(t["reason"] for t in trig)


def test_commit_flags_assessments_and_logs(fresh_db):
    r.save_assessment(1, "Human oversight", 3, 4)
    trig, new_sys, _ = ce.simulate(fresh_db.get_system(1), "Automate a previously human-reviewed decision")
    ce.commit(1, "Automate a previously human-reviewed decision", "", trig, new_sys)
    assert r.assessment_table(1).iloc[0].needs_review == 1
    assert fresh_db.get_system(1)["human_involvement"] == "Full automation"
    assert len(fresh_db.query_df("SELECT * FROM change_log")) == 1


def test_reports_generate(fresh_db):
    ev.generate_controls(1); r.save_assessment(1, "Fairness and discrimination", 4, 4, "x", False)
    assert rp.pdf_bytes(1)[:4] == b"%PDF"
    assert b"requirement" in rp.csv_bytes(1)

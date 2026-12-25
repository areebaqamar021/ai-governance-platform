"""Regulation -> Requirement -> Risk -> Control -> Evidence -> Review traceability."""
from core import regulatory_engine as reg
from core import risk_engine
from database import db_manager as db

STATUSES = ["Not started", "In progress", "Implemented"]
VERIFICATION = ["Unverified", "Verified", "Rejected"]


def generate_controls(system_id: int) -> int:
    system = db.get_system(system_id)
    n = 0
    for m in reg.map_system(system):
        before = db.query_df("SELECT 1 FROM controls WHERE system_id=? AND mapping_id=?", (system_id, m["id"]))
        if before.empty:
            db.execute("""INSERT INTO controls (system_id,mapping_id,framework,requirement,risk_category,description)
                          VALUES (?,?,?,?,?,?)""",
                       (system_id, m["id"], m["framework"], m["requirement"], m["risk_category"], m["control"]))
            n += 1
    return n


def controls_df(system_id: int):
    return db.query_df("SELECT * FROM controls WHERE system_id=? ORDER BY framework, mapping_id", (system_id,))


def update_control(control_id, system_id, owner_role, status, evidence_ref, review_date, verification):
    # A control cannot be "Verified" without recorded evidence.
    if verification == "Verified" and not (evidence_ref or "").strip():
        verification = "Unverified"
    db.execute("""UPDATE controls SET owner_role=?,status=?,evidence_ref=?,review_date=?,verification=?
                  WHERE id=?""", (owner_role, status, evidence_ref, review_date, verification, control_id))
    risk_engine.refresh_residuals(system_id)


def coverage(system_id=None) -> dict:
    sql, p = "SELECT * FROM controls", ()
    if system_id:
        sql, p = sql + " WHERE system_id=?", (system_id,)
    df = db.query_df(sql, p)
    if df.empty:
        return dict(total=0, implemented=0.0, evidence=0.0, verified=0.0)
    n = len(df)
    return dict(total=n,
                implemented=(df.status == "Implemented").sum() / n,
                evidence=(df.evidence_ref.fillna("").str.strip() != "").sum() / n,
                verified=(df.verification == "Verified").sum() / n)


def trace(system_id: int):
    """One row per control, showing the full chain including the linked risk score."""
    c = controls_df(system_id)
    a = db.query_df("SELECT category AS risk_category, score AS risk_score, band FROM assessments WHERE system_id=?",
                    (system_id,))
    m = {x["id"]: x for x in reg.load_mappings()}
    c["source"] = c.mapping_id.map(lambda i: m[i]["source"])
    c["binding"] = c.mapping_id.map(lambda i: "Binding law" if m[i]["binding"] else "Voluntary framework")
    out = c.merge(a, on="risk_category", how="left")
    return out[["framework", "binding", "source", "requirement", "risk_category", "risk_score", "band",
                "description", "status", "evidence_ref", "verification", "review_date"]]

"""Illustrative likelihood x impact scoring. NOT an official EU AI Act classification."""
from database import db_manager as db

CATEGORIES = ["Fairness and discrimination", "Privacy and data protection", "Transparency and explainability",
              "Human oversight", "Accountability", "Security and robustness", "Data quality",
              "Societal impact"]
CATEGORY_ALIASES = {"Societal impact": "Societal impact"}

MITIGATIONS = {
    "Fairness and discrimination": "Run group-based fairness evaluation, review proxy features, document results and thresholds.",
    "Privacy and data protection": "Minimise features, confirm lawful basis, run a DPIA where applicable, provide opt-outs.",
    "Transparency and explainability": "Provide plain-language explanations, model documentation and information to affected people.",
    "Human oversight": "Assign trained reviewers with authority to override; define escalation and appeal routes.",
    "Accountability": "Name an owner, keep logs, maintain a risk register and review schedule.",
    "Security and robustness": "Test robustness, restrict access, monitor drift and abnormal inputs.",
    "Data quality": "Document data provenance, check representativeness and missing values, define correction procedures.",
    "Societal impact": "Assess impacts on affected groups, classify intended purpose, define monitoring after deployment.",
}
OVERSIGHT_L = {"Full automation": 5, "Human-on-the-loop": 3, "Human-in-the-loop": 2, "Decision support only": 2}


def score(likelihood: int, impact: int) -> int:
    return int(likelihood) * int(impact)


def band(s: float) -> str:
    return "Low" if s <= 4 else "Medium" if s <= 9 else "High" if s <= 16 else "Critical"


def residual(s: float, control_ratio: float) -> float:
    """Illustrative: fully verified controls reduce the inherent score by at most 50%."""
    return round(s * (1 - 0.5 * max(0.0, min(1.0, control_ratio))), 1)


def _clamp(v):
    return max(1, min(5, int(v)))


def suggest(system: dict) -> dict:
    """Heuristic starting points with reasons. The assessor must confirm or override."""
    hs = system.get("industry") in ("recruitment", "finance")
    auto = system.get("human_involvement")
    pers, prof = system.get("uses_personal_data"), system.get("uses_profiling")
    out = {}

    def put(cat, l, i, why):
        out[cat] = dict(likelihood=_clamp(l), impact=_clamp(i), rationale="; ".join(why))

    put("Fairness and discrimination", 3 + (auto == "Full automation"), 4 if hs else 2,
        ["High-stakes decisions about people" if hs else "Lower-stakes personalisation",
         "Fully automated" if auto == "Full automation" else "Some human involvement"])
    put("Privacy and data protection", 2 + bool(pers) + bool(prof), 4 if hs else 3,
        [("Processes personal data" if pers else "No personal data declared"),
         ("Profiling in use" if prof else "No profiling declared")])
    put("Transparency and explainability", 4 if auto == "Full automation" else 3, 4 if hs else 2,
        ["Affected people need to understand outputs" if hs else "Users should know personalisation is used"])
    put("Human oversight", OVERSIGHT_L.get(auto, 3), 4 if hs else 2, [f"Human involvement level: {auto}"])
    owner = (system.get("owner") or "").strip()
    put("Accountability", 5 if not owner else 2, 4 if hs else 2,
        ["No system owner named" if not owner else f"Owner named: {owner}"])
    put("Security and robustness", 3, 3, ["Generic baseline; adjust after security review"])
    put("Data quality", 3, 3, ["Baseline; adjust after dataset review (synthetic/third-party data increases uncertainty)"])
    put("Societal impact", 3 if hs else 2, 5 if hs else 2,
        ["Affects access to jobs/credit" if hs else "Limited direct impact on life opportunities"])
    return out


def control_ratio(system_id: int, category: str) -> float:
    df = db.query_df("SELECT status, verification FROM controls WHERE system_id=? AND risk_category=?",
                     (system_id, category))
    if df.empty:
        return 0.0
    ok = ((df.status == "Implemented") & (df.verification == "Verified")).sum()
    return float(ok) / len(df)


def save_assessment(system_id, category, likelihood, impact, rationale="", evidence_present=False):
    s = score(likelihood, impact)
    r = residual(s, control_ratio(system_id, category))
    db.execute(
        """INSERT INTO assessments (system_id,category,likelihood,impact,score,band,rationale,mitigation,
           evidence_present,residual,needs_review,review_reason,updated_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,0,'',CURRENT_TIMESTAMP)
           ON CONFLICT(system_id,category) DO UPDATE SET likelihood=excluded.likelihood,
           impact=excluded.impact,score=excluded.score,band=excluded.band,rationale=excluded.rationale,
           mitigation=excluded.mitigation,evidence_present=excluded.evidence_present,
           residual=excluded.residual,needs_review=0,review_reason='',updated_at=CURRENT_TIMESTAMP""",
        (system_id, category, likelihood, impact, s, band(s), rationale, MITIGATIONS[category],
         int(evidence_present), r))
    db.execute("""INSERT INTO assessment_history (system_id,category,likelihood,impact,score,band,rationale)
                  VALUES (?,?,?,?,?,?,?)""", (system_id, category, likelihood, impact, s, band(s), rationale))
    return s


def refresh_residuals(system_id: int):
    """Recompute residual risk after control status changes."""
    df = db.query_df("SELECT category, score FROM assessments WHERE system_id=?", (system_id,))
    for _, row in df.iterrows():
        db.execute("UPDATE assessments SET residual=? WHERE system_id=? AND category=?",
                   (residual(row.score, control_ratio(system_id, row.category)), system_id, row.category))


def assessment_table(system_id: int):
    df = db.query_df("SELECT * FROM assessments WHERE system_id=? ORDER BY score DESC", (system_id,))
    if not df.empty:
        df["missing_evidence"] = df.evidence_present.map(lambda v: "" if v else "Evidence not recorded")
    return df

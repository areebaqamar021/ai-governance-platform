"""Change simulator: which assessments must be revisited, and why."""
import json
from copy import deepcopy

from core import regulatory_engine as reg
from database import db_manager as db

CHANGE_TYPES = [
    "Introduce a new dataset",
    "Change the model",
    "Expand into a new country",
    "Automate a previously human-reviewed decision",
    "Introduce a new sensitive use case / profiling",
    "Change the population affected",
    "Change the intended purpose",
]

R = {
    "Introduce a new dataset": [
        ("Data quality", "New data changes provenance, representativeness and missing-value profile."),
        ("Fairness and discrimination", "Group distributions may differ in the new data; re-run fairness evaluation."),
        ("Privacy and data protection", "New data may add personal data or require a new lawful basis."),
        ("Regulatory mapping", "Data governance and purpose-limitation requirements must be re-checked."),
    ],
    "Change the model": [
        ("Fairness and discrimination", "A different model can shift error rates between groups."),
        ("Transparency and explainability", "Explanations and documentation may no longer match the model."),
        ("Security and robustness", "New model has different robustness and attack characteristics."),
        ("Documentation", "Technical documentation and instructions for use need updating."),
    ],
    "Expand into a new country": [
        ("Regulatory mapping", "Jurisdiction changes which laws and frameworks apply."),
        ("Privacy and data protection", "Cross-border transfers and local data protection rules may apply."),
        ("Societal impact", "A new population with different context is affected."),
    ],
    "Automate a previously human-reviewed decision": [
        ("Human oversight", "Removing human review weakens oversight and may trigger solely-automated decision rules."),
        ("Accountability", "Responsibility for outcomes must be re-assigned."),
        ("Transparency and explainability", "People affected need to be told and given explanations."),
        ("Fairness and discrimination", "Errors are no longer caught by reviewers."),
        ("Regulatory classification", "Re-check classification and GDPR Art. 22 relevance."),
    ],
    "Introduce a new sensitive use case / profiling": [
        ("Societal impact", "A new sensitive use may affect rights or opportunities."),
        ("Privacy and data protection", "Profiling usually requires a DPIA review and opt-out routes."),
        ("Fairness and discrimination", "Sensitive use cases raise discrimination risk."),
        ("Regulatory classification", "Re-check classification and prohibited-practice screening."),
    ],
    "Change the population affected": [
        ("Fairness and discrimination", "Performance may differ for the new population."),
        ("Societal impact", "Different people bear the impact."),
        ("Data quality", "Training data may not represent the new population."),
    ],
    "Change the intended purpose": [
        ("Intended purpose", "Purpose defines classification and obligations."),
        ("Societal impact", "Impact on people changes with purpose."),
        ("Human oversight", "Oversight needs depend on how outputs are used."),
        ("Fairness and discrimination", "Ranking or scoring people raises different bias risks."),
        ("Regulatory classification", "Re-check against Annex III use cases."),
        ("Documentation", "Intended purpose statement and instructions must be updated."),
    ],
}


def apply_to_system(system: dict, change_type: str, detail: str = "") -> dict:
    s = deepcopy(system)
    if change_type == "Expand into a new country" and detail:
        s["geography"] = f"{s.get('geography') or ''}, {detail}".strip(", ")
    elif change_type == "Automate a previously human-reviewed decision":
        s["human_involvement"] = "Full automation"
    elif change_type == "Introduce a new sensitive use case / profiling":
        s["uses_profiling"] = 1
        s["uses_personal_data"] = 1
    elif change_type == "Change the intended purpose" and detail:
        s["purpose"] = detail
    return s


def simulate(system: dict, change_type: str, detail: str = ""):
    triggered = [dict(area=a, reason=r) for a, r in R[change_type]]
    new_sys = apply_to_system(system, change_type, detail)
    newly = reg.diff_mappings(system, new_sys)
    if newly:
        triggered.append(dict(area="Regulatory mapping",
                              reason=f"{len(newly)} requirement(s) become applicable: "
                                     + ", ".join(m["id"] for m in newly)))
    return triggered, new_sys, newly


def commit(system_id: int, change_type: str, detail: str, triggered: list[dict], new_sys: dict):
    db.execute("""UPDATE systems SET geography=?, human_involvement=?, uses_profiling=?, uses_personal_data=?,
                  purpose=? WHERE id=?""",
               (new_sys.get("geography"), new_sys.get("human_involvement"), new_sys.get("uses_profiling"),
                new_sys.get("uses_personal_data"), new_sys.get("purpose"), system_id))
    for t in triggered:
        db.execute("""UPDATE assessments SET needs_review=1, review_reason=? WHERE system_id=? AND category=?""",
                   (t["reason"], system_id, t["area"]))
    db.execute("INSERT INTO change_log (system_id,change_type,detail,triggered_json) VALUES (?,?,?,?)",
               (system_id, change_type, detail, json.dumps(triggered)))

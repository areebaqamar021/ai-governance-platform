"""Pure scoring logic (no Streamlit) so it can be unit tested."""
from datetime import date

from questions import FUNCTIONS, OBLIGATIONS, QUESTIONS, SOURCES, TIERS


def classify(prohibited, high_risk, transparency):
    if prohibited:
        return "Unacceptable", list(prohibited)
    if high_risk:
        return "High", list(high_risk)
    if transparency:
        return "Limited", list(transparency)
    return "Minimal", ["No prohibited, high-risk or transparency triggers selected."]


def score(answers):
    """answers: {question_id: 0-3 or None}. Unanswered counts as 0."""
    per = {f: [] for f in FUNCTIONS}
    for qid, func, *_ in QUESTIONS:
        per[func].append(answers.get(qid) or 0)
    by_function = {f: sum(v) / len(v) for f, v in per.items()}
    all_scores = [s for v in per.values() for s in v]
    answered = sum(answers.get(q[0]) is not None for q in QUESTIONS)
    return {"by_function": by_function, "overall": sum(all_scores) / len(all_scores),
            "answered": answered, "total": len(QUESTIONS)}


def gaps(answers, tier):
    if tier not in TIERS:
        return []
    floor = TIERS[tier]["item_floor"]
    out = [{"id": qid, "function": func, "question": text, "score": answers.get(qid) or 0,
            "source": SOURCES[qid], "action": action}
           for qid, func, text, action in QUESTIONS if (answers.get(qid) or 0) < floor]
    return sorted(out, key=lambda g: g["score"])


def build_report(name, owner, tier, reasons, res, gap_list):
    lines = [f"# AI Governance Assessment: {name or 'Unnamed system'}",
             f"Date: {date.today().isoformat()}  |  Owner: {owner or 'Not set'}", "",
             f"## Risk tier: {tier}", *[f"- {r}" for r in reasons], "",
             "## Headline obligations", *[f"- {o}" for o in OBLIGATIONS[tier]], ""]
    if tier in TIERS:
        lines += [f"## Maturity (0-3): overall {res['overall']:.2f} (target {TIERS[tier]['target']})",
                  *[f"- {f}: {s:.2f}" for f, s in res["by_function"].items()], "",
                  "## Priority gaps"]
        lines += ([f"- [{g['id']}] {g['question']}\n  Action: {g['action']}\n  Source: {g['source']}"
                   for g in gap_list] or ["- None. All items meet the target for this tier."])
    lines += ["", "_Educational screening tool, not legal advice._"]
    return "\n".join(lines)

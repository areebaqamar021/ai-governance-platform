"""First-pass evidence check: scan an uploaded document for signs of each control."""
import io
import re

PATTERNS = {
    "G1": r"ai policy|accountab|responsible (ai|owner)|governance (board|committee)",
    "G2": r"training|awareness|ai literacy|upskill",
    "G3": r"third[- ]party|vendor|supplier|procurement|due diligence",
    "G4": r"escalat|decommission|roll ?back|retire|shut ?down|kill switch",
    "M1": r"intended (use|purpose)|use case|out[- ]of[- ]scope|limitations",
    "M2": r"impact assessment|affected (groups|people)|stakeholder|fundamental rights|dpia",
    "M3": r"data ?sheet|provenance|data source|training data|consent|data quality",
    "M4": r"gdpr|regulat|complian|legal basis|data protection|ai act",
    "ME1": r"accuracy|precision|recall|f1 score|benchmark|evaluation|validation",
    "ME2": r"bias|fairness|disparate|demographic parity|equali[sz]ed odds|subgroup",
    "ME3": r"adversarial|red[- ]team|robustness|penetration|security test|prompt injection",
    "ME4": r"explainab|interpretab|shap|lime|model card",
    "MA1": r"risk (register|management|assessment)|mitigation|risk owner",
    "MA2": r"human (oversight|in the loop|review)|manual review|override",
    "MA3": r"monitor|drift|post[- ]deployment|alerting|logging",
    "MA4": r"incident|redress|appeal|complaint",
}


def extract_text(name, data):
    if name.lower().endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(data)).pages)
    return data.decode("utf-8", errors="ignore")


def find_evidence(text):
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.strip()) > 20]
    return {qid: [s[:200] for s in sentences if re.search(pat, s, re.I)][:2]
            for qid, pat in PATTERNS.items()}


def verdict(claimed, hits):
    claimed = claimed or 0
    if claimed >= 2:
        return "Supported" if hits else "Unsupported claim"
    return "Evidence, not claimed" if hits else "No claim, no evidence"

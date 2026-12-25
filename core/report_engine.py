"""CSV and PDF governance reports."""
import io
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from core import evidence_engine as ev
from core import regulatory_engine as reg
from core import risk_engine as risk
from database import db_manager as db

DISCLAIMER = ("AegisAI is an educational/research prototype. Scores are project-defined illustrative values, not "
              "official EU AI Act classifications or legal compliance determinations. It is not legal advice.")


def _table(rows, widths=None):
    st = getSampleStyleSheet()["BodyText"]
    st.fontSize = 7
    st.leading = 9
    data = [[Paragraph(str(c), st) for c in r] for r in rows]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                           ("GRID", (0, 0), (-1, -1), 0.25, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return t


def csv_bytes(system_id: int) -> bytes:
    return ev.trace(system_id).to_csv(index=False).encode()


def pdf_bytes(system_id: int) -> bytes:
    s = db.get_system(system_id)
    ss = getSampleStyleSheet()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    el = [Paragraph(f"AegisAI Governance Report: {s['name']}", ss["Title"]),
          Paragraph(DISCLAIMER, ss["Italic"]), Spacer(1, 10), Paragraph("1. AI system overview", ss["Heading2"])]
    el.append(_table([["Field", "Value"]] + [[k.replace("_", " ").title(), s.get(k)] for k in
              ["organization", "industry", "purpose", "model_type", "data_sources", "affected_people", "geography",
               "human_involvement", "owner", "uses_personal_data", "uses_profiling"]], [120, 400]))
    el += [Spacer(1, 8), Paragraph("2. Risk assessment", ss["Heading2"])]
    a = risk.assessment_table(system_id)
    if a.empty:
        el.append(Paragraph("No assessment recorded.", ss["BodyText"]))
    else:
        el.append(_table([["Category", "L", "I", "Score", "Band", "Residual", "Rationale", "Missing evidence"]] +
                         [[r.category, r.likelihood, r.impact, r.score, r.band, r.residual, r.rationale,
                           r.missing_evidence] for r in a.itertuples()], [90, 18, 18, 30, 40, 40, 170, 80]))
    el += [Spacer(1, 8), Paragraph("3. Regulatory mapping and controls", ss["Heading2"])]
    t = ev.trace(system_id)
    if t.empty:
        el.append(Paragraph("No controls generated.", ss["BodyText"]))
    else:
        el.append(_table([["Framework", "Type", "Requirement", "Source", "Status", "Evidence", "Verification"]] +
                         [[r.framework, r.binding, r.requirement, r.source, r.status, r.evidence_ref, r.verification]
                          for r in t.itertuples()], [55, 55, 140, 100, 50, 70, 55]))
    cov = ev.coverage(system_id)
    el += [Spacer(1, 8), Paragraph("4. Evidence status", ss["Heading2"]),
           Paragraph(f"Controls: {cov['total']} | implemented {cov['implemented']:.0%} | with evidence "
                     f"{cov['evidence']:.0%} | verified {cov['verified']:.0%}", ss["BodyText"])]
    fr = db.query_df("SELECT * FROM fairness_runs WHERE system_id=? ORDER BY id DESC LIMIT 1", (system_id,))
    el.append(Paragraph("5. Fairness evaluation", ss["Heading2"]))
    if fr.empty:
        el.append(Paragraph("No fairness run saved.", ss["BodyText"]))
    else:
        m = json.loads(fr.iloc[0].metrics_json)
        el.append(Paragraph(f"Dataset: {fr.iloc[0].dataset}. Metrics are screening signals; no single metric proves "
                            "a model is unbiased.", ss["BodyText"]))
        el.append(_table([["Metric", "Value"]] + [[k, f"{v:.3f}"] for k, v in m.items() if isinstance(v, float)],
                         [250, 100]))
    el.append(Paragraph("6. Review and change history", ss["Heading2"]))
    ch = db.query_df("SELECT * FROM change_log WHERE system_id=? ORDER BY id", (system_id,))
    if ch.empty:
        el.append(Paragraph("No changes logged.", ss["BodyText"]))
    else:
        el.append(_table([["Date", "Change", "Detail", "Reassessments triggered"]] +
                         [[r.created_at, r.change_type, r.detail,
                           ", ".join(x["area"] for x in json.loads(r.triggered_json))] for r in ch.itertuples()],
                         [80, 140, 120, 180]))
    doc.build(el)
    return buf.getvalue()

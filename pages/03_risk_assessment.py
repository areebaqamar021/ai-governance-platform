import streamlit as st
from core import risk_engine as r
from database import db_manager as db

db.init_db()
st.title("AI Risk Assessment Engine")
st.caption("Risk score = Likelihood × Impact (1-5 each). Illustrative project method, not an official classification.")
systems = db.query_df("SELECT id, name FROM systems")
sid = st.selectbox("System", systems.id, format_func=lambda i: systems.set_index("id").loc[i, "name"])
system = db.get_system(sid)
saved = {row.category: row for row in r.assessment_table(sid).itertuples()}
sugg = r.suggest(system)

with st.form("assess"):
    vals = {}
    for cat in r.CATEGORIES:
        s = saved.get(cat)
        dl, di = (int(s.likelihood), int(s.impact)) if s is not None else (sugg[cat]["likelihood"], sugg[cat]["impact"])
        dr = s.rationale if s is not None else sugg[cat]["rationale"]
        st.markdown(f"**{cat}**" + (" ⚠️ *needs review: " + s.review_reason + "*" if s is not None and s.needs_review else ""))
        c = st.columns([1, 1, 1, 3])
        l = c[0].slider("Likelihood", 1, 5, dl, key=f"l{sid}{cat}")
        i = c[1].slider("Impact", 1, 5, di, key=f"i{sid}{cat}")
        e = c[2].checkbox("Evidence recorded", bool(s.evidence_present) if s is not None else False, key=f"e{sid}{cat}")
        why = c[3].text_input("Reason for assessment", dr, key=f"w{sid}{cat}")
        vals[cat] = (l, i, why, e)
    if st.form_submit_button("Save assessment"):
        for cat, (l, i, why, e) in vals.items():
            r.save_assessment(sid, cat, l, i, why, e)
        st.success("Saved.")
        st.rerun()
st.caption("Defaults are heuristic starting points derived from the system profile; confirm or override them.")

t = r.assessment_table(sid)
if not t.empty:
    st.subheader("Results")
    st.dataframe(t[["category", "likelihood", "impact", "score", "band", "residual", "rationale", "mitigation",
                    "missing_evidence"]], use_container_width=True, hide_index=True)
    st.caption("Residual risk reduces the score by up to 50% in proportion to controls that are Implemented AND Verified.")
    with st.expander("Assessment history"):
        st.dataframe(db.query_df("SELECT category, likelihood, impact, score, band, recorded_at FROM assessment_history "
                                 "WHERE system_id=? ORDER BY id DESC", (sid,)), use_container_width=True, hide_index=True)

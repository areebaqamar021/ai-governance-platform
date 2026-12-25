import json
import plotly.express as px
import streamlit as st
from core import evidence_engine as ev
from database import db_manager as db

db.init_db()
st.title("Dashboard")
systems = db.query_df("SELECT * FROM systems")
a = db.query_df("SELECT a.*, s.name AS system FROM assessments a JOIN systems s ON s.id=a.system_id")
cov = ev.coverage()
c = st.columns(5)
c[0].metric("Registered systems", len(systems))
c[1].metric("Assessed risk areas", len(a))
c[2].metric("Evidence coverage", f"{cov['evidence']:.0%}")
c[3].metric("Controls verified", f"{cov['verified']:.0%}")
c[4].metric("Pending reviews", int(a.needs_review.sum()) if not a.empty else 0)

if a.empty:
    st.info("No assessments yet. Open **Risk Assessment** to create one.")
else:
    order = ["Low", "Medium", "High", "Critical"]
    dist = a.groupby(["system", "band"]).size().reset_index(name="count")
    st.plotly_chart(px.bar(dist, x="system", y="count", color="band", category_orders={"band": order},
                           color_discrete_map={"Low": "#5cb85c", "Medium": "#f0ad4e", "High": "#e8743b",
                                               "Critical": "#c9302c"}, title="Risk distribution by system"),
                    use_container_width=True)
    st.plotly_chart(px.bar(a, x="category", y=["score", "residual"], barmode="group", facet_col="system",
                           title="Inherent vs residual risk"), use_container_width=True)
    pend = a[a.needs_review == 1][["system", "category", "review_reason"]]
    if not pend.empty:
        st.subheader("Pending reviews")
        st.dataframe(pend, use_container_width=True, hide_index=True)

st.subheader("Open governance findings (controls not yet implemented)")
open_c = db.query_df("""SELECT s.name AS system, c.framework, c.requirement, c.status, c.verification
                        FROM controls c JOIN systems s ON s.id=c.system_id WHERE c.status!='Implemented'""")
st.dataframe(open_c, use_container_width=True, hide_index=True)

st.subheader("Latest fairness evaluations")
fr = db.query_df("""SELECT s.name AS system, f.dataset, f.metrics_json, f.created_at FROM fairness_runs f
                    JOIN systems s ON s.id=f.system_id ORDER BY f.id DESC LIMIT 10""")
if fr.empty:
    st.caption("None saved yet.")
else:
    fr["demographic_parity_diff"] = fr.metrics_json.map(lambda j: json.loads(j).get("Demographic parity difference"))
    st.dataframe(fr.drop(columns="metrics_json"), use_container_width=True, hide_index=True)

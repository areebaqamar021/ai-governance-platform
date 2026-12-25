import streamlit as st
from core import evidence_engine as ev
from database import db_manager as db

db.init_db()
st.title("Evidence and Accountability Manager")
systems = db.query_df("SELECT id, name FROM systems")
sid = st.selectbox("System", systems.id, format_func=lambda i: systems.set_index("id").loc[i, "name"])
c = ev.controls_df(sid)
if c.empty:
    st.info("No controls yet. Generate them from the Regulatory Mapping page.")
    if st.button("Generate controls now"):
        ev.generate_controls(sid)
        st.rerun()
    st.stop()
cov = ev.coverage(sid)
m = st.columns(4)
m[0].metric("Controls", cov["total"])
m[1].metric("Implemented", f"{cov['implemented']:.0%}")
m[2].metric("With evidence", f"{cov['evidence']:.0%}")
m[3].metric("Verified", f"{cov['verified']:.0%}")
st.caption("A control cannot be marked Verified without an evidence reference.")
edited = st.data_editor(
    c[["id", "framework", "requirement", "description", "owner_role", "status", "evidence_ref", "review_date",
       "verification"]],
    column_config={"status": st.column_config.SelectboxColumn(options=ev.STATUSES),
                   "verification": st.column_config.SelectboxColumn(options=ev.VERIFICATION)},
    disabled=["id", "framework", "requirement", "description"], hide_index=True, use_container_width=True)
if st.button("Save changes"):
    for r in edited.itertuples():
        ev.update_control(r.id, sid, r.owner_role or "", r.status, r.evidence_ref or "", r.review_date or "",
                          r.verification)
    st.success("Saved. Residual risk recalculated.")
    st.rerun()
st.subheader("Traceability: Regulation → Requirement → Risk → Control → Evidence → Review")
st.dataframe(ev.trace(sid), use_container_width=True, hide_index=True)

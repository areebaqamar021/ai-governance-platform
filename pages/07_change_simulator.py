import streamlit as st
from core import change_engine as ce
from database import db_manager as db

db.init_db()
st.title("Regulatory and System Change Simulator")
systems = db.query_df("SELECT id, name FROM systems")
sid = st.selectbox("System", systems.id, format_func=lambda i: systems.set_index("id").loc[i, "name"])
system = db.get_system(sid)
change = st.selectbox("Proposed change", ce.CHANGE_TYPES)
detail = st.text_input("Detail (e.g. new country, new purpose statement)")
if st.button("Simulate"):
    st.session_state["sim"] = (sid, change, detail) + ce.simulate(system, change, detail)
sim = st.session_state.get("sim")
if sim and sim[0] == sid:
    _, change, detail, trig, new_sys, newly = sim
    st.subheader("Reassessments triggered")
    st.dataframe(trig, use_container_width=True, hide_index=True)
    if newly:
        st.subheader("Newly applicable regulatory requirements")
        st.dataframe([{k: m[k] for k in ("framework", "requirement", "source")} for m in newly],
                     use_container_width=True, hide_index=True)
    if st.button("Apply change to system record and flag assessments for review"):
        ce.commit(sid, change, detail, trig, new_sys)
        del st.session_state["sim"]
        st.success("Applied and logged. Flagged assessments appear on the Risk Assessment page and Dashboard.")
st.subheader("Change history")
st.dataframe(db.query_df("SELECT created_at, change_type, detail FROM change_log WHERE system_id=? ORDER BY id DESC",
                         (sid,)), use_container_width=True, hide_index=True)

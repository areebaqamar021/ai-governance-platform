import streamlit as st
from database import db_manager as db

db.init_db()
st.title("AI System Registry")
with st.expander("Register a new AI system"):
    with st.form("add"):
        c1, c2 = st.columns(2)
        name = c1.text_input("System name")
        org = c2.text_input("Organisation")
        industry = c1.selectbox("Industry", db.INDUSTRIES)
        model_type = c2.text_input("Model type")
        purpose = st.text_area("Intended purpose")
        data_sources = c1.text_input("Data sources")
        affected = c2.text_input("People affected")
        geo = c1.text_input("Geographic deployment (e.g. EU, Pakistan)")
        human = c2.selectbox("Human involvement", db.HUMAN_LEVELS, index=2)
        owner = c1.text_input("System owner")
        pers = c1.checkbox("Processes personal data", True)
        prof = c2.checkbox("Performs profiling / personalisation", False)
        if st.form_submit_button("Register") and name:
            db.add_system(dict(name=name, organization=org, industry=industry, purpose=purpose, model_type=model_type,
                               data_sources=data_sources, affected_people=affected, geography=geo,
                               human_involvement=human, owner=owner, uses_personal_data=int(pers),
                               uses_profiling=int(prof)))
            st.success("Registered.")
            st.rerun()
df = db.query_df("SELECT * FROM systems")
st.dataframe(df.drop(columns=["created_at"]), use_container_width=True, hide_index=True)
sel = st.selectbox("System profile", df.id, format_func=lambda i: df.set_index("id").loc[i, "name"])
st.json(db.get_system(sel))

import pandas as pd
import streamlit as st
from core import evidence_engine as ev
from core import regulatory_engine as reg
from database import db_manager as db

db.init_db()
st.title("Regulatory Mapping Engine")
st.error("Mappings are a project-built, rule-based starting point and are marked UNVERIFIED. Check every row against "
         "the official text before relying on it. Application dates and scope of the EU AI Act provisions may be "
         "subject to amendment; confirm current versions.")
systems = db.query_df("SELECT id, name FROM systems")
sid = st.selectbox("System", systems.id, format_func=lambda i: systems.set_index("id").loc[i, "name"])
system = db.get_system(sid)
st.write("**Detected characteristics:** " + ", ".join(sorted(reg.system_tags(system))))
maps = reg.map_system(system)
df = pd.DataFrame(maps)
df["type"] = df.binding.map({True: "Binding law", False: "Voluntary framework"})
fw = st.multiselect("Framework", sorted(df.framework.unique()), default=sorted(df.framework.unique()))
view = df[df.framework.isin(fw)]
st.dataframe(view[["framework", "type", "requirement", "characteristic", "risk_category", "control", "source",
                   "jurisdiction", "version", "verification_status"]], use_container_width=True, hide_index=True)
with st.expander("Evidence needed per requirement"):
    for m in maps:
        st.markdown(f"**{m['id']}**: {', '.join(m['evidence'])}" + (f" _(note: {m['note']})_" if m["note"] else ""))
if st.button("Generate controls from this mapping"):
    n = ev.generate_controls(sid)
    st.success(f"{n} new control(s) created. Continue in the Evidence Manager.")

import streamlit as st
from core import report_engine as rp
from database import db_manager as db

db.init_db()
st.title("Governance Reports")
systems = db.query_df("SELECT id, name FROM systems")
sid = st.selectbox("System", systems.id, format_func=lambda i: systems.set_index("id").loc[i, "name"])
name = systems.set_index("id").loc[sid, "name"]
st.caption(rp.DISCLAIMER)
c = st.columns(2)
c[0].download_button("Download PDF report", rp.pdf_bytes(sid), f"aegisai_{sid}.pdf", "application/pdf")
c[1].download_button("Download traceability CSV", rp.csv_bytes(sid), f"aegisai_{sid}_trace.csv", "text/csv")

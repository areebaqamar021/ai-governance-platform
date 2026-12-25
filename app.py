import streamlit as st  # pyright: ignore[reportMissingImports]

st.set_page_config(page_title="AI Governance Platform", page_icon="🛡️", layout="wide")

pg = st.navigation({
    "": [st.Page("views/home.py", title="Home", icon="🏠", default=True)],
    "Part A: Governance assessment": [
        st.Page("views/assessment.py", title="Assessment, Evidence & Pakistan lens", icon="🧭"),
    ],
    "Part B: AegisAI technical platform": [
        st.Page("pages/01_dashboard.py", title="Dashboard", icon="📊"),
        st.Page("pages/02_ai_registry.py", title="AI System Registry", icon="🗂️"),
        st.Page("pages/03_risk_assessment.py", title="Risk Assessment", icon="⚠️"),
        st.Page("pages/04_regulatory_mapping.py", title="Regulatory Mapping", icon="⚖️"),
        st.Page("pages/05_fairness_lab.py", title="Fairness & Explainability Lab", icon="🔬"),
        st.Page("pages/06_evidence_manager.py", title="Evidence Manager", icon="📎"),
        st.Page("pages/07_change_simulator.py", title="Change Simulator", icon="🔁"),
        st.Page("pages/08_reports.py", title="Reports", icon="📄"),
    ],
})
pg.run()

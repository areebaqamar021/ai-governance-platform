import streamlit as st

st.title("🛡️ AI Governance Platform")
st.caption("Policy-level assessment and technical evaluation in one place. Educational tool, not legal advice.")
st.warning("Scores are project-defined and illustrative. They are not official EU AI Act classifications, legal "
           "compliance determinations or legal advice. Regulatory mappings are marked UNVERIFIED until checked "
           "against the official texts.")
a, b = st.columns(2)
with a:
    st.subheader("Part A: Governance assessment")
    st.markdown("""
- EU AI Act style **risk-tier screening**
- 16-question **maturity assessment** (NIST AI RMF functions), with prioritised gaps
- **Evidence check**: upload a document and compare it with your self-ratings
- **Incident lessons**: real AI failures mapped to controls
- **Pakistan lens**: EU AI Act vs Pakistan's National AI Policy 2025
""")
with b:
    st.subheader("Part B: AegisAI technical platform")
    st.markdown("""
- **Registry** of AI systems (recruitment, finance, fashion demos)
- **Risk engine** (likelihood × impact, residual risk)
- **Regulatory mapping** to EU AI Act, GDPR, NIST AI RMF with sources
- **Evidence manager**: Regulation → Requirement → Risk → Control → Evidence → Review
- **Fairness and explainability lab** (Fairlearn-validated metrics, SHAP)
- **Change simulator** and PDF/CSV **reports**
""")
st.info("Part A answers *how mature is our governance and what does the law expect?* Part B answers *what does the "
        "system actually do, and can we trace each requirement to evidence?*")

# AI Governance Platform

One Streamlit app, two parts. Educational/research tool, not legal advice.

**Part A: Governance assessment** (`views/assessment.py`): EU AI Act style risk-tier screening, 16-question NIST AI RMF
maturity assessment with prioritised gaps, evidence check on uploaded documents, incident lessons, Pakistan lens
(EU AI Act vs National AI Policy 2025), markdown report, SQLite register of assessments.

**Part B: AegisAI** (`pages/`, `core/`, `database/`): system registry, likelihood × impact risk engine, regulatory mapping
(EU AI Act, GDPR, NIST AI RMF) with sources, evidence manager (Regulation → Requirement → Risk → Control → Evidence →
Review), fairness and explainability lab, change simulator, PDF/CSV reports.

## Run
    pip install -r requirements.txt
    streamlit run app.py
    pytest

Optional: `pip install shap` for SHAP explanations; place `UCI_Credit_Card.csv` in `data/finance/` to use the real
credit dataset (otherwise a labelled synthetic stand-in is used).

## Limits
Scores are illustrative. Regulatory mappings in `data/regulatory/mappings.json` and article references in
`questions.py` / `pakistan.py` must be checked against the official texts (see `research/`). Demo datasets are
synthetic. On Streamlit Community Cloud the SQLite files are not permanent.

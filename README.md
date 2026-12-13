# AI Governance Assessment Platform
Streamlit app that screens an AI system against EU AI Act risk tiers, scores governance
maturity across the NIST AI RMF functions, and tracks assessments over time.

## Features
- Risk tiering (Unacceptable / High / Limited / Minimal) with headline obligations per tier
- 16-question maturity assessment; every question cites EU AI Act articles and NIST AI RMF categories
- Prioritised gap list with suggested actions and legal sources
- Evidence check: upload a document and compare it with your self-ratings
- Incident lessons: real AI failures mapped to the controls that would have helped
- Pakistan lens: EU AI Act vs Pakistan's current position, with sources
- Markdown report export
- SQLite register of saved assessments, portfolio view and per-system trend

## Run
    pip install -r requirements.txt
    streamlit run app.py
    pip install pytest && pytest tests

## Limits
Educational screening tool, not legal advice. Tier thresholds are simplified heuristics.
Article references should be checked against the official EU AI Act and NIST AI RMF texts.
On Streamlit Community Cloud the SQLite file is not permanent; use a hosted DB for persistence.

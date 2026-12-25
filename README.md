# 🛡️ AI Governance Platform

**Live demo:** https://ai-governance-platform-areeba.streamlit.app/

An interactive platform that connects **AI governance policy** with **technical AI evaluation**. It helps assess how mature an organisation's AI governance is, maps AI systems to regulatory requirements (EU AI Act, GDPR, NIST AI RMF), tests models for fairness, and traces every requirement to a control and its evidence.

> **Educational and research prototype. Not legal advice.** Scores are project-defined and illustrative. They are not official EU AI Act classifications or compliance determinations.

---

## Why this project

AI governance is often treated as either a legal topic or a technical one. This project joins the two:

- **Part A** asks: *How mature is our governance, and what does the law expect of this kind of system?*
- **Part B** asks: *What does the system actually do, and can each requirement be traced to evidence?*

It also adds a **Pakistan lens**, comparing the EU approach with Pakistan's National AI Policy 2025, because most governance tools only look at the EU and US.

---

## Features

### Part A: Governance assessment
| Feature | What it does |
|---|---|
| Risk-tier screening | Classifies a use case against EU AI Act style tiers (prohibited, high-risk, transparency, minimal) |
| Maturity assessment | 16 questions across the NIST AI RMF functions (Govern, Map, Measure, Manage) with scoring against a tier-specific target |
| Priority gaps | Ranked list of the controls furthest from target |
| Evidence check | Upload a policy or model card (.txt, .md, .pdf) and compare it with your self-ratings (keyword-based first pass) |
| Incident lessons | Real AI failures mapped to the controls that would have helped |
| Pakistan lens | EU AI Act vs Pakistan's National AI Policy 2025, control by control, with source links |
| Reports and register | Markdown report download and a history of saved assessments |

### Part B: AegisAI technical platform
| Module | What it does |
|---|---|
| AI System Registry | Inventory of AI systems with owner, purpose, data, geography, level of human involvement |
| Risk Assessment Engine | Likelihood × Impact scoring over 8 risk categories, with reasons, mitigations, missing evidence, and residual risk |
| Regulatory Mapping | Rule-based mapping to EU AI Act, GDPR and NIST AI RMF, with source, version, and binding/voluntary flag |
| Evidence Manager | Traceability chain: Regulation → Requirement → Risk → Control → Evidence → Review |
| Fairness and Explainability Lab | Group metrics checked against Fairlearn, proxy-feature comparison, permutation importance and SHAP explanations |
| Change Simulator | Shows which assessments must be revisited, and why, when a system changes |
| Dashboard and Reports | Risk distribution, evidence coverage, pending reviews, PDF and CSV export |

Three demonstration scenarios are included: **recruitment** (candidate screening), **finance** (credit default), and **fashion/retail** (recommendations).

---

## Quick start

```bash
git clone <this-repo-url>
cd ai-governance-platform
pip install -r requirements.txt
streamlit run app.py
```

Run the tests:

```bash
pytest
```

**Optional**
- `pip install shap` for SHAP explanations. Without it the app falls back to linear contributions.
- Put `UCI_Credit_Card.csv` (UCI *Default of Credit Card Clients*) in `data/finance/` to use the real credit dataset. Otherwise a clearly labelled synthetic stand-in is used.

---

## Project structure

```
app.py                 Navigation entry point
views/                 Home page and Part A (assessment) page
pages/                 Part B pages (dashboard, registry, risk, mapping, fairness, evidence, change, reports)
core/                  Risk, regulatory, fairness, explainability, evidence, change and report engines
database/              SQLite schema and access layer
data/regulatory/       Regulatory mappings (JSON) with sources and versions
questions.py, logic.py, pakistan.py, incidents.py, evidence.py, db.py   Part A logic
research/              Methodology, regulatory sources, limitations
tests/                 Unit tests and page smoke tests
```

---

## Testing

The test suite covers risk scoring, regulatory applicability rules, fairness metrics validated against Fairlearn, evidence and traceability logic, change simulation, report generation, and a load test of every page.

---

## Method in brief

- **Risk score** = Likelihood (1-5) × Impact (1-5). Bands: Low 1-4, Medium 5-9, High 10-16, Critical 17-25.
- **Residual risk** reduces the score by up to 50% in proportion to controls that are both implemented and verified. The 50% cap is a modelling assumption.
- **Regulatory mapping** turns a system profile into tags (for example EU deployment, personal data, profiling, solely automated) and applies mappings whose conditions match.
- **Fairness** metrics are computed directly and validated against Fairlearn. No single metric is presented as proof that a model is unbiased.

Details are in [`research/methodology.md`](research/methodology.md).

---

## Limitations

- Scores are illustrative and are not legal classifications or compliance determinations.
- Regulatory mappings and article references are simplifications and are marked **unverified** until checked against the official texts. Check them before relying on them. See [`research/regulatory_sources.md`](research/regulatory_sources.md).
- Pakistan's position is a fast-moving area. Verify against current official sources.
- Demonstration datasets are synthetic and contain deliberately injected disparities. They show the method, not real-world behaviour.
- Fairness metrics can conflict with each other, and explanations describe model behaviour, not real-world causes.
- The evidence check uses keyword matching and is a first-pass signal only.
- On Streamlit Community Cloud, the SQLite databases are not permanent and reset on restart.

More in [`research/limitations.md`](research/limitations.md).

---

## Tech stack

Python · Streamlit · SQLite · Pandas · NumPy · scikit-learn · Fairlearn · SHAP (optional) · Plotly · ReportLab · pypdf · pytest

---

## Author

Built by **Areeba**, computer science graduate, as an applied AI governance project.

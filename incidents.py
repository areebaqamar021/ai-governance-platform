"""Hand-curated sample of well-documented AI failures, mapped to governance controls.
The control mapping is the author's analytical judgement from public reporting."""
from questions import HIGH_RISK, TRANSPARENCY

CHAT = TRANSPARENCY[0]
INCIDENTS = [
    {"name": "Amazon experimental recruiting tool", "year": 2018, "domain": HIGH_RISK[3],
     "failed": ["ME2", "M3"], "source": "Reuters, 2018",
     "summary": "An internal CV-ranking model reportedly learned to downgrade women's CVs from "
                "historical hiring data; the project was abandoned."},
    {"name": "COMPAS recidivism scores", "year": 2016, "domain": HIGH_RISK[7],
     "failed": ["ME2", "ME4", "MA2"], "source": "ProPublica, 2016 (methodology disputed by the vendor)",
     "summary": "Analysis alleged higher false-positive rates for Black defendants in a risk score "
                "used in US courts; fairness definitions and findings remain debated."},
    {"name": "Dutch childcare benefits scandal", "year": 2021, "domain": HIGH_RISK[4],
     "failed": ["M2", "ME2", "MA2", "MA4"], "source": "Dutch parliamentary inquiry; Dutch DPA findings",
     "summary": "Risk-profiling and weak human review contributed to thousands of families being "
                "wrongly accused of fraud; the Dutch government resigned in January 2021."},
    {"name": "Robodebt (Australia)", "year": 2023, "domain": HIGH_RISK[4],
     "failed": ["MA2", "M4", "MA4", "G1"], "source": "Royal Commission into the Robodebt Scheme, 2023",
     "summary": "Automated income-averaging raised unlawful welfare debts; the Royal Commission "
                "criticised the lack of legal checks, oversight and redress."},
    {"name": "Clearview AI face database", "year": 2022, "domain": HIGH_RISK[0],
     "failed": ["M3", "M4"], "source": "Decisions by data protection authorities (e.g. Italy, France, Greece)",
     "summary": "Images were scraped at scale without a lawful basis; several European regulators "
                "fined the company and ordered deletion."},
    {"name": "Healthcare risk algorithm using cost as a proxy", "year": 2019, "domain": HIGH_RISK[4],
     "failed": ["M3", "ME2"], "source": "Obermeyer et al., Science, 2019",
     "summary": "A widely used algorithm used past healthcare spending as a proxy for need, "
                "under-prioritising Black patients with the same level of illness."},
    {"name": "Air Canada chatbot liability", "year": 2024, "domain": CHAT,
     "failed": ["ME1", "MA2", "G1"], "source": "Moffatt v. Air Canada, BC Civil Resolution Tribunal, 2024",
     "summary": "A tribunal held the airline responsible for wrong refund information given by its "
                "website chatbot."},
    {"name": "Microsoft Tay chatbot", "year": 2016, "domain": CHAT,
     "failed": ["ME3", "MA3"], "source": "Microsoft statements, 2016",
     "summary": "A learning chatbot was manipulated by users into offensive output and taken "
                "offline within about a day."},
]


def relevant(high_risk_selected, transparency_selected):
    out = []
    for inc in INCIDENTS:
        match = inc["domain"] in list(high_risk_selected) + list(transparency_selected)
        out.append({**inc, "match": match})
    return sorted(out, key=lambda i: not i["match"])

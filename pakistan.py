"""Pakistan context vs EU AI Act. Based on public sources found Dec 2026; verify before relying."""
ROWS = [
    ("Binding AI-specific law",
     "EU AI Act (Regulation 2024/1689) in force, with phased application dates.",
     "National AI Policy 2025, approved by the federal cabinet in July 2025. A policy framework, not a statute."),
    ("Risk classification",
     "Four tiers (prohibited, high, limited, minimal) set in law.",
     "No statutory risk tiers. The policy sets responsible-AI principles."),
    ("Data protection law",
     "GDPR in force and enforced.",
     "Personal Data Protection Bill 2023 is still a draft; sources in late 2026 report no operative data protection law."),
    ("Regulator",
     "EU AI Office plus national authorities.",
     "A National Commission for Personal Data Protection, with an AI Regulatory Directorate, is proposed in the draft bill but cannot exist until it passes."),
    ("Penalties",
     "Up to EUR 35 million or 7% of turnover for prohibited practices.",
     "Draft bill proposes fines up to USD 2 million for unlawful processing; no privacy fines publicly reported as of Jan 2025."),
    ("Online harms and speech",
     "Digital Services Act and others.",
     "Prevention of Electronic Crimes Act 2016, amended in 2025."),
]
TAKEAWAYS = [
    "A Pakistan-based organisation has no statutory AI duties yet, so the EU AI Act and NIST AI RMF work as voluntary benchmarks.",
    "The EU AI Act can still apply to providers outside the EU when their system's output is used in the EU (Art. 2), which matters for remote and export work.",
    "The biggest gap is the missing data protection law, which the AI policy leans on.",
]
SOURCES = [
    ("OECD.AI Policy Navigator: National AI Policy 2025", "https://oecd.ai/en/dashboards/policy-initiatives/national-artificial-intelligence-policy-2025"),
    ("Chambers: Data Protection and Privacy 2026, Pakistan", "https://gpg-pdf.chambers.com/data-protection-and-privacy-2026/362/"),
    ("Digital Rights Foundation analysis of the policy", "https://digitalrightsfoundation.pk/wp-content/uploads/2026/05/DRF-Analyses-Pakistans-National-AI-Policy-2025.pdf"),
    ("Dawn: Governance, protecting Pakistan's personal data", "https://www.dawn.com/news/2016342/governance-protecting-pakistans-personal-data"),
]

# Control-by-control reading of Pakistan's National AI Policy 2025 (paraphrased; section numbers are
# the policy's own). The policy is not a statute; its own action matrix (item 15) says there is
# currently "no provision for AI regulation". Verify each row against the PDF.
STATED, PARTLY, NONE = "Stated in policy", "Partly covered", "Not addressed"
CONTROL_MAP = {
    "G1": (PARTLY, "Implementation mechanism; 3.2(e); Action Matrix 15",
           "Creates a national AI Council and plans an AI Directorate and algorithmic accountability framework. No duty on organisations to name an owner per system."),
    "G2": (STATED, "2.1, 2.2",
           "National training targets including AI ethics, and training of all public servants on AI and data protection by 2027. No obligation on private deployers."),
    "G3": (PARTLY, "3.6, 4.1",
           "Plans governance and compliance audits for open-source AI in data-sensitive organisations, and a ranking system to evaluate AI solutions. No vendor due-diligence duty."),
    "G4": (NONE, "-", "Nothing found on escalation, rollback or retiring systems."),
    "M1": (PARTLY, "3.2(b)",
           "Disclosure of AI use and a public register of public-sector AI systems. Purpose and limits documentation is not required."),
    "M2": (STATED, "3.2(c)",
           "States that lifecycle evaluations and impact assessments will be mandated for high-impact AI. The text I read does not define 'high-impact'."),
    "M3": (PARTLY, "1.5, 5.2, 3.5, 3.7",
           "Data standards, quality assurance, centralised datasets, and licensed datasets for generative AI. Consent and provenance rules are left to the draft data protection law."),
    "M4": (PARTLY, "Foreword; 2.3; 6.5",
           "Says it links with the draft Personal Data Protection Act, and aims to align regulation and IP law with international practice."),
    "ME1": (PARTLY, "3.8, 4.1",
            "Regulatory sandboxes and a ranking system for AI solutions. No required performance metrics or testing."),
    "ME2": (PARTLY, "Ethical objectives (a); 2.1.3(a)",
            "Fairness is a stated objective, and gender bias in AI is singled out. No requirement to test for bias."),
    "ME3": (STATED, "3.1, 3.5",
            "Security guidelines across the lifecycle, a stated mandate to prevent harms and vulnerabilities, and regular security audits. Strongest area."),
    "ME4": (PARTLY, "3.2(b), 3.2(e)",
            "Transparency, disclosure and a framework for third-party auditing of AI decisions. No individual right to an explanation."),
    "MA1": (PARTLY, "3.2(c), 3.2(d)",
            "Evaluations for emerging risks and regular audits. No risk management system required."),
    "MA2": (STATED, "3.2(a)",
            "Human oversight mechanisms for critical AI operations, particularly high-risk scenarios."),
    "MA3": (PARTLY, "3.1(b), 3.2(d)",
            "Real-time threat monitoring and regular audits. No duty to monitor deployed models for drift or misuse."),
    "MA4": (PARTLY, "3.2(e)",
            "Auditing and redress for unwarranted outcomes. No duty to report incidents."),
}
TAKEAWAYS.append("The policy names many EU-style controls as intentions, but it is not enforceable. Its own action "
                 "matrix says there is currently no provision for AI regulation, and it plans an AI Directorate "
                 "under the data protection commission, which depends on the data protection bill passing.")

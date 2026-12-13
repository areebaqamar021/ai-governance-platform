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

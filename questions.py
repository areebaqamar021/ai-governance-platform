"""Static data: EU AI Act screening lists and NIST AI RMF-based maturity questions."""

# --- Step 2: EU AI Act-style risk screening -------------------------------
PROHIBITED = [
    "Social scoring of people by public or private actors (Art. 5)",
    "Subliminal or manipulative techniques that distort behaviour (Art. 5)",
    "Exploiting vulnerabilities of age, disability or social situation (Art. 5)",
    "Emotion recognition in workplaces or education (Art. 5)",
    "Untargeted scraping of faces to build recognition databases (Art. 5)",
    "Real-time remote biometric ID in public spaces for law enforcement (Art. 5)",
]

HIGH_RISK = [
    "Biometric identification or categorisation",
    "Critical infrastructure (energy, water, transport, digital)",
    "Education and vocational training (admissions, grading, proctoring)",
    "Employment and worker management (hiring, promotion, monitoring)",
    "Access to essential services (credit scoring, insurance, benefits)",
    "Law enforcement",
    "Migration, asylum and border control",
    "Justice and democratic processes",
]

TRANSPARENCY = [
    "Interacts directly with people (chatbot / assistant)",
    "Generates synthetic images, audio, video or text",
    "Performs emotion recognition or biometric categorisation",
]

# Minimum average maturity expected for each tier (0-3 scale), plus the
# per-question score below which an item is flagged as a gap.
TIERS = {
    "Minimal": {"target": 1.0, "item_floor": 1},
    "Limited": {"target": 1.5, "item_floor": 2},
    "High": {"target": 2.25, "item_floor": 3},
}

# --- Step 3: maturity assessment (organised by NIST AI RMF functions) -----
SCALE = {
    0: "Not in place",
    1: "Ad hoc",
    2: "Documented",
    3: "Documented and monitored",
}

FUNCTIONS = ["Govern", "Map", "Measure", "Manage"]

QUESTIONS = [
    # GOVERN
    ("G1", "Govern", "An AI policy exists and a named person is accountable for each AI system.",
     "Write a short AI policy and assign an accountable owner per system."),
    ("G2", "Govern", "Staff building or using the system are trained on AI risk and responsible use.",
     "Run role-based AI risk training and keep attendance records."),
    ("G3", "Govern", "Third-party models, data and vendors are assessed for AI risk before use.",
     "Add an AI vendor due-diligence checklist to procurement."),
    ("G4", "Govern", "There is a process to escalate issues and to retire or roll back the system.",
     "Define escalation paths and a decommissioning procedure."),
    # MAP
    ("M1", "Map", "Intended purpose, users and deployment context are documented.",
     "Create a system card stating purpose, users, context and known limits."),
    ("M2", "Map", "Impacts on affected people and groups have been assessed.",
     "Complete an impact assessment, including fundamental-rights and bias risks."),
    ("M3", "Map", "Data sources, provenance, consent and quality are documented.",
     "Document datasets (datasheets) with source, licence, consent and quality checks."),
    ("M4", "Map", "Applicable laws and standards (data protection, sector rules) are identified.",
     "Build a regulatory register mapping each obligation to an owner."),
    # MEASURE
    ("ME1", "Measure", "Performance is tested against defined metrics before and after release.",
     "Set acceptance metrics and a repeatable test suite."),
    ("ME2", "Measure", "Bias and fairness are tested across relevant groups.",
     "Run subgroup performance and fairness tests; record results."),
    ("ME3", "Measure", "Robustness and security (adversarial input, data leakage) are tested.",
     "Add red-teaming and security testing to the release checklist."),
    ("ME4", "Measure", "Decisions can be explained to users and reviewers.",
     "Provide user-facing explanations and internal model documentation."),
    # MANAGE
    ("MA1", "Manage", "Risks are prioritised and have owners and treatment plans.",
     "Keep a risk register with severity, owner and mitigation per risk."),
    ("MA2", "Manage", "Meaningful human oversight exists for consequential outputs.",
     "Define human-in-the-loop checkpoints and override authority."),
    ("MA3", "Manage", "The system is monitored in production for drift and misuse.",
     "Set up monitoring, alert thresholds and periodic review dates."),
    ("MA4", "Manage", "Incidents are logged and affected people can seek redress.",
     "Create an incident log and a contact and appeal route for users."),
]

# --- Legal / framework sources per question (verify against official texts) ---
SOURCES = {
    "G1": "EU AI Act Art. 17; NIST GOVERN 1-2",
    "G2": "EU AI Act Art. 4 (AI literacy); NIST GOVERN 2",
    "G3": "EU AI Act Art. 25 (value chain); NIST GOVERN 6",
    "G4": "EU AI Act Art. 20 (corrective actions); NIST GOVERN 1",
    "M1": "EU AI Act Art. 11 + Annex IV, Art. 13; NIST MAP 1",
    "M2": "EU AI Act Art. 27 (fundamental rights impact assessment); NIST MAP 5",
    "M3": "EU AI Act Art. 10; GDPR Art. 5-6",
    "M4": "EU AI Act Art. 8; NIST GOVERN 1",
    "ME1": "EU AI Act Art. 15; NIST MEASURE 1-2",
    "ME2": "EU AI Act Art. 10(2) (bias examination); NIST MEASURE 2",
    "ME3": "EU AI Act Art. 15 (robustness, cybersecurity); NIST MEASURE 2",
    "ME4": "EU AI Act Art. 13, Art. 86; NIST MEASURE 2",
    "MA1": "EU AI Act Art. 9 (risk management system); NIST MANAGE 1",
    "MA2": "EU AI Act Art. 14 (human oversight); NIST GOVERN 3",
    "MA3": "EU AI Act Art. 72 (post-market monitoring), Art. 12 (logging); NIST MANAGE 4",
    "MA4": "EU AI Act Art. 73 (serious incidents), Art. 86; NIST MANAGE 4",
}

# Headline obligations per tier (simplified summary, not legal advice)
OBLIGATIONS = {
    "Unacceptable": ["Prohibited under Art. 5: do not place on the market or deploy."],
    "High": ["Risk management system (Art. 9)", "Data governance (Art. 10)",
             "Technical documentation (Art. 11) and logging (Art. 12)",
             "Transparency to deployers (Art. 13) and human oversight (Art. 14)",
             "Accuracy, robustness, cybersecurity (Art. 15)",
             "Quality management system (Art. 17), conformity assessment (Art. 43)",
             "EU database registration (Art. 49) and post-market monitoring (Art. 72)"],
    "Limited": ["Tell people they are interacting with AI (Art. 50)",
                "Label synthetic content (Art. 50)", "AI literacy for staff (Art. 4)"],
    "Minimal": ["No specific obligations beyond AI literacy (Art. 4)",
                "Voluntary codes of conduct encouraged (Art. 95)"],
}

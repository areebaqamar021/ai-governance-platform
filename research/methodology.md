# Methodology (draft, edit as the research develops)

**Central contribution:** a traceable framework linking AI system risks, regulatory requirements, technical
evaluations and organisational evidence across multiple industries.

1. **System profile -> tags.** Registry fields are converted to tags (eu, personal_data, profiling,
   industry:X, high_risk_candidate, solely_automated). See `core/regulatory_engine.py`.
2. **Mapping.** `data/regulatory/mappings.json` holds each requirement with: framework, binding/voluntary,
   applicability tags, risk category, control, evidence, source, jurisdiction, version, verification status.
   A requirement applies when all `requires` tags are present (and any one of `requires_any`).
3. **Risk scoring.** Likelihood x Impact on 1-5; bands Low 1-4, Medium 5-9, High 10-16, Critical 17-25.
   Starting values are heuristics (`risk_engine.suggest`) that the assessor must confirm.
   Residual = score x (1 - 0.5 x share of controls both Implemented and Verified). The 0.5 cap is a modelling
   assumption and should be justified or tested in the paper.
4. **Evidence.** Controls are generated from mappings; "Verified" requires an evidence reference.
5. **Fairness.** Group metrics computed directly and validated against Fairlearn in `tests/test_fairness.py`.
6. **Change simulation.** Rule table `change_engine.R` maps change types to reassessment areas with reasons;
   changes that alter system tags also show newly applicable requirements.

## Evaluation plan (to complete)
One documented test case per industry; record expected vs actual results. Suggested: TalentRank before/after
"automate a human-reviewed decision"; CreditLens with/without named owner; StyleMatch with/without profiling.

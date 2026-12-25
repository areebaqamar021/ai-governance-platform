from core import regulatory_engine as reg

REQUIRED = ["id", "framework", "requirement", "binding", "characteristic", "risk_category", "control", "evidence",
            "source", "jurisdiction", "version"]


def test_every_mapping_is_complete_and_unique():
    ms = reg.load_mappings()
    assert len({m["id"] for m in ms}) == len(ms)
    for m in ms:
        assert all(m.get(k) not in (None, "", []) for k in REQUIRED), m["id"]


def test_binding_flag_matches_framework():
    for m in reg.load_mappings():
        assert m["binding"] == (m["framework"] != "NIST AI RMF")


def _sys(**k):
    base = dict(industry="recruitment", geography="EU", uses_personal_data=1, uses_profiling=0,
                human_involvement="Human-in-the-loop")
    return {**base, **k}


def ids(s):
    return {m["id"] for m in reg.map_system(s)}


def test_recruitment_is_flagged_annex_iii_but_fashion_is_not():
    assert "AIA-A6-A3-4" in ids(_sys())
    assert "AIA-A6-A3-4" not in ids(_sys(industry="fashion"))
    assert "AIA-A14" not in ids(_sys(industry="fashion"))


def test_non_eu_system_gets_no_eu_binding_requirements():
    got = ids(_sys(geography="Pakistan"))
    assert all(i.startswith("NIST") for i in got)


def test_art22_only_when_solely_automated():
    assert "GDPR-22" not in ids(_sys())
    assert "GDPR-22" in ids(_sys(human_involvement="Full automation"))


def test_dpia_requires_profiling_or_high_stakes():
    assert "GDPR-35" in ids(_sys(industry="fashion", uses_profiling=1))
    assert "GDPR-35" not in ids(_sys(industry="fashion", uses_profiling=0))


def test_geography_expansion_adds_requirements():
    new = reg.diff_mappings(_sys(geography="Pakistan"), _sys(geography="Pakistan, EU"))
    assert any(m["framework"] == "GDPR" for m in new)

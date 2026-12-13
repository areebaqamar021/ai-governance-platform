import plotly.graph_objects as go
import streamlit as st

import db
import evidence
import incidents
import logic
import pakistan
from questions import (FUNCTIONS, HIGH_RISK, OBLIGATIONS, PROHIBITED, QUESTIONS,
                       SCALE, TIERS, TRANSPARENCY)

st.set_page_config(page_title="AI Governance Assessment", page_icon="🧭", layout="wide")
ss = st.session_state

st.title("🧭 AI Governance Assessment Platform")
st.caption("Screen an AI system against EU AI Act risk tiers, assess governance maturity "
           "with NIST AI RMF functions, and track assessments over time. "
           "Educational tool, not legal advice.")

tabs = st.tabs(["1. Profile", "2. Risk screening", "3. Maturity", "4. Results", "5. Register",
                "6. Evidence check", "7. Incident lessons", "8. Pakistan lens"])

with tabs[0]:
    st.text_input("AI system name", key="sys_name", placeholder="e.g. CV screening assistant")
    st.text_input("Accountable owner", key="sys_owner")
    st.text_area("Purpose and context", key="sys_purpose",
                 placeholder="What does it do, for whom, and what decisions does it influence?")

with tabs[1]:
    st.markdown("Select everything that applies. The most severe tier wins.")
    st.multiselect("Prohibited practices", PROHIBITED, key="prohibited")
    st.multiselect("High-risk areas (Annex III style)", HIGH_RISK, key="high_risk")
    st.multiselect("Transparency obligations", TRANSPARENCY, key="transparency")
    st.info(f"Current classification: **{logic.classify(ss.get('prohibited', []), ss.get('high_risk', []), ss.get('transparency', []))[0]}**")

with tabs[2]:
    st.markdown("Rate how mature each control is for **this** system.")
    for func in FUNCTIONS:
        st.subheader(func)
        for qid, f, text, _ in QUESTIONS:
            if f == func:
                st.radio(f"**{qid}.** {text}", list(SCALE), format_func=SCALE.get,
                         index=None, horizontal=True, key=qid)

with tabs[3]:
    tier, reasons = logic.classify(ss.get("prohibited", []), ss.get("high_risk", []),
                                   ss.get("transparency", []))
    answers = {q[0]: ss.get(q[0]) for q in QUESTIONS}
    res = logic.score(answers)
    gap_list = logic.gaps(answers, tier)

    if tier == "Unacceptable":
        st.error("Risk tier: UNACCEPTABLE. This use case matches a prohibited practice.")
    else:
        target = TIERS[tier]["target"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Risk tier", tier)
        c2.metric("Overall maturity", f"{res['overall']:.2f} / 3",
                  f"{res['overall'] - target:+.2f} vs target {target}")
        c3.metric("Answered", f"{res['answered']} / {res['total']}")
        if res["answered"] < res["total"]:
            st.warning("Unanswered questions count as 0. Complete tab 3 for an accurate result.")

        vals = [res["by_function"][f] for f in FUNCTIONS]
        radar = go.Figure(go.Scatterpolar(r=vals + vals[:1], theta=FUNCTIONS + FUNCTIONS[:1],
                                          fill="toself", name="Score"))
        radar.add_trace(go.Scatterpolar(r=[target] * 5, theta=FUNCTIONS + FUNCTIONS[:1],
                                        mode="lines", name="Target"))
        radar.update_layout(polar={"radialaxis": {"range": [0, 3]}}, height=380,
                            margin={"t": 20, "b": 20})
        st.plotly_chart(radar, width="stretch")

    with st.expander("Headline legal obligations for this tier", expanded=True):
        for o in OBLIGATIONS[tier]:
            st.markdown(f"- {o}")

    if tier != "Unacceptable":
        st.subheader("Priority gaps")
        if gap_list:
            st.dataframe(gap_list, hide_index=True, width="stretch")
        else:
            st.success("All items meet the target for this tier.")

    report = logic.build_report(ss.get("sys_name"), ss.get("sys_owner"), tier, reasons, res, gap_list)
    b1, b2 = st.columns(2)
    b1.download_button("Download report (.md)", report, file_name="ai_governance_report.md")
    if b2.button("Save to register"):
        db.save(ss.get("sys_name") or "Unnamed system", ss.get("sys_owner") or "",
                tier, res["overall"], answers)
        st.success("Saved. See the Register tab.")

with tabs[4]:
    df = db.all_assessments()
    if df.empty:
        st.info("No saved assessments yet. Save one from the Results tab.")
    else:
        latest = df.groupby("name").tail(1)
        st.subheader("All systems (latest assessment)")
        st.dataframe(latest[["name", "owner", "tier", "overall", "created"]],
                     hide_index=True, width="stretch")
        fig = go.Figure(go.Bar(x=latest["name"], y=latest["overall"], text=latest["tier"]))
        fig.update_layout(yaxis={"range": [0, 3], "title": "Maturity"}, height=320)
        st.plotly_chart(fig, width="stretch")
        pick = st.selectbox("View history for", sorted(df["name"].unique()))
        st.line_chart(df[df["name"] == pick].set_index("created")["overall"])

QTEXT = {q[0]: q[2] for q in QUESTIONS}

with tabs[5]:
    st.markdown("Upload a model card, policy or technical document (.txt, .md, .pdf). The app looks for "
                "evidence of each control and compares it with what you claimed in tab 3.")
    st.caption("Keyword matching is a first-pass signal, not proof. Always read the evidence yourself.")
    up = st.file_uploader("Document", type=["txt", "md", "pdf"])
    if up:
        found = evidence.find_evidence(evidence.extract_text(up.name, up.getvalue()))
        rows = [{"id": q[0], "control": q[2], "you rated": SCALE.get(ss.get(q[0]), "Not answered"),
                 "verdict": evidence.verdict(ss.get(q[0]), found[q[0]]),
                 "evidence found": " | ".join(found[q[0]]) or "none"} for q in QUESTIONS]
        claimed = [r for r in rows if r["verdict"] in ("Supported", "Unsupported claim")]
        if claimed:
            ok = sum(r["verdict"] == "Supported" for r in claimed)
            st.metric("Claims backed by the document", f"{ok} / {len(claimed)}")
        st.dataframe(rows, hide_index=True, width="stretch")

with tabs[6]:
    st.markdown("Real failures mapped to the controls that would have helped. Starred cases match "
                "your screening answers, and each shows how **your** system rates on those controls.")
    st.caption("Small hand-curated sample from public reporting; the control mapping is the author's "
               "judgement. For more data, see the free AI Incident Database (incidentdatabase.ai).")
    for inc in incidents.relevant(ss.get("high_risk", []), ss.get("transparency", [])):
        with st.expander(f"{'⭐ ' if inc['match'] else ''}{inc['name']} ({inc['year']})"):
            st.write(inc["summary"])
            st.caption(f"Area: {inc['domain']}  |  Source: {inc['source']}")
            for cid in inc["failed"]:
                st.markdown(f"- **{cid}** {QTEXT[cid]}  \nYour rating: **{SCALE.get(ss.get(cid), 'Not answered')}**")

with tabs[7]:
    st.markdown("How the EU model compares with Pakistan's current position (checked Dec 2026).")
    st.dataframe([{"Dimension": d, "EU AI Act": e, "Pakistan": p} for d, e, p in pakistan.ROWS],
                 hide_index=True, width="stretch")
    st.subheader("What this means")
    for t in pakistan.TAKEAWAYS:
        st.markdown(f"- {t}")
    st.subheader("Control by control: what does the National AI Policy 2025 say?")
    st.caption("Paraphrased reading with the policy's own section numbers. It is a policy, not a law. "
               "Check each row against the PDF.")
    cm = pakistan.CONTROL_MAP
    counts = {k: sum(v[0] == k for v in cm.values()) for k in (pakistan.STATED, pakistan.PARTLY, pakistan.NONE)}
    m1, m2, m3 = st.columns(3)
    m1.metric(pakistan.STATED, counts[pakistan.STATED]); m2.metric(pakistan.PARTLY, counts[pakistan.PARTLY])
    m3.metric(pakistan.NONE, counts[pakistan.NONE])
    st.dataframe([{"id": q[0], "control": q[2], "your rating": SCALE.get(ss.get(q[0]), "Not answered"),
                   "Pakistan policy": cm[q[0]][0], "policy section": cm[q[0]][1], "what it says": cm[q[0]][2]}
                  for q in QUESTIONS], hide_index=True, width="stretch")
    st.caption("Laws change quickly. Verify against current official sources before relying on this.")
    for title, url in pakistan.SOURCES:
        st.markdown(f"- [{title}]({url})")

import json
import plotly.express as px
import streamlit as st
from core import datasets as ds
from core import explainability as xp
from core import fairness_engine as fe
from database import db_manager as db

db.init_db()
st.title("Fairness and Explainability Laboratory")
key = st.selectbox("Demonstration dataset", list(ds.CONFIG), format_func=lambda k: ds.CONFIG[k]["label"])
cfg = ds.CONFIG[key]
drop_proxy = st.checkbox(f"Drop proxy feature(s) {cfg['proxy']}", False) if cfg["proxy"] else False


@st.cache_data(show_spinner=False)
def run(key, drop_proxy):
    return ds.train(key, drop_proxy)


t = run(key, drop_proxy)
if t["synthetic"]:
    st.info("This dataset is SYNTHETIC and contains illustrative, deliberately injected disparities. Findings "
            "demonstrate the method, not real-world behaviour.")
else:
    st.info("Using the UCI Default of Credit Card Clients dataset. Its attributes (e.g. sex) are for demonstration "
            "only; using them in real credit decisions would raise serious legal and ethical issues.")

st.header("1. Dataset inspection")
st.dataframe(t["df"].head(10), use_container_width=True)
st.dataframe(fe.dataset_inspection(t["df"]), use_container_width=True)

st.header("2. Model performance")
perf = fe.overall_performance(t["y_test"], t["pred"])
cols = st.columns(4)
for c, (k, v) in zip(cols, perf.items()):
    c.metric(k.title(), f"{v:.3f}")
st.caption(f"Positive prediction means: {cfg['positive_meaning']}. Sensitive attribute: **{cfg['sensitive']}**.")

st.header("3. Group-based fairness")
gt = fe.group_table(t["y_test"], t["pred"], t["sensitive_test"])
st.dataframe(gt.round(3), use_container_width=True, hide_index=True)
st.plotly_chart(px.bar(gt, x="group", y=["selection_rate", "tpr", "fpr"], barmode="group"), use_container_width=True)
fm = fe.fairness_metrics(t["y_test"], t["pred"], t["sensitive_test"])
ratio = fe.four_fifths_ratio(t["pred"], t["sensitive_test"])
for k, v in fm.items():
    what, limit = fe.METRIC_INFO[k]
    st.markdown(f"**{k}: {v:.3f}**. {what} _Limitation: {limit}_")
st.markdown(f"**Selection-rate ratio (80% rule heuristic): {ratio:.2f}**. A screening signal only, not a legal test.")
st.warning("Fairness metrics can conflict with each other, and none of them proves a model is unbiased. "
           "Interpret results together with context, label quality and legal advice.")

systems = db.query_df("SELECT id, name FROM systems")
sid = st.selectbox("Attach this evaluation to system", systems.id,
                   format_func=lambda i: systems.set_index("id").loc[i, "name"])
if st.button("Save fairness run to system record"):
    db.execute("INSERT INTO fairness_runs (system_id,dataset,metrics_json) VALUES (?,?,?)",
               (sid, cfg["label"] + (" (proxy dropped)" if drop_proxy else ""),
                json.dumps({**fm, "80% ratio": ratio, **perf})))
    st.success("Saved.")

st.header("4. Explainability")
imp = xp.global_importance(t["model"], t["X_test"], t["y_test"])
st.plotly_chart(px.bar(imp[::-1], orientation="h", labels={"value": "Permutation importance (F1 drop)", "index": ""}),
                use_container_width=True)
cand = xp.data_minimisation_candidates(imp)
if cand:
    st.markdown("**Data-minimisation review candidates** (little effect on performance): " + ", ".join(cand))
if cfg["proxy"] and not drop_proxy:
    st.markdown(f"**Proxy check:** `{cfg['proxy'][0]}` is correlated with the sensitive attribute. Compare results with the "
                "box above ticked.")
idx = st.number_input("Test row to explain", 0, len(t["X_test"]) - 1, 0)
contrib, method = xp.local_explanation(t["model"], t["X_train"], t["X_test"].iloc[[int(idx)]])
st.caption(f"Method: {method}")
st.plotly_chart(px.bar(contrib[::-1], orientation="h", labels={"value": "Contribution to predicted outcome", "index": ""}),
                use_container_width=True)
st.caption("Explanations describe the model, not the real-world causes of an outcome.")

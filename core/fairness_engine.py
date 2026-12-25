"""Fairness metrics implemented directly (testable against Fairlearn)."""
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

METRIC_INFO = {
    "Demographic parity difference": ("Largest gap between groups in the rate of positive predictions.",
        "Ignores whether groups genuinely differ in the true outcome; can conflict with equal opportunity."),
    "Equal opportunity difference": ("Largest gap between groups in true positive rate.",
        "Only looks at people whose true label is positive; says nothing about false positives."),
    "False positive rate gap": ("Largest gap between groups in false positive rate.",
        "Depends on label quality; historical labels may themselves be biased."),
    "False negative rate gap": ("Largest gap between groups in false negative rate.",
        "Same caveat as above; small groups give unstable estimates."),
}


def _rates(y, p):
    y, p = np.asarray(y), np.asarray(p)
    tp, fp = ((y == 1) & (p == 1)).sum(), ((y == 0) & (p == 1)).sum()
    fn, tn = ((y == 1) & (p == 0)).sum(), ((y == 0) & (p == 0)).sum()
    div = lambda a, b: float(a / b) if b else float("nan")
    return dict(selection_rate=float(p.mean()) if len(p) else float("nan"),
                tpr=div(tp, tp + fn), fpr=div(fp, fp + tn), fnr=div(fn, fn + tp))


def group_table(y_true, y_pred, groups) -> pd.DataFrame:
    rows = []
    for g in sorted(pd.unique(groups)):
        m = np.asarray(groups) == g
        r = _rates(np.asarray(y_true)[m], np.asarray(y_pred)[m])
        rows.append(dict(group=g, n=int(m.sum()),
                         accuracy=accuracy_score(np.asarray(y_true)[m], np.asarray(y_pred)[m]),
                         precision=precision_score(np.asarray(y_true)[m], np.asarray(y_pred)[m], zero_division=0),
                         recall=recall_score(np.asarray(y_true)[m], np.asarray(y_pred)[m], zero_division=0),
                         f1=f1_score(np.asarray(y_true)[m], np.asarray(y_pred)[m], zero_division=0), **r))
    return pd.DataFrame(rows)


def _gap(series):
    s = series.dropna()
    return float(s.max() - s.min()) if len(s) else float("nan")


def fairness_metrics(y_true, y_pred, groups) -> dict:
    t = group_table(y_true, y_pred, groups)
    return {"Demographic parity difference": _gap(t.selection_rate),
            "Equal opportunity difference": _gap(t.tpr),
            "False positive rate gap": _gap(t.fpr),
            "False negative rate gap": _gap(t.fnr)}


def overall_performance(y_true, y_pred) -> dict:
    return dict(accuracy=accuracy_score(y_true, y_pred), precision=precision_score(y_true, y_pred, zero_division=0),
                recall=recall_score(y_true, y_pred, zero_division=0), f1=f1_score(y_true, y_pred, zero_division=0))


def four_fifths_ratio(y_pred, groups) -> float:
    """Min/max selection-rate ratio (the '80% rule' heuristic; a screening signal, not a legal test)."""
    t = group_table(np.zeros(len(y_pred)), y_pred, groups)
    return float(t.selection_rate.min() / t.selection_rate.max()) if t.selection_rate.max() > 0 else float("nan")


def dataset_inspection(df: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(dict(dtype=df.dtypes.astype(str), missing=df.isna().sum(),
                             missing_pct=(df.isna().mean() * 100).round(2), unique=df.nunique()))

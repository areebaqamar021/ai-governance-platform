"""Global and local explanations. Uses SHAP when available, falls back to linear contributions."""
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance


def global_importance(model, X: pd.DataFrame, y) -> pd.Series:
    r = permutation_importance(model, X, y, n_repeats=5, random_state=0, scoring="f1")
    return pd.Series(r.importances_mean, index=X.columns).sort_values(ascending=False)


def local_explanation(model, X_background: pd.DataFrame, row: pd.DataFrame):
    """Return (contributions Series, method). Positive = pushes prediction toward the positive class."""
    try:
        import shap
        bg = X_background.sample(min(100, len(X_background)), random_state=0)
        explainer = shap.Explainer(lambda d: model.predict_proba(pd.DataFrame(d, columns=X_background.columns))[:, 1], bg)
        vals = explainer(row).values[0]
        return pd.Series(vals, index=row.columns).sort_values(key=abs, ascending=False), "SHAP (permutation explainer)"
    except Exception:
        scaler, clf = model.named_steps["scale"], model.named_steps["clf"]
        z = (row.values[0] - scaler.mean_) / scaler.scale_
        vals = clf.coef_[0] * z
        return pd.Series(vals, index=row.columns).sort_values(key=abs, ascending=False), \
            "Linear contributions (coefficient x standardised value, log-odds scale)"


def data_minimisation_candidates(importance: pd.Series, threshold: float = 0.002) -> list[str]:
    """Features whose removal barely affects performance: candidates for review under GDPR Art. 5(1)(c)."""
    return [f for f, v in importance.items() if v < threshold]

"""Demonstration datasets. All synthetic unless the UCI file is placed in data/finance/."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
UCI_PATH = ROOT / "data" / "finance" / "UCI_Credit_Card.csv"

CONFIG = {
    "recruitment": dict(label="Recruitment: synthetic applicants", target="selected", sensitive="gender",
                        positive_meaning="Predicted 'selected for shortlist' (favourable outcome)", favourable=True,
                        proxy=["employment_gap_years"]),
    "finance": dict(label="Finance: credit default", target="default", sensitive="sex",
                    positive_meaning="Predicted 'will default' (adverse outcome)", favourable=False, proxy=[]),
    "fashion": dict(label="Fashion: synthetic recommendations", target="purchased", sensitive="age_group",
                    positive_meaning="Predicted 'will purchase' (shown premium recommendations)", favourable=True,
                    proxy=["inferred_income_band"]),
}


def recruitment(n=3000, seed=0) -> pd.DataFrame:
    r = np.random.default_rng(seed)
    gender = r.choice(["Female", "Male"], n)
    f = (gender == "Female").astype(float)
    edu = r.integers(1, 5, n)
    exp = np.clip(r.normal(5, 3, n), 0, 20)
    skills = r.normal(60, 15, n)
    interview = r.normal(60, 15, n)
    gap = np.clip(r.normal(0.4 + 1.2 * f, 0.8, n), 0, None)  # proxy correlated with gender
    merit = 0.03 * skills + 0.03 * interview + 0.1 * exp + 0.2 * edu
    biased = merit - 0.6 * f + r.normal(0, 0.5, n)  # historical bias in labels
    selected = (biased > np.quantile(biased, 0.65)).astype(int)
    df = pd.DataFrame(dict(education_level=edu, experience_years=exp.round(1), skills_score=skills.round(1),
                           interview_score=interview.round(1), employment_gap_years=gap.round(1),
                           gender=gender, selected=selected))
    df.loc[r.random(n) < 0.03, "interview_score"] = np.nan  # realistic missingness
    return df


def finance(n=4000, seed=1) -> pd.DataFrame:
    if UCI_PATH.exists():
        raw = pd.read_csv(UCI_PATH)
        tgt = [c for c in raw.columns if c.lower().replace(".", " ").startswith("default")][0]
        pay = "PAY_0" if "PAY_0" in raw.columns else "PAY_1"
        df = raw[["LIMIT_BAL", "AGE", "EDUCATION", "MARRIAGE", pay, "BILL_AMT1", "PAY_AMT1", "SEX", tgt]].copy()
        df.columns = ["limit_balance", "age", "education", "marriage", "pay_status", "bill_amt1", "pay_amt1",
                      "sex", "default"]
        df["sex"] = df["sex"].map({1: "Male", 2: "Female"})
        return df
    r = np.random.default_rng(seed)
    sex = r.choice(["Male", "Female"], n)
    age = r.integers(21, 70, n)
    limit = (r.lognormal(11.5, 0.6, n) * np.where(sex == 'Female', 0.85, 1.0)).round()  # illustrative disparity
    pay_status = r.choice([-1, 0, 1, 2, 3], n, p=[.25, .45, .15, .10, .05])
    bill = (limit * r.uniform(0.1, 0.9, n)).round()
    pay = (bill * r.uniform(0, 0.5, n)).round()
    z = -2.0 + 0.55 * pay_status - 0.000004 * limit + 0.00000 * bill + r.normal(0, .7, n)
    default = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return pd.DataFrame(dict(limit_balance=limit, age=age, education=r.integers(1, 5, n),
                             marriage=r.integers(1, 4, n), pay_status=pay_status, bill_amt1=bill,
                             pay_amt1=pay, sex=sex, default=default))


def fashion(n=3000, seed=2) -> pd.DataFrame:
    r = np.random.default_rng(seed)
    age = r.choice(["18-24", "25-34", "35-49", "50+"], n, p=[.25, .35, .25, .15])
    inter = r.poisson(12, n)
    p90 = r.poisson(1.5, n)
    basket = np.clip(r.normal(55, 20, n), 5, None)
    income = np.clip(r.normal(2, 1, n) + 0.3 * (age == '35-49') + 0.4 * (age == '50+'), 0, 4).round()
    opt = r.random(n) < 0.6
    fields = r.integers(4, 18, n)
    z = -2.5 + 0.08 * inter + 0.5 * p90 + 0.004 * basket + 0.15 * income + 0.4 * opt + r.normal(0, .8, n)
    y = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return pd.DataFrame(dict(n_interactions=inter, purchases_90d=p90, avg_basket=basket.round(1),
                             inferred_income_band=income, personalization_opt_in=opt.astype(int),
                             data_fields_collected=fields, age_group=age, purchased=y))


LOADERS = {"recruitment": recruitment, "finance": finance, "fashion": fashion}


def is_synthetic(key: str) -> bool:
    return not (key == "finance" and UCI_PATH.exists())


def train(key: str, drop_proxy: bool = False, seed: int = 0) -> dict:
    cfg = CONFIG[key]
    df = LOADERS[key]()
    sens, tgt = cfg["sensitive"], cfg["target"]
    drop = [sens, tgt] + (cfg["proxy"] if drop_proxy else [])
    X = df.drop(columns=drop)
    X = X.select_dtypes("number")
    y = df[tgt]
    s = df[sens]
    Xtr, Xte, ytr, yte, _, ste = train_test_split(X, y, s, test_size=0.3, random_state=seed, stratify=y)
    med = Xtr.median()
    Xtr, Xte = Xtr.fillna(med), Xte.fillna(med)
    cw = "balanced" if key == "finance" else None  # default is a minority class
    model = Pipeline([("scale", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, class_weight=cw))]).fit(Xtr, ytr)
    return dict(df=df, model=model, X_train=Xtr, X_test=Xte, y_test=yte.values, pred=model.predict(Xte),
                sensitive_test=ste.values, features=list(X.columns), config=cfg, synthetic=is_synthetic(key))

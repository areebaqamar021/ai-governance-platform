"""SQLite access layer. DB path can be overridden with AEGIS_DB (used by tests)."""
import os
import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
HUMAN_LEVELS = ["Full automation", "Human-on-the-loop", "Human-in-the-loop", "Decision support only"]
INDUSTRIES = ["recruitment", "finance", "fashion"]


def db_path() -> str:
    return os.environ.get("AEGIS_DB", str(ROOT / "aegis.db"))


def connect():
    con = sqlite3.connect(db_path())
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    return con


def execute(sql, params=()):
    with closing(connect()) as con:
        cur = con.execute(sql, params)
        con.commit()
        return cur.lastrowid


def query_df(sql, params=()) -> pd.DataFrame:
    with closing(connect()) as con:
        return pd.read_sql_query(sql, con, params=params)


def init_db():
    with closing(connect()) as con:
        con.executescript((ROOT / "database" / "schema.sql").read_text())
        con.commit()
        n = con.execute("SELECT COUNT(*) FROM systems").fetchone()[0]
    if n == 0:
        seed_demo()


def add_system(d: dict) -> int:
    cols = ["name", "organization", "industry", "purpose", "model_type", "data_sources",
            "affected_people", "geography", "human_involvement", "owner",
            "uses_personal_data", "uses_profiling"]
    return execute(f"INSERT INTO systems ({','.join(cols)}) VALUES ({','.join('?' * len(cols))})",
                   [d.get(c) for c in cols])


def get_system(system_id: int) -> dict:
    df = query_df("SELECT * FROM systems WHERE id=?", (system_id,))
    return df.iloc[0].to_dict() if len(df) else {}


def seed_demo():
    demos = [
        dict(name="TalentRank (candidate screening)", organization="Demo HR Co.", industry="recruitment",
             purpose="Rank job applicants for recruiter shortlisting", model_type="Logistic regression",
             data_sources="Synthetic applicant data", affected_people="Job applicants",
             geography="EU, Pakistan", human_involvement="Human-on-the-loop", owner="Head of Talent",
             uses_personal_data=1, uses_profiling=1),
        dict(name="CreditLens (default prediction)", organization="Demo Bank", industry="finance",
             purpose="Estimate credit default risk to support lending decisions", model_type="Logistic regression",
             data_sources="UCI Credit Card Default (or synthetic fallback)", affected_people="Loan applicants",
             geography="EU", human_involvement="Decision support only", owner="",
             uses_personal_data=1, uses_profiling=1),
        dict(name="StyleMatch (recommendations)", organization="Demo Fashion Retail", industry="fashion",
             purpose="Personalise product recommendations", model_type="Logistic regression",
             data_sources="Synthetic purchase & browsing data", affected_people="Online shoppers",
             geography="EU, UK", human_involvement="Full automation", owner="E-commerce Lead",
             uses_personal_data=1, uses_profiling=1),
    ]
    for d in demos:
        add_system(d)

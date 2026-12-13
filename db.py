"""SQLite register of saved assessments."""
import json
import sqlite3
from datetime import datetime

import pandas as pd

DB = "assessments.db"


def _conn():
    c = sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS assessments (
        id INTEGER PRIMARY KEY, name TEXT, owner TEXT, tier TEXT,
        overall REAL, answers TEXT, created TEXT)""")
    return c


def save(name, owner, tier, overall, answers):
    with _conn() as c:
        c.execute("INSERT INTO assessments (name, owner, tier, overall, answers, created) "
                  "VALUES (?,?,?,?,?,?)",
                  (name, owner, tier, overall, json.dumps(answers),
                   datetime.now().strftime("%Y-%m-%d %H:%M:%S")))


def all_assessments():
    with _conn() as c:
        return pd.read_sql_query("SELECT * FROM assessments ORDER BY created", c)

import pytest
from database import db_manager as db


@pytest.fixture()
def fresh_db(tmp_path, monkeypatch):
    monkeypatch.setenv("AEGIS_DB", str(tmp_path / "t.db"))
    db.init_db()
    return db

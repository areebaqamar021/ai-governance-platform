import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
from streamlit.testing.v1 import AppTest

PAGES = sorted(str(p) for p in (ROOT / "pages").glob("*.py")) + sorted(str(p) for p in (ROOT / "views").glob("*.py")) + [str(ROOT / "app.py")]


@pytest.mark.parametrize("page", PAGES)
def test_page_runs_without_exception(page, fresh_db, monkeypatch):
    monkeypatch.chdir(ROOT)
    at = AppTest.from_file(page, default_timeout=90).run()
    assert not at.exception, at.exception

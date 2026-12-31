import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient

from sema.cli.main import run_server
from sema.server import has_page
from sema.server.api import app


def test_missing_asset_does_not_return_spa_html():
    response = TestClient(app).get("/assets/does-not-exist.js")

    assert response.status_code == 404
    assert "text/html" not in response.headers.get("content-type", "")


def test_a_checkout_does_not_pass_its_old_page_off_as_the_local_view(tmp_path, monkeypatch, capsys):
    (tmp_path / "index.html").write_text("A page whose scripts were never built")
    assert not has_page(tmp_path)
    (tmp_path / "assets").mkdir()
    assert has_page(tmp_path)
    assert (TestClient(app).get("/").status_code == 200) == has_page()

    monkeypatch.setattr("uvicorn.run", lambda *args, **kwargs: None)
    for built, said in ((False, "API only"), (True, "Local view: http://localhost:3000")):
        monkeypatch.setattr("sema.server.has_page", lambda built=built: built)
        run_server()
        assert said in capsys.readouterr().out


def test_spa_html_requires_cache_revalidation():
    from pathlib import Path

    from sema.server.api import _spa_file_response

    response = _spa_file_response(Path("index.html"))

    assert response.headers["cache-control"] == "no-cache"

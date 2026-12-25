"""The local view shows the vocabulary an agent is working in."""

import shutil
import sqlite3
from pathlib import Path
from urllib.parse import quote

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient

from sema.core.hashing import generate_sema_hash
from sema.core.registry import get_bundled_db_path, register_db, set_active_db
from sema.server import api


@pytest.fixture()
def local_client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "config"))
    monkeypatch.delenv("SEMA_DB_PATH", raising=False)
    saved = (api.DB_PATH, api.registry, api.workspace)
    try:
        yield TestClient(api.app)
    finally:
        api.DB_PATH, api.registry, api.workspace = saved


def _writable_copy(tmp_path: Path, name: str) -> Path:
    bundled = get_bundled_db_path()
    assert bundled is not None
    destination = tmp_path / f"{name}.db"
    shutil.copy(bundled, destination)
    return destination


def test_source_view_lists_and_serves_the_claims_guides(local_client: TestClient):
    listed = {doc["path"]: doc["slug"] for doc in local_client.get("/api/docs").json()}
    for guide in ("guides/bootstrap-review", "manuals/claims", "guides/verification-gaps"):
        page = local_client.get(f"/api/docs/{listed[guide]}")
        assert page.status_code == 200
        assert page.json()["content"].startswith("# ")


def test_sources_can_be_verified_and_display_preserves_failure_modes(
    local_client: TestClient, tmp_path: Path
):
    mine = _writable_copy(tmp_path, "sources")
    set_active_db(str(mine))
    source = local_client.get("/api/patterns/Care/source").json()
    assert api.DB_PATH == str(mine.resolve())
    assert source["handle"] == "Care"
    assert generate_sema_hash(source)["full_id"] == source["sema_id"]
    assert "{{work}}" in source["mechanism"]
    assert source["dependencies"]["references"]["work"].startswith("sema:Work#mh:")
    listing = next(x for x in local_client.get("/api/patterns").json() if x["id"] == "Care")
    for ref in (source["sema_id"], source["sema_ref"]):
        url = "/api/patterns/" + quote(ref, safe="")
        details = local_client.get(url).json()
        assert details["hash"] == source["sema_id"]
        assert "Work#" in details["mechanism"]
        assert details["failureModes"] == listing["failureModes"] == source["failure_modes"]
        assert local_client.get(url + "/source").json() == source


def test_browser_refuses_to_substitute_another_edition(local_client: TestClient, tmp_path: Path):
    mine = _writable_copy(tmp_path, "other")
    set_active_db(str(mine))
    pin = local_client.get("/api/patterns/Care/source").json()["sema_id"]
    changed = pin[:-1] + ("0" if pin[-1] != "0" else "1")
    (hit,) = local_client.get("/api/search", params={"q": pin}).json()
    assert hit["sema_id"] == pin and hit["reference_match"] == "full"
    assert local_client.get("/api/search", params={"q": changed}).status_code == 400
    wrong_stub = "Care#ffff" if not pin.rsplit(":", 1)[-1].startswith("ffff") else "Care#0000"
    for suffix in ("", "/source", "/coverage"):
        for ref in (changed, wrong_stub):
            result = local_client.get("/api/patterns/" + quote(ref, safe="") + suffix)
            assert result.status_code == 409
            assert "exact card" in result.json()["detail"]
        assert local_client.get("/api/patterns/MissingWord" + suffix).status_code == 404

    # A replaced ID names the current word. A renamed word is no longer here.
    care, chain = (local_client.get(f"/api/patterns/{x}/source").json() for x in ("Care", "Chain"))
    old = care["_meta"]["supersedes"][0]
    (renamed,) = (x for x in chain["_meta"]["supersedes"] if x.startswith("sema:Linear#"))
    for ref, card, status in ((old, care, 409), (renamed, chain, 404)):
        for suffix in ("", "/source", "/coverage"):
            result = local_client.get("/api/patterns/" + quote(ref, safe="") + suffix)
            assert result.status_code == status
            assert f"The version here is {card['sema_id']} " in result.json()["detail"]

    with sqlite3.connect(mine) as db:
        db.execute(
            "UPDATE nodes SET metadata = json_set(metadata, '$.pattern.mechanism', 'Edited') "
            "WHERE text = 'Care' AND node_type = 'PATTERN'"
        )
    for suffix in ("", "/source", "/coverage"):
        result = local_client.get("/api/patterns/" + quote(pin, safe="") + suffix)
        assert result.status_code == 409
        assert "does not match" in result.json()["detail"]


def test_coverage_is_separate_and_requires_the_dependencies(
    local_client: TestClient, tmp_path: Path
):
    mine = _writable_copy(tmp_path, "coverage")
    set_active_db(str(mine))
    source = local_client.get("/api/patterns/Care/source").json()
    pin = quote(source["sema_id"], safe="")
    url = f"/api/patterns/{pin}/coverage"
    review = local_client.get(url).json()
    assert review["count"] == 1
    care = review["records"]["Care"]
    assert care["ref"] == source["sema_id"]
    assert care["definition_verification"] == "incomplete"
    assert any(c["status"] == "partial" for c in care["clauses"])
    assert "clauses" not in source
    nested = local_client.get(url, params={"depth": 1}).json()
    for edge in care["dependencies"]:
        assert nested["records"][edge["handle"]]["ref"] == edge["ref"]
    assert local_client.get(url, params={"depth": -1}).status_code == 400

    with sqlite3.connect(mine) as db:
        db.execute(
            "UPDATE nodes SET metadata = json_set(metadata, '$.pattern.mechanism', 'Edited') "
            "WHERE text = 'Work' AND node_type = 'PATTERN'"
        )
    assert local_client.get(f"/api/patterns/{pin}/source").json() == source
    refused = local_client.get(url)
    assert refused.status_code == 409
    assert "Work" in refused.json()["detail"]


def test_local_view_follows_the_vocabulary_an_agent_selects(
    local_client: TestClient, tmp_path: Path
):
    mine = _writable_copy(tmp_path, "mine")
    # What `sema use` and the MCP tool `sema_use` do in another process.
    set_active_db(str(mine))

    described = local_client.get("/api/workspace").json()
    assert described["db_path"] == str(mine.resolve())
    assert api.DB_PATH == str(mine.resolve())
    assert local_client.get("/api/graph").json()["nodes"]

    # Switching back to the bundled vocabulary is followed too.
    set_active_db(None)
    assert local_client.get("/api/workspace").json()["db_path"] == get_bundled_db_path()


def test_explicit_db_path_pins_the_local_view(
    local_client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    pinned = api.DB_PATH
    monkeypatch.setenv("SEMA_DB_PATH", pinned)
    set_active_db(str(_writable_copy(tmp_path, "other")))

    local_client.get("/api/workspace")
    assert api.DB_PATH == pinned


def test_the_database_list_counts_patterns_for_every_vocabulary(
    local_client: TestClient, tmp_path: Path
):
    mine = _writable_copy(tmp_path, "mine")
    # What `sema use` does: register the database and select it.
    register_db(str(mine))
    set_active_db(str(mine))

    body = local_client.get("/api/dbs").json()
    by_path = {db["path"]: db for db in body["databases"]}
    bundled = get_bundled_db_path()
    expected = len(api.registry.registry)
    assert by_path[str(mine.resolve())]["pattern_count"] == expected
    assert by_path[str(mine.resolve())]["active"] is True
    assert by_path[bundled]["pattern_count"] == expected


def test_databases_are_managed_only_under_a_local_host_name(local_client: TestClient):
    """A web page can point its own name at this machine. It still sends that name."""
    for host in ("localhost:3030", "127.0.0.1:3030", "[::1]:3030"):
        assert local_client.get("/api/dbs", headers={"host": host}).status_code == 200
    other = {"host": "page.example:3030"}
    assert local_client.get("/api/dbs", headers=other).status_code == 404
    switch = local_client.post("/api/use", json={"default": True}, headers=other)
    assert switch.status_code == 404


def test_an_impossible_document_name_is_not_found(local_client: TestClient):
    for name in ("%00", "a" * 3000, "..%2F..%2Fetc%2Fhosts"):
        assert local_client.get(f"/api/docs/{name}").status_code == 404


def test_an_installed_server_shows_no_files_of_the_current_project(
    local_client: TestClient, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    for name in ("docs/plan.md", "README.md", "install.md", "server.json", "paper/sema.pdf"):
        path = tmp_path / "project" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("{}")
    monkeypatch.chdir(tmp_path / "project")
    installed = tmp_path / "env/lib/python3.12/site-packages/sema/server/api.py"
    monkeypatch.setattr(api, "__file__", str(installed))
    assert local_client.get("/api/docs").json() == []
    for url in ("/api/docs/plan", "/api/docs/README", "/install.md", "/server.json", "/api/paper"):
        assert local_client.get(url).status_code == 404, url


def test_a_deleted_active_vocabulary_falls_back_to_the_bundled_one(
    local_client: TestClient, tmp_path: Path
):
    mine = _writable_copy(tmp_path, "mine")
    set_active_db(str(mine))
    local_client.get("/api/workspace")
    mine.unlink()

    assert local_client.get("/api/workspace").json()["db_path"] == get_bundled_db_path()

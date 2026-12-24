"""Regression tests for the pinned launch recipes of the MCP Registry and the plugin."""

import importlib.util
import json
import sys
from pathlib import Path

import pytest


@pytest.fixture
def metadata_module(tmp_path, monkeypatch):
    script = Path(__file__).resolve().parents[4] / "scripts" / "sync_release_metadata.py"
    spec = importlib.util.spec_from_file_location("sync_release_metadata", script)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "SERVER_JSON", tmp_path / "server.json")
    return module


def write_server_metadata(module, requirement, version="0.5.4"):
    data = {
        "name": "io.github.emergent-wisdom/semahash",
        "version": version,
        "description": "A test server.",
        "packages": [
            {
                "registryType": "pypi",
                "identifier": "semahash",
                "version": version,
                "runtimeHint": "uvx",
                "runtimeArguments": [
                    {"type": "positional", "value": "--from"},
                    {"type": "positional", "value": requirement},
                    {"type": "positional", "value": "sema"},
                ],
                "packageArguments": [{"type": "positional", "value": "mcp"}],
                "transport": {"type": "stdio"},
            }
        ],
    }
    module.SERVER_JSON.write_text(json.dumps(data, indent=2) + "\n")
    return data


def test_check_reports_all_drift_without_repairing_it(metadata_module, tmp_path, monkeypatch):
    module = metadata_module
    files = {
        "PYTHON_INIT": '__version__ = "0.5.4"\n',
        "MCP_INIT": '__version__ = "0.5.4"\n',
        "PLUGIN_JSON": json.dumps(
            {
                "version": "0.5.4",
                "mcpServers": {
                    "sema": {
                        "command": "uvx",
                        "args": ["--from", "semahash[mcp]==0.5.4", "sema", "mcp"],
                    }
                },
            }
        ),
        "UV_LOCK": '[[package]]\nname = "semahash"\nversion = "0.5.4"\n',
    }
    for key, text in files.items():
        path = tmp_path / key
        path.write_text(text)
        monkeypatch.setattr(module, key, path)
    write_server_metadata(module, "semahash[mcp]==0.5.4")
    monkeypatch.setattr(module, "read_pyproject_version", lambda: "0.5.5")
    monkeypatch.setattr(module, "read_pattern_count", lambda _: 457)
    before = {p: p.read_bytes() for p in tmp_path.iterdir()}
    monkeypatch.setattr(sys, "argv", ["sync_release_metadata.py", "--check"])
    assert module.main() == 1
    assert module.main() == 1
    assert {p: p.read_bytes() for p in tmp_path.iterdir()} == before

    monkeypatch.setattr(sys, "argv", ["sync_release_metadata.py"])
    assert module.main() == 0
    assert all(p.read_bytes() != content for p, content in before.items())
    plugin = json.loads(module.PLUGIN_JSON.read_text())
    assert plugin["mcpServers"]["sema"]["args"][1] == "semahash[mcp]==0.5.5"
    monkeypatch.setattr(sys, "argv", ["sync_release_metadata.py", "--check"])
    assert module.main() == 0


@pytest.mark.parametrize("requirement", ["semahash", "semahash==0.5.4"])
def test_sync_repairs_missing_mcp_extra(metadata_module, requirement):
    expected = write_server_metadata(metadata_module, requirement)
    expected["packages"][0]["runtimeArguments"][1]["value"] = "semahash[mcp]==0.5.4"

    assert metadata_module.sync_server_json("0.5.4", 457) is True
    assert json.loads(metadata_module.SERVER_JSON.read_text()) == expected


def test_sync_repairs_stale_runtime_pin(metadata_module):
    expected = write_server_metadata(metadata_module, "semahash[mcp]==0.5.3")
    expected["packages"][0]["runtimeArguments"][1]["value"] = "semahash[mcp]==0.5.4"

    assert metadata_module.sync_server_json("0.5.4", 457) is True
    assert json.loads(metadata_module.SERVER_JSON.read_text()) == expected


def test_sync_updates_runtime_pin_with_future_release(metadata_module):
    expected = write_server_metadata(metadata_module, "semahash[mcp]==0.5.4")
    expected["version"] = "0.5.5"
    expected["packages"][0]["version"] = "0.5.5"
    expected["packages"][0]["runtimeArguments"][1]["value"] = "semahash[mcp]==0.5.5"

    assert metadata_module.sync_server_json("0.5.5", 457) is True
    assert json.loads(metadata_module.SERVER_JSON.read_text()) == expected
    assert metadata_module.sync_server_json("0.5.5", 457) is False


def test_synced_runtime_is_idempotent_without_writes(metadata_module, monkeypatch):
    write_server_metadata(metadata_module, "semahash[mcp]==0.5.4")
    before = metadata_module.SERVER_JSON.read_bytes()

    def unexpected_write(*args, **kwargs):
        pytest.fail("Already synchronized metadata must not be rewritten")

    monkeypatch.setattr(metadata_module, "_dump_json", unexpected_write)

    assert metadata_module.sync_server_json("0.5.4", 457) is False
    assert metadata_module.SERVER_JSON.read_bytes() == before

"""Verify runtime selection independently of installed MCP clients, Cargo and uv."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.skipif(not shutil.which("sh"), reason="The native launcher targets macOS and Linux")
def test_plugin_selects_the_right_agent(tmp_path):
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_bytes())["mcpServers"]["sema"]
    root = tmp_path / "plugin with spaces"
    (root / "hooks").mkdir(parents=True)
    shutil.copyfile(ROOT / "hooks/serve-sema.sh", root / "hooks/serve-sema.sh")
    command = [
        plugin["command"],
        *(a.replace("${CLAUDE_PLUGIN_ROOT}", str(root)) for a in plugin["args"]),
    ]
    for binary in ("sema", "uvx"):
        path = root / binary
        path.write_text(f'#!/bin/sh\necho "{binary} $*"\n')
        path.chmod(0o755)

    def run(**env):
        return subprocess.run(
            command,
            cwd=tmp_path,
            env={"PATH": f"{root}:/usr/bin:/bin", **env},
            text=True,
            capture_output=True,
            timeout=10,
        )

    compatibility = "uvx --from semahash[mcp] sema mcp\n"
    assert run().stdout == compatibility
    (root / "rust").mkdir()
    (root / "rust/Cargo.toml").touch()
    assert run().stdout == "sema mcp\n"
    assert run(SEMA_DB_PATH="mine.db").stdout == compatibility
    assert run(SEMA_RUNTIME="python").stdout == compatibility
    assert run(SEMA_RUNTIME="typo").returncode != 0
    (root / "sema").unlink()
    assert run().returncode != 0  # No automatic downgrade if the selected runtime fails.

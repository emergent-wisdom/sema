"""The plugin must start for people who have uv but neither Rust nor a POSIX shell."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_plugin_starts_the_documented_python_server_of_its_own_release():
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_bytes())
    server = plugin["mcpServers"]["sema"]
    # An installed plugin holds the native sources without a build of them.
    assert server["command"] == "uvx"
    assert not any("CLAUDE_PLUGIN_ROOT" in argument for argument in server["args"])
    # Without a version uvx may keep an older package than the skill describes.
    pinned = f"semahash[mcp]=={plugin['version']}"
    assert server["args"].count(pinned) == 1
    arguments = ["semahash[mcp]" if a == pinned else a for a in server["args"]]
    documented = {"mcpServers": {"sema": {**server, "args": arguments}}}
    for guide in ("README.md", "install.md"):
        text = (ROOT / guide).read_text(encoding="utf-8")
        blocks = [json.loads(b) for b in re.findall(r"```json\n(.*?)```", text, re.S)]
        assert documented in blocks, guide

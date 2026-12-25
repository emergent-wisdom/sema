"""The demo scripts that need no key must run from a checkout to their last line."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]


@pytest.mark.parametrize(
    "script, extra, last_line",
    [
        ("local_handshake.py", None, "All rounds passed."),
        ("multi_agent_coordination.py", "mcp", "DEMO COMPLETE"),
    ],
)
def test_the_demo_runs_to_its_end(script, extra, last_line, tmp_path):
    if extra:
        pytest.importorskip(extra)
    # The second demo adds a word and removes it again. Give it a database of its own.
    database = shutil.copy(ROOT / "data" / "taxonomy.db", tmp_path / "taxonomy.db")
    environment = {
        **os.environ,
        "SEMA_DB_PATH": str(database),
        "XDG_CONFIG_HOME": str(tmp_path / "config"),
        "PYTHONIOENCODING": "utf-8",
    }

    run = subprocess.run(
        [sys.executable, str(ROOT / "experiments" / "demos" / script)],
        cwd=ROOT,
        env=environment,
        capture_output=True,
        encoding="utf-8",
        timeout=120,
    )

    assert run.returncode == 0, run.stderr[-2000:]
    assert last_line in run.stdout, run.stdout[-2000:]

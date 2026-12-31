"""The notes on the GitHub release page come from CHANGELOG.md."""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
SOURCES = "https://github.com/emergent-wisdom/sema/blob/v9.9.9/"


@pytest.mark.skipif(shutil.which("bash") is None, reason="release.sh needs bash")
def test_each_link_in_the_release_notes_leads_to_a_file(tmp_path):
    """A relative link works in the repository and nowhere on the release page."""
    script = (ROOT / "scripts/release.sh").read_text(encoding="utf-8")
    function = re.search(r"^release_notes\(\) \{\n.*?^\}\n", script, re.M | re.S).group()
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    newest = re.search(r"^## \[[^\]]+\].*?\n(.*?)(?=^## \[)", changelog, re.M | re.S).group(1)
    web = "[Elsewhere](https://example.org/a/b)"
    (tmp_path / "CHANGELOG.md").write_text(
        f"## [Unreleased]\n\n## [9.9.9] - 2030-01-01\n{newest}\n{web}\n## [0.1.0]\nOlder\n",
        encoding="utf-8",
    )

    notes = subprocess.run(
        ["bash", "-c", f"{function}release_notes 9.9.9"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout

    assert web in notes and "Older" not in notes
    links = re.findall(r"\]\(([^)]+)\)", notes.replace(web, ""))
    assert len(links) == len(re.findall(r"\]\(([^)]+)\)", newest))
    for link in links:
        if "://github.com/emergent-wisdom/sema/blob/" in link:
            assert link.startswith(SOURCES) and (ROOT / link[len(SOURCES) :].split("#")[0]).exists()
        else:
            assert "://" in link, link

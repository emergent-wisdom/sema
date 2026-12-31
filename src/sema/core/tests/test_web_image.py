"""The web image must hold every file that the package build insists on."""

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]


def copied_before_install(dockerfile):
    """The paths below /app that exist when the runtime stage installs the package."""
    stage = dockerfile.rsplit("\nFROM ", 1)[1].split("\nRUN pip install", 1)[0]
    copied = set()
    for line in stage.replace("\\\n", " ").splitlines():
        words = line.split()
        if words[:1] == ["COPY"] and not words[1].startswith("--from"):
            *sources, target = words[1:]
            folder = target.removeprefix("./").strip("/")
            for source in sources:
                if source.endswith("/") or target != "./":
                    copied.add(folder)
                else:
                    copied.add(source)
    return copied


def test_the_web_image_copies_every_included_and_served_file():
    tomllib = pytest.importorskip("tomllib")
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    included = [*project["tool"]["hatch"]["build"]["targets"]["wheel"]["force-include"]]
    included += ["install.md", "server.json", "docs", "paper/sema.pdf"]  # Routes of the site.
    copied = copied_before_install((ROOT / "Dockerfile.web").read_text())
    ignored = {
        line.strip("/")
        for line in (ROOT / ".dockerignore").read_text().splitlines()
        if line and not line.startswith(("#", "!"))
    }

    def within(path, folders):
        parts = Path(path).parts
        return any("/".join(parts[:n]) in folders for n in range(1, len(parts) + 1))

    assert included
    assert [path for path in included if not within(path, copied)] == []
    kept = {line[1:] for line in (ROOT / ".dockerignore").read_text().split() if line[0] == "!"}
    assert [path for path in included if within(path, ignored) and path not in kept] == []

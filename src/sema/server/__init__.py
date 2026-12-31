from pathlib import Path

STATIC_DIR = Path(__file__).parent / "static"


def has_page(static_dir: Path = STATIC_DIR) -> bool:
    """Whether the web page was built. A checkout holds an old page without its scripts."""
    return (static_dir / "index.html").is_file() and (static_dir / "assets").is_dir()

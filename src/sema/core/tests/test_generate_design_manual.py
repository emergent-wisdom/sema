"""Tests for the staging-aware vocabulary design manual."""

import importlib.util
import json
from pathlib import Path


def load_manual_module():
    repo_root = Path(__file__).resolve().parents[4]
    script = repo_root / "scripts" / "generate_design_manual.py"
    spec = importlib.util.spec_from_file_location("generate_design_manual", script)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def write_pattern(path, pattern):
    path.write_text(json.dumps(pattern), encoding="utf-8")


def test_load_patterns_overlays_edits_and_includes_new_staging_patterns(tmp_path):
    manual = load_manual_module()
    vocab_dir = tmp_path / "vocabulary"
    staging_dir = tmp_path / "staging"
    vocab_dir.mkdir()
    staging_dir.mkdir()

    write_pattern(
        vocab_dir / "Existing.json",
        {
            "handle": "Existing",
            "mechanism": "Old",
            "sema_id": "sema:Existing#mh:SHA-256:" + ("a" * 64),
            "sema_ref": "Existing#aaaa",
            "sema_stub": "aaaa",
            "_meta": {"path": ["Mind", "Reasoning"]},
        },
    )
    write_pattern(
        staging_dir / "Existing.json",
        {
            "handle": "Existing",
            "mechanism": "Edited",
            "_meta": {"path": ["Mind", "Reasoning"]},
        },
    )
    write_pattern(
        staging_dir / "NewPattern.json",
        {
            "handle": "NewPattern",
            "mechanism": "New",
            "_meta": {"path": ["Infrastructure", "Primitives"]},
        },
    )

    patterns = manual.load_patterns(vocab_dir, staging_dir)

    assert set(patterns) == {"Existing", "NewPattern"}
    assert patterns["Existing"]["mechanism"] == "Edited"
    assert patterns["Existing"]["sema_ref"] == "Existing#aaaa"
    assert "sema_ref" not in patterns["NewPattern"]
    assert manual._pattern_location(patterns["NewPattern"]) == (
        "Infrastructure",
        "Primitives",
    )


def test_render_manual_has_no_wall_clock_content():
    manual = load_manual_module()

    rendered = manual.render_manual({}, {})

    assert "_Generated:" not in rendered
    assert "_Patterns covered: 0" in rendered


def test_rendered_extends_keeps_exact_parent_identity():
    manual = load_manual_module()
    parent = "sema:Parent#mh:SHA-256:" + ("a" * 64)
    pattern = {
        "handle": "Child",
        "mechanism": "A child.",
        "extends": parent,
        "_meta": {"path": ["Mind", "Reasoning"]},
    }

    rendered = manual.render_pattern_entry(pattern, {})

    assert f"**Extends (exact parent).** `{parent}`" in rendered


def test_skill_companion_covers_the_separate_edition():
    manual = load_manual_module()
    source = manual.REPO_ROOT / "libraries" / "agent-skills"
    cards = [json.loads(row) for row in (source / "cards.jsonl").read_text().splitlines()]
    result = manual.render_skill_manual(source)

    assert len(cards) == 184
    assert result == manual.OUTPUT.with_name("agent-skills.md").read_text(encoding="utf-8")
    headings = [line[4:] for line in result.splitlines() if line.startswith("### ")]
    assert sorted(headings) == sorted(card["handle"] for card in cards)
    assert "{{" not in result
    for card in cards:
        assert card["sema_ref"] in result
        assert card["_meta"]["source"]["url"] in result

    rules = [json.loads(row) for row in manual.SKILL_RULES.read_text().splitlines()]
    assert len(rules) == len(cards)
    judgment_index = result.split("## Where judgment is essential\n")[1].split("\n## ")[0]
    for line, row in enumerate(rules, 1):
        name, rule = row["handle"], row["variant"]
        entry = result.split(f"### {name}\n")[1].split("\n##")[0]
        assert f"**Rattle check · {rule['kind']}**  {rule['scope']}" in entry
        assert f"skills/variants.jsonl#L{line})" in entry
        assert (f"[{name}]" in judgment_index) == (rule["kind"] == "judgment")


def test_skill_rule_must_match_the_definition(tmp_path):
    import pytest

    manual = load_manual_module()
    source = manual.REPO_ROOT / "libraries" / "agent-skills"
    manual.SKILL_RULES = tmp_path / "variants.jsonl"
    manual.SKILL_RULES.write_text("")
    with pytest.raises(ValueError, match="one to one"):
        manual.render_skill_manual(source)
    stale = {"handle": "BehaviorTestSlices", "variant": {"ref": "old"}}
    manual.SKILL_RULES.write_text(json.dumps(stale))
    with pytest.raises(ValueError, match="stale skill rule for BehaviorTestSlices"):
        manual.render_skill_manual(source)


def test_skill_commentary_must_match_the_definition(tmp_path):
    import pytest

    manual = load_manual_module()
    card = {"handle": "Trial", "sema_id": "current", "_meta": {"skill_category": "Testing"}}
    (tmp_path / "cards.jsonl").write_text(json.dumps(card))
    (tmp_path / "introduction.md").write_text("# Test library")
    (tmp_path / "design.json").write_text("{}")
    with pytest.raises(ValueError, match="one to one"):
        manual.render_skill_manual(tmp_path)

    stale = {"Trial": {"sema_id": "old", "probe": "Test.", "judgment": "A choice."}}
    (tmp_path / "design.json").write_text(json.dumps(stale))
    with pytest.raises(ValueError, match="outdated skill commentary for Trial"):
        manual.render_skill_manual(tmp_path)

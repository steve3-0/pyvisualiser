"""Lightweight contract tests for the visual acceptance helper."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "tools" / "visual_acceptance.py"
DOC = ROOT / "docs" / "PHASE_10_VISUAL_ACCEPTANCE.md"


def test_visual_acceptance_tool_is_present_and_syntax_valid():
    source = TOOL.read_text(encoding="utf-8")
    ast.parse(source)


def test_visual_acceptance_documents_real_controller_and_title_property():
    text = DOC.read_text(encoding="utf-8")
    assert "ScreenController" in text
    assert "`title` property" in text
    assert "window caption" in text
    assert "framebuffer" in text


# def test_runner_uses_existing_interactive_suite_catalogue():
#     source = TOOL.read_text(encoding="utf-8")
#     assert 'ROOT / "tests" / "run.py"' in source
#     assert "suite.SCREEN_GROUPS" in source
#     assert "ScreenController(tuple(selected)" in source

def test_runner_exposes_independent_visual_acceptance_cli():
    source = TOOL.read_text(encoding="utf-8")

    assert "argparse.ArgumentParser" in source
    assert "args.manifest" in source
    assert "selected" in source
    assert "ScreenController" in source

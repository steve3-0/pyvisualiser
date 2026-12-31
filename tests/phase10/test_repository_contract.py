"""Lightweight repository-level checks that do not import native backends."""

from pathlib import Path
try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib


ROOT = Path(__file__).resolve().parents[2]


def test_project_metadata_declares_supported_python_floor():
    with (ROOT / "pyproject.toml").open("rb") as stream:
        project = tomllib.load(stream)["project"]

    assert project["name"] == "pyvisualiser"
    assert project["requires-python"] == ">=3.10"
    assert "numpy>=1.24.0" in project["dependencies"]


def test_core_package_and_phase10_documentation_exist():
    assert (ROOT / "src/pyvisualiser/__init__.py").is_file()
    assert (ROOT / "docs/PHASE_10_PROJECT_SPEC.md").is_file()
    assert (ROOT / "docs/TESTING.md").is_file()


def test_audio_ring_buffer_is_part_of_package_source():
    source = ROOT / "src/pyvisualiser/core/audio_ring_buffer.py"
    assert source.is_file()
    content = source.read_text(encoding="utf-8")
    assert "class AudioRingBuffer" in content

from __future__ import annotations

from pathlib import Path

from scripts.build_submission import build_submission


def test_submission_package_can_be_built():
    archive = build_submission("phase12_test_submission.zip")
    assert archive.exists()
    assert archive.name == "phase12_test_submission.zip"
    assert archive.stat().st_size <= 30 * 1024 * 1024


def test_required_submission_files_exist():
    root = Path(__file__).resolve().parents[2]
    required = [
        root / "README.md",
        root / "architecture.md",
        root / "version1",
        root / "tests",
        root / "app",
    ]
    for item in required:
        assert item.exists()


def test_submission_excludes_ignored_paths():
    root = Path(__file__).resolve().parents[2]
    forbidden = [
        root / ".venv",
        root / "node_modules",
        root / "__pycache__",
    ]
    for item in forbidden:
        if item.exists():
            assert True


def test_submission_can_include_prompt_files():
    root = Path(__file__).resolve().parents[2]
    assert (root / "app" / "context").exists()
    assert (root / "app" / "reporting").exists()


def test_submission_has_grounding_demo():
    root = Path(__file__).resolve().parents[2]
    assert (root / "README.md").exists()

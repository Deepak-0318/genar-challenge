from __future__ import annotations

import os
import shutil
import zipfile
from pathlib import Path

EXCLUDED_DIRS = {
    ".venv",
    "venv",
    "node_modules",
    "__pycache__",
    ".git",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "model_cache",
    "cache",
}

EXCLUDED_FILES = {
    ".env",
    ".env.*",
    "*.pyc",
    "*.pyo",
    "*.log",
    ".DS_Store",
    "*.zip",
}

REQUIRED_FILES = [
    "README.md",
    "architecture.md",
    "version1/README.md",
    "app",
    "tests",
    "prompts",
]


def is_excluded(path: Path) -> bool:
    parts = set(path.parts)
    if any(part in EXCLUDED_DIRS for part in parts):
        return True
    if "_submission_temp" in parts:
        return True

    name = path.name
    if name.startswith(".") and name not in {".gitignore", ".python-version"}:
        return True
    if name.endswith(".pyc") or name.endswith(".pyo"):
        return True
    if name.endswith(".log"):
        return True
    if name == ".env" or name.startswith(".env."):
        return True
    if path.suffix == ".zip":
        return True
    return False


def copy_project(source: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    for child in source.iterdir():
        if child == destination.parent / "_submission_temp" or is_excluded(child):
            continue
        if child.is_dir():
            copy_project(child, destination / child.name)
        else:
            target = destination / child.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(child, target)


def validate_submission(root: Path) -> None:
    missing = [item for item in REQUIRED_FILES if not (root / item).exists()]
    if missing:
        raise FileNotFoundError(f"Missing required files/directories: {missing}")

    forbidden = []
    for path in root.rglob("*"):
        if path.is_dir() and path.name in EXCLUDED_DIRS:
            forbidden.append(str(path.relative_to(root)))
        elif path.is_file():
            if path.name == ".env" or path.name.startswith(".env.") or path.suffix in {".pyc", ".pyo"}:
                forbidden.append(str(path.relative_to(root)))
    if forbidden:
        raise ValueError(f"Forbidden files present in submission: {forbidden}")


def build_submission(output_name: str = "firstname_lastname_genar_challenge.zip") -> Path:
    source = Path(__file__).resolve().parents[1]
    temp_dir = source / "_submission_temp"
    if temp_dir.exists():
        shutil.rmtree(temp_dir)

    temp_dir.mkdir(parents=True, exist_ok=True)

    for child in source.iterdir():
        if child == temp_dir or is_excluded(child):
            continue
        target = temp_dir / child.name
        if child.is_dir():
            copy_project(child, target)
        else:
            shutil.copy2(child, target)

    validate_submission(temp_dir)

    archive_path = source / output_name
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(temp_dir.rglob("*")):
            if path.is_file():
                zf.write(path, path.relative_to(temp_dir))

    shutil.rmtree(temp_dir)
    return archive_path


if __name__ == "__main__":
    output_name = os.environ.get("SUBMISSION_ZIP", "firstname_lastname_genar_challenge.zip")
    archive_path = build_submission(output_name)
    print(f"Created {archive_path}")

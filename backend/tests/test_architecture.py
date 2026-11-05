"""
Structural boundary tests for soccer-tactical-analytics backend.

Each test enforces a layer boundary stated in docs/architecture.md.
Failure message names the offending file and what to do instead.
"""

import ast
from pathlib import Path

BACKEND = Path(__file__).parent.parent
APP_DIR = BACKEND / "app"
ML_DIR = BACKEND / "ml"


def python_files(directory: Path) -> list[Path]:
    return [
        p for p in directory.rglob("*.py")
        if "__pycache__" not in p.parts and ".venv" not in p.parts
    ]


def imports_in(path: Path) -> list[str]:
    """Return all module names imported in a Python file."""
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return []
    names = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                names.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                names.append(node.module)
    return names


def test_app_does_not_import_ml_directly():
    """
    app/ (FastAPI layer) must not import from ml/ directly.
    app/ talks to ml/ only through trained artifacts loaded at startup
    or through a future service boundary — not raw module imports.
    If you need ML output in a route, load a saved artifact or call a
    high-level function in ml/models/ via a thin adapter in app/.
    """
    violations = []
    for path in python_files(APP_DIR):
        for imp in imports_in(path):
            if imp.startswith("ml.") or imp == "ml":
                violations.append(f"{path.relative_to(BACKEND)}: imports `{imp}`")

    assert not violations, (
        "app/ must not import ml/ directly.\n"
        "Move the import to a service adapter or load an artifact instead.\n"
        "Offending files:\n" + "\n".join(f"  {v}" for v in violations)
    )


def test_ml_does_not_import_app():
    """
    ml/ (data pipeline + models) must not import from app/.
    ml/ is a standalone layer; it must not depend on the API layer.
    If ml/ needs config, pass it as arguments — do not reach into app.config.
    """
    violations = []
    for path in python_files(ML_DIR):
        for imp in imports_in(path):
            if imp.startswith("app.") or imp == "app":
                violations.append(f"{path.relative_to(BACKEND)}: imports `{imp}`")

    assert not violations, (
        "ml/ must not import app/ — ml/ is a standalone layer.\n"
        "Pass config as arguments rather than importing from app.config.\n"
        "Offending files:\n" + "\n".join(f"  {v}" for v in violations)
    )


def test_no_file_exceeds_length_ratchet():
    """
    No Python file in backend/ may exceed 400 lines.
    Large files are a signal to split into smaller modules.
    If a file already existed above 400 lines when this test was added,
    it must not grow — refactor it before adding more code.
    """
    RATCHET = 400
    violations = []
    for path in python_files(BACKEND):
        if ".venv" in path.parts:
            continue
        lines = len(path.read_text(encoding="utf-8").splitlines())
        if lines > RATCHET:
            violations.append(f"{path.relative_to(BACKEND)}: {lines} lines (max {RATCHET})")

    assert not violations, (
        f"Files exceed {RATCHET}-line ratchet. Split them before adding more code.\n"
        + "\n".join(f"  {v}" for v in violations)
    )

import ast
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent

FORBIDDEN_IN_DOMAIN = {
    "fastapi",
    "redis",
    "celery",
    "torch",
    "pydantic_settings",
    "httpx",
    "sqlalchemy",
}
FORBIDDEN_IN_APPLICATION = {
    "fastapi",
    "redis",
    "celery",
    "torch",
    "pydantic_settings",
    "httpx",
    "sqlalchemy",
}


def _extract_imports(file_path: Path) -> set[str]:
    """Parse AST and return top-level module names imported."""
    source = file_path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(file_path))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                modules.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module.split(".")[0])
    return modules


def _iter_py_files(layer: str) -> list[Path]:
    layer_dir = BACKEND_ROOT / layer
    if not layer_dir.exists():
        return []
    return list(layer_dir.rglob("*.py"))


def test_domain_imports_are_pure() -> None:
    """domain/ must not import any I/O or framework library."""
    violations: list[str] = []
    for f in _iter_py_files("domain"):
        imports = _extract_imports(f)
        forbidden = imports & FORBIDDEN_IN_DOMAIN
        if forbidden:
            violations.append(f"{f.name}: {forbidden}")
    assert not violations, f"Domain layer violations: {violations}"


def test_application_imports_no_frameworks() -> None:
    """application/ must not import FastAPI, Redis, Celery, or Torch."""
    violations: list[str] = []
    for f in _iter_py_files("application"):
        imports = _extract_imports(f)
        forbidden = imports & FORBIDDEN_IN_APPLICATION
        if forbidden:
            violations.append(f"{f.name}: {forbidden}")
    assert not violations, f"Application layer violations: {violations}"


def test_interfaces_does_not_import_infrastructure() -> None:
    """interfaces/ must not import infrastructure directly."""
    violations: list[str] = []
    for f in _iter_py_files("interfaces"):
        imports = _extract_imports(f)
        if "infrastructure" in imports:
            violations.append(str(f.relative_to(BACKEND_ROOT)))
    assert not violations, f"interfaces imports infrastructure: {violations}"


def test_only_composition_imports_infrastructure() -> None:
    """Only composition/ may import infrastructure modules."""
    violations: list[str] = []
    for layer in ["domain", "application", "interfaces"]:
        for f in _iter_py_files(layer):
            imports = _extract_imports(f)
            if "infrastructure" in imports:
                violations.append(str(f.relative_to(BACKEND_ROOT)))
    assert not violations, f"Non-composition imports infrastructure: {violations}"

"""Architecture rules, enforced by scanning the source instead of by prose.

Each rule fails with the offending file and line, so an agent (or a person)
that breaks one learns the rule and the fix from the failure alone.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent

# Files allowed to hold SQL besides db/queries.py, with the reason. Adding a
# file here is a design decision: say why the SQL cannot live in queries.py.
SQL_HOMES = {
    "backend/db/queries.py": "Presto reads for every commission, ORSC, activation, inventory, payment tool",
    "backend/db/apdp.py": "Postgres read of normalized.partner_settlements (APDP payment source)",
    "backend/db/audit_store.py": "the platform's own audit datastore, the only writable store",
    "backend/main.py": "APDP seed/repair bootstrap at startup (candidate to move into db/apdp.py)",
}

# Anthropic's SDK is reached only through the inference module.
ANTHROPIC_HOME = "backend/agent/inference.py"

FORBIDDEN_SCHEMAS = ("dataops_prod", "flare_8")

PAGE_SIZE_MAX = 100

_SQL_STATEMENT = re.compile(
    r"\bselect\s+(?:distinct\s+)?[\w.*(),\s:'\"]+?\bfrom\s+\w+\.\w+"
    r"|\bselect\s+(?:1\b|count\()"
    r"|\binsert\s+into\b|\bupdate\s+[\w.]+\s+set\b|\bdelete\s+from\b"
    r"|\bcreate\s+(?:or\s+replace\s+)?(?:table|view|schema)\b"
    r"|\balter\s+table\b|\bdrop\s+(?:table|view|schema)\b|\btruncate\s+table\b",
    re.IGNORECASE,
)
_SQL_WRITE = re.compile(
    r"\binsert\s+into\b|\bupdate\s+[\w.]+\s+set\b|\bdelete\s+from\b"
    r"|\bcreate\s+(?:or\s+replace\s+)?(?:table|view|schema)\b"
    r"|\balter\s+table\b|\bdrop\s+(?:table|view|schema)\b|\btruncate\s+table\b",
    re.IGNORECASE,
)


def _source_files() -> list[Path]:
    return sorted(
        p for p in BACKEND.rglob("*.py")
        if "tests" not in p.relative_to(BACKEND).parts and "__pycache__" not in p.parts
    )


def _rel(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def _parse(path: Path) -> ast.Module:
    return ast.parse(path.read_text(), filename=str(path))


def _docstring_nodes(tree: ast.AST) -> set[int]:
    ids: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            body = node.body
            if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant):
                ids.add(id(body[0].value))
    return ids


def sql_strings(tree: ast.AST) -> list[tuple[int, str, bool]]:
    """(line, text, interpolated) for every string literal that is a SQL statement."""
    docstrings = _docstring_nodes(tree)
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings:
            if _SQL_STATEMENT.search(node.value):
                found.append((node.lineno, node.value, False))
        elif isinstance(node, ast.JoinedStr):
            literal = "".join(
                v.value for v in node.values if isinstance(v, ast.Constant) and isinstance(v.value, str)
            )
            if _SQL_STATEMENT.search(literal):
                found.append((node.lineno, literal, True))
    return found


def imported_modules(tree: ast.AST) -> list[tuple[int, str]]:
    """(line, dotted module) for every import, including function-local ones."""
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend((node.lineno, alias.name) for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.append((node.lineno, node.module))
    return found


def unbounded_limits(tree: ast.AST) -> list[tuple[int, str]]:
    """(line, param) for each ``limit`` Query parameter without ``le`` <= PAGE_SIZE_MAX."""
    bad = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        args = node.args
        positional = args.posonlyargs + args.args
        pairs = list(zip(positional[len(positional) - len(args.defaults):], args.defaults))
        pairs += [(a, d) for a, d in zip(args.kwonlyargs, args.kw_defaults) if d is not None]
        for arg, default in pairs:
            if arg.arg not in {"limit", "page_size"}:
                continue
            if not (isinstance(default, ast.Call) and getattr(default.func, "id", "") == "Query"):
                continue
            le = next((k.value for k in default.keywords if k.arg == "le"), None)
            if not (isinstance(le, ast.Constant) and isinstance(le.value, int) and le.value <= PAGE_SIZE_MAX):
                bad.append((default.lineno, arg.arg))
    return bad


# ---- SQL lives in db/queries.py -------------------------------------------

def test_sql_only_lives_in_declared_homes():
    offenders = []
    for path in _source_files():
        rel = _rel(path)
        if rel in SQL_HOMES:
            continue
        offenders += [f"{rel}:{line}" for line, _, _ in sql_strings(_parse(path))]
    assert not offenders, (
        "SQL outside db/queries.py. Move it there, or declare the file in SQL_HOMES "
        "with the reason it cannot live in queries.py:\n  " + "\n  ".join(offenders)
    )


def test_sql_homes_are_all_in_use():
    stale = [rel for rel in SQL_HOMES if not (REPO / rel).is_file() or not sql_strings(_parse(REPO / rel))]
    assert not stale, f"SQL_HOMES lists files that hold no SQL; remove them: {stale}"


def test_sql_is_never_built_by_interpolation():
    offenders = []
    for path in _source_files():
        offenders += [f"{_rel(path)}:{line}" for line, _, interp in sql_strings(_parse(path)) if interp]
    assert not offenders, (
        "SQL built with an f-string. Use %(name)s parameters, and a module-level "
        "constant for fixed fragments:\n  " + "\n  ".join(offenders)
    )


def test_queries_py_is_select_only():
    path = BACKEND / "db" / "queries.py"
    writes = [line for line, text, _ in sql_strings(_parse(path)) if _SQL_WRITE.search(text)]
    assert not writes, f"db/queries.py is read-only; write SQL at lines {writes}"


def test_production_schemas_are_never_named():
    offenders = []
    for path in _source_files():
        text = path.read_text()
        offenders += [f"{_rel(path)}: {name}" for name in FORBIDDEN_SCHEMAS if name in text]
    assert not offenders, (
        "Read the development schema only; dataops_prod and flare_8 are off limits:\n  "
        + "\n  ".join(offenders)
    )


# ---- Layers keep to their own concern -------------------------------------

def test_agent_loop_does_not_reach_the_data_layer():
    path = BACKEND / "agent" / "agent.py"
    offenders = [
        f"{_rel(path)}:{line} imports {mod}"
        for line, mod in imported_modules(_parse(path))
        if mod == "backend.db" or mod.startswith("backend.db.")
    ]
    assert not offenders, (
        "agent.py owns the conversation loop only; data access goes through "
        "tool_executor.py:\n  " + "\n  ".join(offenders)
    )


def test_anthropic_sdk_is_reached_only_through_inference():
    offenders = []
    for path in _source_files():
        if _rel(path) == ANTHROPIC_HOME:
            continue
        offenders += [
            f"{_rel(path)}:{line} imports {mod}"
            for line, mod in imported_modules(_parse(path))
            if mod == "anthropic" or mod.startswith("anthropic.")
        ]
    assert not offenders, (
        f"Import the Anthropic SDK only in {ANTHROPIC_HOME}; other modules use its wrapper:\n  "
        + "\n  ".join(offenders)
    )


def test_data_layer_does_not_import_upward():
    offenders = []
    for path in sorted((BACKEND / "db").glob("*.py")):
        offenders += [
            f"{_rel(path)}:{line} imports {mod}"
            for line, mod in imported_modules(_parse(path))
            if mod.startswith(("backend.agent", "backend.api"))
        ]
    assert not offenders, "backend/db must not depend on backend/agent or backend/api:\n  " + "\n  ".join(offenders)


# ---- Bounded collections --------------------------------------------------

def test_every_limit_parameter_is_capped():
    offenders = []
    for path in sorted((BACKEND / "api").glob("*.py")):
        offenders += [f"{_rel(path)}:{line} ({param})" for line, param in unbounded_limits(_parse(path))]
    assert not offenders, (
        f"Collection endpoints cap page size at {PAGE_SIZE_MAX}: declare "
        f"Query(..., le={PAGE_SIZE_MAX}) on:\n  " + "\n  ".join(offenders)
    )


# ---- The scanners themselves must keep working ----------------------------

@pytest.mark.parametrize("source,expected", [
    ('q = "SELECT a, b FROM development.fbb_comm_dev_act WHERE x = 1"', 1),
    ('q = f"SELECT {cols} FROM normalized.partner_settlements"', 1),
    ('q = "DELETE FROM audit.verification_trail"', 1),
    ('"""SELECT a FROM x.y in a docstring"""\ndef f():\n    """INSERT INTO x"""', 0),
    ('q = "SELECT 1"', 1),
    ('msg = "Please select a dealer from the list"', 0),
])
def test_sql_scanner_detects_statements(source, expected):
    assert len(sql_strings(ast.parse(source))) == expected


def test_import_scanner_sees_function_local_imports():
    tree = ast.parse("def f():\n    from backend.db import queries\n    import anthropic\n")
    assert [m for _, m in imported_modules(tree)] == ["backend.db", "anthropic"]


@pytest.mark.parametrize("source,expected", [
    ("def r(limit: int = Query(10, ge=1, le=100)): ...", 0),
    ("def r(limit: int = Query(10, ge=1)): ...", 1),
    ("def r(limit: int = Query(10, ge=1, le=500)): ...", 1),
    ("def r(*, limit: int = Query(10)): ...", 1),
    ("def r(offset: int = Query(0)): ...", 0),
])
def test_limit_scanner_flags_uncapped_pages(source, expected):
    assert len(unbounded_limits(ast.parse(source))) == expected

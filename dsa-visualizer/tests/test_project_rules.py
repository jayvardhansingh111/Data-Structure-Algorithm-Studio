"""Machine-checked project rules from the original brief.

These tests read the source code (they do not run it) so the rules cannot
silently erode as the project grows.
"""

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LOGIC_PACKAGES = ["algorithms", "data_structures", "visualization", "utils"]
ALL_PACKAGES = [*LOGIC_PACKAGES, "ui"]


def python_files(packages):
    return [path for package in packages
            for path in sorted((ROOT / package).glob("*.py")) if path.name != "__init__.py"]


def parse(path):
    return ast.parse(path.read_text(encoding="utf-8"))


@pytest.mark.parametrize("path", python_files(["algorithms"]), ids=lambda p: p.name)
def test_algorithms_never_use_builtin_sorting(path):
    for node in ast.walk(parse(path)):
        if isinstance(node, ast.Call):
            function = node.func
            is_sorted = isinstance(function, ast.Name) and function.id == "sorted"
            is_dot_sort = isinstance(function, ast.Attribute) and function.attr == "sort"
            assert not (is_sorted or is_dot_sort), f"{path.name}:{node.lineno}"


@pytest.mark.parametrize("path", python_files(LOGIC_PACKAGES),
                         ids=lambda p: str(p.relative_to(ROOT)))
def test_logic_packages_do_not_import_streamlit(path):
    for node in ast.walk(parse(path)):
        names = []
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module]
        assert all(name.split(".")[0] != "streamlit" for name in names), path.name


@pytest.mark.parametrize("path", python_files(ALL_PACKAGES) + [ROOT / "app.py"],
                         ids=lambda p: str(p.relative_to(ROOT)))
def test_no_unfinished_work_markers(path):
    marker = re.compile(r"\b(TODO|FIXME|XXX)\b|NotImplementedError")
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        assert not marker.search(line), f"{path.name}:{number}: {line.strip()}"


@pytest.mark.parametrize("path", python_files(ALL_PACKAGES) + [ROOT / "app.py"],
                         ids=lambda p: str(p.relative_to(ROOT)))
def test_no_empty_placeholder_functions(path):
    """A function whose body is only ``pass`` or ``...`` is a placeholder."""
    for node in ast.walk(parse(path)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            body = [statement for statement in node.body
                    if not (isinstance(statement, ast.Expr)
                            and isinstance(statement.value, ast.Constant)
                            and isinstance(statement.value.value, str))]  # skip docstring
            only_filler = all(
                isinstance(statement, ast.Pass)
                or (isinstance(statement, ast.Expr)
                    and isinstance(statement.value, ast.Constant)
                    and statement.value.value is Ellipsis)
                for statement in body)
            assert body and not only_filler, f"{path.name}:{node.lineno} {node.name}"


def is_property_setter(node):
    return any(isinstance(d, ast.Attribute) and d.attr == "setter" for d in node.decorator_list)


@pytest.mark.parametrize("path", python_files(ALL_PACKAGES) + [ROOT / "app.py"],
                         ids=lambda p: str(p.relative_to(ROOT)))
def test_public_items_have_docstrings(path):
    tree = parse(path)
    assert ast.get_docstring(tree), f"{path.name}: module docstring missing"
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
            if is_property_setter(node):
                continue
            assert ast.get_docstring(node), f"{path.name}:{node.lineno} {node.name}"


@pytest.mark.parametrize("path", python_files(LOGIC_PACKAGES),
                         ids=lambda p: str(p.relative_to(ROOT)))
def test_public_functions_have_return_type_hints(path):
    for node in ast.walk(parse(path)):
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            assert node.returns is not None, f"{path.name}:{node.lineno} {node.name}"


def test_line_length_limit_from_setup_cfg_is_respected():
    limit = int(re.search(r"max-line-length\s*=\s*(\d+)",
                          (ROOT / "setup.cfg").read_text()).group(1))
    for path in python_files(ALL_PACKAGES) + [ROOT / "app.py"]:
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            assert len(line) <= limit, f"{path.name}:{number} is {len(line)} columns"


def test_suggested_test_files_from_the_brief_exist():
    for name in ("sorting", "searching", "stack", "queue", "linked_list",
                 "binary_search_tree", "hash_table"):
        assert (ROOT / "tests" / f"test_{name}.py").is_file(), name

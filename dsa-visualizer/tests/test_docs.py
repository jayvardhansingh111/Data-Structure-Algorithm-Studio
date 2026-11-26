"""Keep the documentation honest: links resolve and it matches the project."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DOCS = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
CODE_FENCE = re.compile(r"```.*?```", re.S)


@pytest.mark.parametrize("doc", DOCS, ids=lambda path: path.name)
def test_relative_links_and_images_exist(doc):
    text = CODE_FENCE.sub("", doc.read_text(encoding="utf-8"))  # fenced code = examples
    for target in LINK.findall(text):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        assert (doc.parent / target.split("#")[0]).exists(), f"{doc.name}: {target}"


def test_readme_mentions_every_dependency():
    readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
    for line in (ROOT / "requirements.txt").read_text().splitlines():
        name = re.split(r"[<>=!~ ]", line.strip())[0].lower()
        if name:
            assert name in readme, name


def test_readme_documents_every_page():
    from ui import complexity_page, dashboard  # noqa: F401  (import check)
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for page in ("Dashboard", "Sorting Visualizer", "Searching Visualizer",
                 "Data Structures Playground", "Complexity Analyzer", "DSA Learning"):
        assert f"**{page}**" in readme, page


def test_readme_project_structure_names_real_files():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for path in ("app.py", "algorithms/sorting.py", "visualization/playback.py",
                 "utils/benchmarks.py", "ui/learning_content.py"):
        assert (ROOT / path).is_file()
    for name in ("sorting.py", "playback.py", "benchmarks.py", "learning_content.py"):
        assert name in readme


def test_worked_example_in_contributor_guide_is_valid_python():
    guide = (ROOT / "docs" / "ADDING_AN_ALGORITHM.md").read_text(encoding="utf-8")
    code = re.search(r"```python\n(def cocktail_sort_steps.*?)```", guide, re.S).group(1)
    namespace: dict = {}
    from algorithms.sorting import SortStep, _Tracker  # noqa: F401
    from typing import Iterator, Sequence  # noqa: F401
    exec("from algorithms.sorting import _Tracker, SortStep, Number\n"
         "from typing import Iterator, Sequence\n" + code, namespace)
    generator = namespace["cocktail_sort_steps"]
    from algorithms.sorting import SORTING_ALGORITHMS, sort_with_stats
    SORTING_ALGORITHMS["Cocktail Sort"] = generator
    try:
        assert sort_with_stats("Cocktail Sort", [5, 1, 4, 2, 8]).array == [1, 2, 4, 5, 8]
    finally:
        del SORTING_ALGORITHMS["Cocktail Sort"]

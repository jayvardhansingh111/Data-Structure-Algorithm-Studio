# Adding a new algorithm or data structure

The project is designed so a new algorithm needs a few small, clearly separated changes.
The test suite tells you if you forget one.

## Adding a sorting algorithm

Worked example: **Cocktail Sort** (Bubble Sort that alternates direction). This exact code
was run against the project and sorts correctly.

### 1. Write the step generator in `algorithms/sorting.py`

Rules every sorting generator follows:

- Create `t = _Tracker(data, record)`. It validates the input and holds the working array.
- Increase `t.comparisons` and `yield t.emit("compare", (i, j))` for every comparison.
- Use `t.swap(i, j)` and `yield t.emit("swap", (i, j))` for every swap. (Merge Sort uses
  `"overwrite"` instead; Quick Sort also uses `"pivot"`.)
- Finish with `yield t.emit("done", range(len(t.arr)), force=True)`.
- Never use `sorted()` or `.sort()`.
- Never mutate the caller's list. `_Tracker` already copies it.

```python
def cocktail_sort_steps(
    data: Sequence[Number], record: bool = True
) -> Iterator[SortStep]:
    """Bubble sort in both directions: right pass, then left pass."""
    t = _Tracker(data, record)
    start, end = 0, len(t.arr) - 1
    while start < end:
        swapped = False
        for j in range(start, end):                 # push the largest right
            t.comparisons += 1
            yield t.emit("compare", (j, j + 1))
            if t.arr[j] > t.arr[j + 1]:
                t.swap(j, j + 1)
                swapped = True
                yield t.emit("swap", (j, j + 1))
        if not swapped:
            break
        end -= 1
        swapped = False
        for j in range(end - 1, start - 1, -1):     # push the smallest left
            t.comparisons += 1
            yield t.emit("compare", (j, j + 1))
            if t.arr[j] > t.arr[j + 1]:
                t.swap(j, j + 1)
                swapped = True
                yield t.emit("swap", (j, j + 1))
        if not swapped:
            break
        start += 1
    yield t.emit("done", range(len(t.arr)), force=True)
```

### 2. Register it

Add one line to `SORTING_ALGORITHMS` (the key is the name shown in the UI):

```python
    "Cocktail Sort": cocktail_sort_steps,
```

The name now appears in the Sorting Visualizer and the benchmark list, and the parametrized
tests in `tests/test_sorting.py`, `tests/test_visualization.py` and `tests/test_app.py`
automatically run against it.

### 3. Add its complexity

In `utils/complexity.py`, add a `ComplexityInfo` to `SORTING_COMPLEXITY` with the same name.
(Cocktail Sort is O(n) best, O(n²) average and worst, O(1) space, and stable.)
`test_tables_cover_every_implemented_algorithm` fails until you do.

### 4. Add the explanation

In `ui/sorting_page.py`, add an entry to `EXPLANATIONS` with the same name (the page looks it up
and raises a `KeyError` otherwise).

### 5. Add the learning topic

In `ui/learning_content.py`, add a `Topic` with `category=SORTING`, an `example_input` and
`example_output`, and make the example text contain the sorted result. Run your example through
the real code first. `test_topics_cover_every_implemented_algorithm_and_structure` and the
example tests fail until the topic exists and is correct.

### 6. Run everything

```powershell
python -m pytest -q
```

## Adding a searching algorithm

1. Write a generator in `algorithms/searching.py` that yields `SearchStep("check", index,
   comparisons, low, high)` for each element examined and ends with `"found"` or `"not_found"`.
2. Add it to `SEARCH_ALGORITHMS`, and a `ComplexityInfo` to `SEARCHING_COMPLEXITY`.
3. Add an `EXPLANATIONS` entry in `ui/searching_page.py` and a `Topic` in `ui/learning_content.py`.
4. If it needs a different draw style, extend `visualization/searching_visualizer.py`.
5. Add tests for found, missing, empty and invalid inputs.

## Adding a data structure

1. Create `data_structures/<name>.py` with a class that raises clear exceptions for invalid
   operations and has no UI imports. Add `tests/test_<name>.py` first: empty, single-element,
   duplicate and invalid-operation cases.
2. Add a `draw_<name>` function to `visualization/structure_visualizer.py` that returns a
   Matplotlib `Figure`, plus a rendering test.
3. Add operations to `STRUCTURE_COMPLEXITY` in `utils/complexity.py`.
4. Add a tab in `ui/structures_page.py`. Follow the existing pattern: action functions that
   return a message, run through `_run` as button callbacks, with the structure kept in
   `st.session_state`.
5. Add a `Topic` in `ui/learning_content.py`.

## Checklist

- [ ] Works without Streamlit (try it in a Python shell).
- [ ] Invalid input raises a clear exception; nothing fails silently.
- [ ] Tests cover empty, single, duplicate and invalid cases.
- [ ] `python -m pytest -q` passes.
- [ ] Complexity table, page explanation and learning topic are all added.

# DSA Studio (DSA Visualizer)

An interactive web app with secure local login that **shows how classic data structures and algorithms work**.
Watch six sorting algorithms and two search algorithms run step by step, operate on five
data structures with a live drawing, measure running time and operation counts, and study
notes with pseudocode and interview questions.

Every algorithm and data structure is **implemented from scratch in Python**. The sorting
code never calls `sorted()` or `.sort()`. The project is built for learning and for
explaining in interviews, not for production use.

> **About the images:** the pictures below are rendered by `scripts/render_demo_images.py`
> from the same drawing code the app uses. See [docs/SCREENSHOTS.md](docs/SCREENSHOTS.md)
> for how to add real screenshots of the running app.

| Sorting step (Merge Sort) | Binary search | Binary search tree |
|---|---|---|
| ![Merge Sort frame](docs/images/sorting_merge.png) | ![Binary Search frame](docs/images/search_binary.png) | ![BST with highlighted search path](docs/images/bst.png) |

## Features

| Page | What you can do |
|---|---|
| **Dashboard** | Personal welcome, statistics and five clickable workspace cards (the whole card is the button). |
| **Sorting Visualizer** | Bubble, Selection, Insertion, Merge, Quick and Heap Sort as animated bars. Start / Pause / Reset / Prev / Next, a speed slider and a step slider. Random or custom arrays. Compared, swapped, pivot and merged elements are colour coded. Shows the original and sorted arrays, a plain-language explanation and best / average / worst time and extra space. |
| **Searching Visualizer** | Linear and Binary Search with a target value. Checked and ruled-out elements are highlighted, comparisons are counted, and the result shows whether and where the target was found. Binary Search sorts the array first (with this project's Merge Sort) or shows a clear error if you turn that off. |
| **Data Structures Playground** | Stack, Queue, Singly Linked List, Binary Search Tree and Hash Table (separate chaining). Every operation in the brief is a button; invalid operations show a clear message. The drawing updates after each action. |
| **Complexity Analyzer** | Complexity tables, theoretical growth curves, and a benchmark runner that measures time with `time.perf_counter()` and counts comparisons and swaps. Interactive Plotly charts. A separate chart compares linear and binary search by comparisons. |
| **DSA Learning** | For all 13 topics: definition, step by step, worked example (with a live run of the project's own code), pseudocode, complexity, real-world uses and interview questions. |

## Tech stack

| Tool | Used for |
|---|---|
| Python 3.11+ | All algorithms and structures |
| Streamlit | The interactive UI (1.40 or newer: the dashboard cards use keyed containers) |
| argon2-cffi | Argon2id password hashing for local accounts |
| Matplotlib | Sorting, searching and structure drawings |
| Plotly | Interactive benchmark and growth charts |
| NumPy | Seeded random datasets |
| pytest | Unit and end-to-end tests |

## Quick start (Windows PowerShell)

Requires Python 3.11 or newer. Check with `python --version`.

```powershell
cd dsa-visualizer
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

The app opens at <http://localhost:8501>. If Streamlit asks for an email on first run, press
Enter to skip.

If PowerShell refuses to run the activation script, run this once and try again:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

**macOS / Linux:**

```bash
cd dsa-visualizer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m streamlit run app.py
```

## Accounts: register, log in, log out

1. Start the app. You see the **Log in** page. Choose **Create an account**.
2. Fill in full name, email, username, a password of at least 12 characters, and the
   confirmation. Errors appear under the field they belong to.
3. After registering, choose **Go to Log in** (registering does not log you in by itself).
4. Log in with your **username or email**. A wrong login always shows the same message,
   "Invalid username/email or password.", so nobody can probe which accounts exist. After
   5 failed attempts the form locks for 30 seconds in that browser session.
5. **Logout** is in the sidebar. It clears the whole session, and every page needs a new login.

Every page is behind the login check in `app.py`; a `?page=` URL does not bypass it.

**JSON user storage.** Accounts live in `data/users.json` (created automatically, listed in
`.gitignore`). Each record has `user_id`, `full_name`, `email`, `username`, `password_hash`
and `created_at`. Usernames and emails are lower-cased and unique. Writes go to a temporary
file that replaces the real one, under a lock file, and a malformed file is reported rather
than overwritten. Set the environment variable `DSA_STUDIO_USERS_FILE` to use another path
(the tests do this).

**Password hashing.** Passwords are hashed with **Argon2id** (`argon2-cffi`), with a random
salt; the encoded hash stores its own parameters. If `argon2-cffi` is not installed, the
standard library's scrypt is used instead. Plain MD5 or SHA-256 are never used and
passwords or confirmations are never stored.

**Limits.** A JSON file has no multi-machine locking, no password reset, no email
verification and no per-account lockout. It is meant for one person learning on their own
computer. Do not deploy it as a public login service.

## Using your own data

- On the Sorting and Searching pages choose **Array source: Custom**, type numbers separated
  by commas or spaces (for example `45, 12, 89, 23, 7, 56`) and press **Load custom array**.
  Integers, decimals, negatives, zero and duplicates all work; up to 50 numbers.
- **Load example** fills the box with the example array, **Generate random** puts a random
  array in the box so you can edit it, and **Clear input** empties it. Nothing replaces your
  numbers unless you press one of these buttons. Choosing **Random** is just a convenience.
- Errors are explained in plain words: empty input, a missing value between commas, a value
  that is not a number, or more than 50 numbers.
- **Binary Search** needs sorted data. Tick *Sort a copy* to search a sorted copy; your original
  input is shown separately and never changed. Untick it to search exactly what you typed
  (an unsorted array is then rejected with an explanation).
- The **Data Structures Playground** takes your own values for every operation.
- The **Complexity Analyzer** lets you pick complexity classes, the largest `n`, your own
  input sizes for the theory table, and extra benchmark sizes (1 to 2000). Theory is
  labelled separately from measured times.

## Running the tests

```powershell
python -m pytest -q                       # everything (about 2 minutes)
python -m pytest -q --ignore=tests/test_app.py   # everything except the app tests (about 25 seconds)
python -m pytest tests/test_sorting.py -v        # one file
```

The test suite covers:

- every sorting and searching algorithm (empty, single, sorted, reversed, duplicate,
  negative and float inputs, invalid input, and that the input is never modified)
- every data structure, including empty-structure errors, linked-list edge cases, all BST
  delete cases, and hash-table collisions
- authentication: registration, duplicates, validation, hashing, login by username or
  email, malformed or missing JSON, session start and logout (all on temporary files)
- custom input: parsing, validation limits and that algorithms receive the exact values
- the animation controller, the drawing code, the benchmark and the complexity tables
- the whole Streamlit app, driven with Streamlit's `AppTest` (clicks, typing, sliders,
  invalid input)
- the learning content: every worked example is checked against the real implementations
- the documentation: links and images resolve, and the README matches the project
- the rules from the original brief, read from the source code: no built-in sorting in the
  algorithms, no Streamlit imports outside the UI, docstrings and type hints on public code,
  no placeholder functions, and the line-length limit

## Project structure

```
dsa-visualizer/
├── app.py                      Entry point: authentication guard, sidebar, navigation
├── auth/                       Accounts (no Streamlit imports)
│   ├── auth_service.py         register, login, password hashing, session helpers
│   ├── user_store.py           data/users.json with atomic writes and a lock
│   └── validators.py           email, username and password rules
├── data/                       users.json is created here on first run (git-ignored)
├── requirements.txt
├── pytest.ini
├── setup.cfg                   style settings (pycodestyle, mypy)
├── algorithms/                 Pure Python, no UI imports
│   ├── sorting.py              6 sorting algorithms as step generators
│   ├── searching.py            linear and binary search as step generators
│   └── validation.py           input checks shared by the algorithms
├── data_structures/            Pure Python, no UI imports
│   ├── stack.py  queue.py  linked_list.py
│   └── binary_search_tree.py  hash_table.py
├── visualization/              Turns steps into pictures (no Streamlit)
│   ├── sorting_visualizer.py  searching_visualizer.py  structure_visualizer.py
│   ├── complexity_charts.py    Plotly charts
│   ├── playback.py             Start / Pause / Reset / Step / Speed logic
│   └── theme.py                shared colours
├── utils/
│   ├── complexity.py           complexity tables (single source of truth)
│   ├── benchmarks.py           timing and operation counting
│   └── inputs.py               parsing text typed into the UI
├── ui/                         Streamlit pages (thin layer over everything above)
│   ├── styles.py               dark theme and animations (one stylesheet)
│   ├── login_page.py  register_page.py  navigation.py
│   ├── components.py           array input and the animation player
│   ├── dashboard.py  sorting_page.py  searching_page.py
│   ├── structures_page.py  complexity_page.py  learning_page.py
│   └── learning_content.py     study notes as plain data
├── scripts/render_demo_images.py
├── tests/                      pytest suite
└── docs/                       screenshots guide, contributor guide, images
```

## How it works

```
algorithms/*.py ──yield──▶ SortStep / SearchStep  (one per compare, swap, write ...)
                                  │
              visualization/*  ◀──┘  turns a step into a Matplotlib figure
                                  │
              playback.py     ◀───┤  decides WHICH step to show (play, pause, seek)
                                  │
              ui/*.py         ◀───┘  buttons and sliders; knows nothing about algorithms' internals
```

- **Algorithms are generators.** Each sorting or searching function yields a small record
  every time it compares, swaps or writes. The animation replays those records, and the
  plain functions (`merge_sort(data)`) just run the generator to the end. There is only one
  implementation of each algorithm, so what you see is exactly what is tested.
- **Algorithms and UI are separate.** Nothing in `algorithms/`, `data_structures/`,
  `visualization/` or `utils/` imports Streamlit, so all of it can be used and tested on
  its own.
- **Animation uses precomputed frames.** The frames are built once, so Pause, Prev, Next
  and the step slider are simple index changes.

### Design decisions and trade-offs

- **Quick Sort uses an explicit stack, not recursion**, and always handles the smaller
  partition first. Sorted input is the worst case for a last-element pivot, and recursion
  would crash at about 1000 elements. A test inspects the stack size.
- **Merge Sort compares first and writes afterwards**, so the highlighted bars always show
  the values really being compared.
- **BST operations are iterative** so that a degenerate (linked-list-shaped) tree of
  thousands of nodes cannot hit Python's recursion limit.
- **The hash table uses its own deterministic hash** instead of Python's `hash()`, which is
  randomized for strings between runs and would make demos non-reproducible.
- **The Queue is a linked list with head and tail pointers**, so enqueue and dequeue are
  both O(1). `list.pop(0)` would be O(n).
- **Benchmarks report medians and exact operation counts**, show min to max as error bars,
  and always display the caveats below. The search benchmark counts comparisons only,
  because both searches validate their input first and that O(n) check would distort a
  timing chart.
- **Complexity numbers live in one place** (`utils/complexity.py`). The Complexity and
  Learning pages both read from it, and a test checks that every implemented algorithm has
  an entry.

## Reading the benchmark results honestly

- Timings depend on your machine, Python version and what else is running.
- Every algorithm here runs as a step generator, which adds overhead to each comparison.
  Absolute times are larger than a plain loop would give.
- Results change with the input type. One measurement does not prove an algorithm is always
  faster. Comparison and swap counts are exact and repeatable and are the more reliable way
  to compare algorithms.

## Limitations

- Animations accept up to **50 numbers**, and benchmarks up to **2000** elements (the
  quadratic sorts take seconds beyond that).
- The BST is **not self-balancing**, so sorted inserts produce a tall, thin tree (this is
  deliberate and visible in the app).
- Hash table keys must be `int` or `str`; the BST and the search pages work with numbers.
- Quick Sort uses the last element as pivot, so its O(n²) worst case on sorted or reversed
  input is real and shows up in the benchmarks.
- Sorting, searching and structure drawings are Matplotlib images on a white background, so
  in the dark theme they appear as light panels. The Complexity Analyzer charts are Plotly.
- Accounts are stored in a local JSON file (see below), which is fine for a learning project
  but not a production authentication service.
- State is kept per browser session and is not saved between sessions.
- The original algorithms and pages were verified on Python 3.11 and 3.12 with Streamlit,
  Matplotlib, Plotly, NumPy and pytest. `requirements.txt` sets minimum versions only, so a
  future major release of a dependency could need a small fix. Run the tests on your
  machine (see above) to confirm everything works with your versions.
- The test suite drives the app with Streamlit's test harness. There are no browser-based
  tests, so visual layout is checked by eye.

## Code style

PEP 8 with a 100-column line limit (which PEP 8 allows when a team agrees on it), configured in
`setup.cfg`. Public functions and classes have docstrings and the logic packages have type
hints; `tests/test_project_rules.py` enforces the docstring, type-hint, line-length, no-Streamlit
and no-built-in-sorting rules. Check style yourself with `pip install pycodestyle mypy`, then
`python -m pycodestyle app.py algorithms data_structures visualization utils ui scripts tests` and
`python -m mypy algorithms data_structures utils visualization`.

## Extending the project

See [docs/ADDING_AN_ALGORITHM.md](docs/ADDING_AN_ALGORITHM.md) for a step-by-step guide with a
worked example.

## License

MIT. See [LICENSE](LICENSE).

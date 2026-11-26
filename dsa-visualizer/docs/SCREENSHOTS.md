# Screenshots and demo capture guide

Good visuals make a project far easier to understand in a README or on a resume. This guide
covers the images already generated for you and the real screenshots worth adding.

## 1. Sample renders (already in `docs/images/`)

`scripts/render_demo_images.py` writes eight PNGs using the same drawing functions as the app:

```powershell
python -m scripts.render_demo_images
```

| File | Shows |
|---|---|
| `sorting_merge.png` | A Merge Sort frame mid-merge |
| `sorting_quick.png` | A Quick Sort frame |
| `search_binary.png` | A Binary Search frame with L / M / H markers |
| `stack.png`, `queue.png`, `linked_list.png` | The three linear structures |
| `bst.png` | A BST with a search path highlighted |
| `hash_table.png` | A hash table with a collision chain |

These are renders of the drawing code, **not screenshots of the app**, so label them that way.

## 2. Real screenshots to take

Start the app (`streamlit run app.py`), use a light theme, and make the browser window about
1400 pixels wide so the two-column layouts fit. Save the files in `docs/images/` with these names:

| File name | How to set it up |
|---|---|
| `app_dashboard.png` | Open **Dashboard**. |
| `app_sorting.png` | **Sorting Visualizer**, Bubble Sort, Custom array `5, 2, 9, 1, 7, 3`. Press **Next** about five times so some bars are amber or red. |
| `app_searching.png` | **Searching Visualizer**, Binary Search, Custom `9, 1, 5, 3, 7, 11, 2`, target `7`. Step until the L / M / H markers show. |
| `app_structures.png` | **Data Structures Playground**, Binary Search Tree tab, click **Load example**, search for `7`. |
| `app_hash_table.png` | Hash Table tab with 4 buckets, click **Load example** so a collision chain is visible. |
| `app_complexity.png` | **Complexity Analyzer**, Sorting benchmark tab. Run it with the defaults and capture the runtime chart plus the blue caveats box. |
| `app_learning.png` | **DSA Learning**, any topic, **Pseudocode** or **Example** tab. |

Tips:
- On Windows press **Win + Shift + S** to capture a region.
- Hide bookmarks, other tabs and personal information before capturing.
- Keep each image under about 500 KB (crop; use PNG).
- Capture the benchmark chart **after** it has finished so it is not mid-update.

## 3. An animated demo (optional but effective)

A short GIF of the sorting animation shows the main feature in seconds.

1. Install a screen recorder that exports GIFs (ScreenToGif is a free choice on Windows).
2. Record the Sorting Visualizer: choose Quick Sort, press **Start** with speed about 6 and let it finish.
3. Keep it under about 10 seconds and 5 MB, and save it as `docs/images/sorting_demo.gif`.

## 4. Adding images to the README

```markdown
![Sorting visualizer running Bubble Sort](docs/images/app_sorting.png)
```

Use relative paths like this so the images show on GitHub. Always add alt text.

## 5. Checklist before publishing

- [ ] No personal data visible in any image.
- [ ] Every image referenced in `README.md` exists (the test suite checks this).
- [ ] Images of renders are described as renders, and app screenshots as screenshots.

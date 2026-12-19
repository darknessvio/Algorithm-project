# Book Search

Book Search looks up catalogue books by **ID** or **title** using either a
binary search tree (BST) or QuickSort followed by binary search. Choose the
algorithm before entering queries. The program reports preprocessing (build)
time immediately after constructing the chosen structure, then reports query
and combined time when finished.

The reusable, console-independent implementations are together in
[`BookSearch.h`](BookSearch.h), ready for a future GUI to include and call.

## Build and test (Linux)

From the project directory:

```fish
cmake -S . -B build
cmake --build build --parallel 4
ctest --test-dir build --output-on-failure
```

Or run the test executable directly with `./build/tests`.

## Run the interactive program

```fish
./build/cli
```

1. Enter a catalogue CSV path, for example `sample_books.csv`.
2. Choose `BST` or `QuickSort` (or `1` for BST, `2` for QuickSort).
3. Enter one ID or title per line; the program detects which kind you entered.
   Enter `q` to finish.

For ID queries, a match prints its title. For title queries, a match prints its
ID and title. Matches always display both ID and title, followed by that
individual search's elapsed time. A missing book prints `Not found` and its
search time. Integer input is treated as an ID; any other text is treated as a
title.


Choosing `id` and querying `5` then `8` prints `Physics` then `Not found`.
Choosing `title` and querying `Physics` prints ID `5` and its title.

The CSV format is `id,title`. Only the first comma separates the ID, so titles
may contain commas. Blank lines and lines without a valid integer ID and comma
are skipped. Empty titles are valid. IDs are expected to be unique.

## GUI-facing API

```cpp
std::vector<Book> catalogue{{12, "Math"}, {5, "Physics"}};
BSTSearcher searcher; // or QuickSortSearcher
searcher.build(catalogue);

const Book* byId = searcher.findById(5);
const Book* byTitle = searcher.findByTitle("Physics");
```

Both methods return `nullptr` when no book matches. Returned pointers remain
valid until the searcher is rebuilt or destroyed. If multiple books have the
same title, both algorithms return the matching book with the lowest ID.
Searching by title takes O(n); searching by ID takes O(h) for BST and O(log n)
for QuickSort + Binary Search. See the implementation-specific pseudocode:
[`BST_PSEUDOCODE.md`](BST_PSEUDOCODE.md) and
[`QUICKSORT_PSEUDOCODE.md`](QUICKSORT_PSEUDOCODE.md).

## Interactive GUI (Streamlit)

An interactive Dark Mode dashboard is included for live BST vs QuickSort comparisons, BST tree visualization, balance diagnostics, and exportable benchmarks.

### Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py

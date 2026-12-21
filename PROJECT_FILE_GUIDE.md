# Project File Guide

This project is a book catalogue search and algorithm comparison application. It
uses `sample_books.csv` as the sample catalogue and provides:

- a C++ command-line application;
- C++ automated tests;
- a Python Streamlit interface for search, visualization, and benchmarking.

The C++ CLI and Streamlit algorithm demos now both use book titles as their
primary ordering key. Titles are compared case-insensitively, with IDs used to
order books that have the same title.

The two implemented C++ algorithms are:

1. **BST** - inserts books in CSV order into a binary search tree ordered by
   title.
2. **QuickSort + Binary Search** - sorts books by title, then uses binary
   search for title lookups.

## The CSV format

The catalogue format is:

```text
ID,Title
1,Math
2,Physics
9,History, Ancient Civilizations
```

`sample_books.csv` is currently headerless. Each row contains an integer ID,
followed by a comma and the book title.

Important CSV behavior:

- The C++ loader splits at the **first comma**. For example,
  `9,History, Ancient Civilizations` becomes ID `9` and title
  `History, Ancient Civilizations`.
- Blank lines are ignored by the C++ loader.
- Rows with a missing comma or an invalid integer ID are ignored by the C++
  loader.
- Leading and trailing spaces and tabs are removed from IDs and titles.
- The C++ loader accepts a UTF-8 BOM at the beginning of the first line.
- Empty titles are valid; the ID must still be a valid integer.
- IDs are expected to be unique. Both C++ searchers keep the first record when
  an ID is duplicated.
- The Streamlit interface treats the first column as `ID` and the second column
  as `Title`. It can also replace the catalogue with a CSV uploaded in the
  sidebar.

## How the data is used

The normal C++ flow is:

```text
sample_books.csv
      |
      v
main_cli.cpp loadBooks()
      |
      v
std::vector<Book>
      |
      v
BSTSearcher or QuickSortSearcher::build()
      |
      v
findById() or findByTitle()
```

The normal Streamlit flow is:

```text
sample_books.csv or uploaded CSV
      |
      v
app.py load_initial_csv()
      |
      v
Pandas DataFrame
      |
      +--> BookBST for title-based BST searches and visualization
      |
      +--> Python quicksort and binary-search functions for comparison
```

## Source files

### `BookSearch.h`

This is the main C++ implementation and public API. It defines:

- `Book`: an ID and title pair;
- `Searcher`: an abstract interface used by both algorithms;
- `BSTSearcher`: the binary search tree implementation;
- `QuickSortSearcher`: the in-memory sort and binary search implementation.

`build(books)` constructs the selected data structure. `findById(id)` and
`findByTitle(title)` perform lookups. `search(id)` is a small test-friendly
helper that returns either the title or `"Not found"`.

BST behavior:

- Books are inserted in CSV order, ordered by case-insensitive title and then
  by ID when titles match.
- Title lookup follows left/right pointers and takes O(h), where `h` is the
  tree height.
- ID lookup scans a separate list and takes O(n), because IDs are not the
  tree's ordering key.
- Already alphabetically sorted input can produce a skewed tree with height n.
- Destruction is iterative, so it does not rely on recursive stack cleanup.

QuickSort behavior:

- `build()` copies unique-ID records and sorts them by case-insensitive title,
  using ID to order equal titles.
- Partitioning uses median-of-three pivot selection and Hoare partitioning.
- Ranges with fewer than 16 elements use insertion sort.
- Title lookup uses binary search and takes O(log n).
- ID lookup scans the title-sorted vector and takes O(n).
- When titles match ignoring case, the lowest-ID book is returned.

### `main_cli.cpp`

This is the C++ command-line entry point.

Its responsibilities are:

1. Prompt for a CSV path.
2. Open the file and convert valid rows into `std::vector<Book>`.
3. Prompt for BST or QuickSort.
4. Measure preprocessing/build time.
5. Repeatedly accept an integer ID, a title, or a title followed by an ID.
6. For a combined query such as `Math 1`, search for the full title first,
   then the title portion, and use the ID only if neither title matches.
7. Print the matching book or `"Not found"`.
8. Report individual query time and total elapsed time.

Enter `q` or `Q` to finish the query loop. For `Math 1`, a matching title
takes priority; if `Math` is not in the catalogue, the CLI tries ID `1`.

Example:

```text
Catalogue CSV path: sample_books.csv
Choose algorithm (1 = BST, 2 = QuickSort): 1
> 5
ID: 5, Title: World History
> Physics
ID: 2, Title: Physics
> q
```

### `main_tests.cpp`

This executable contains assertion-based C++ tests. It checks:

- empty, single-book, and repeated searches;
- positive, negative, and boundary integer IDs;
- title search and repeated titles;
- QuickSort behavior on sorted and reversed catalogues;
- cutoff and order behavior for small and larger datasets;
- skewed and shuffled catalogues;
- title and ID lookup behavior in both implementations.

It calls both implementations directly and returns normally when all assertions
pass. Tests are run through CTest under the name `book_search_tests`.

### `CMakeLists.txt`

This is the CMake build file. It:

- requires CMake 3.16 or newer;
- declares a C++17 project;
- builds the `cli` executable from `main_cli.cpp`;
- builds the `tests` executable from `main_tests.cpp`;
- enables C++ optimization and warning options;
- registers `book_search_tests` with CTest.

To build and test:

```bash
cmake -S . -B build
cmake --build build --parallel 4
ctest --test-dir build --output-on-failure
```

Run the CLI with:

```bash
./build/cli
```

### `app.py`

This is the Streamlit interactive dashboard.

It loads `sample_books.csv` into session state, or lets the user upload and
replace the catalogue. It also supports adding and deleting books and resetting
the sample catalogue.

The main parts are:

- `highlight_text()` - highlights matching text in result cards.
- `BSTNode` and `BookBST` - a Python BST used for title searches and
  visualization.
- `build_bst_figure()` - creates the Plotly tree graph and marks visited,
  active, and found nodes.
- `quicksort_books()` - recursively sorts title/ID pairs for the Python demo.
- `binary_search_with_trace()` - performs binary search and records each
  search step.
- `load_initial_csv()` - loads the default or uploaded catalogue and returns a
  Pandas DataFrame.

The interface contains five tabs:

- **Live Race** - compares BST and QuickSort + binary search;
- **BST Tree & Playback** - visualizes and steps through BST search;
- **Benchmark** - measures and exports generated dataset performance;
- **Complexity & Pseudocode** - shows complexity and both pseudocode documents;
- **Manage Catalog** - displays and deletes catalogue records.

Both the Python Streamlit demos and C++ CLI now order records by title
case-insensitively. The CLI still accepts integer IDs as queries, but those
lookups scan the records because the data structures are ordered by title.

Run the dashboard with:

```bash
pip install -r requirements.txt
streamlit run app.py
```

### `sample_books.csv`

This is the default book catalogue used by the C++ CLI and Streamlit app. It
currently contains 20 headerless `ID,Title` records.

Line 9 demonstrates a title containing a comma:

```text
9,History, Ancient Civilizations
```

The C++ loader correctly preserves that title by splitting only at the first
comma. The Streamlit loader loads it as two CSV columns and uses the title
column for display.

### `BST_PSEUDOCODE.md`

Contains pseudocode for `BSTSearcher` in `BookSearch.h`. It documents:

- build and insertion;
- title search;
- linear ID search;
- duplicate-ID handling;
- iterative tree destruction;
- complexity and alphabetical-input worst cases.

### `QUICKSORT_PSEUDOCODE.md`

Contains pseudocode for `QuickSortSearcher` in `BookSearch.h`. It documents:

- median-of-three pivot selection;
- Hoare partitioning;
- small-range insertion sort;
- tail-recursion optimization;
- title binary search;
- linear ID search;
- average, worst-case, and space complexity.

### `README.md`

Contains the existing project overview, build instructions, CLI usage, GUI API
example, and Streamlit instructions.

### `requirements.txt`

Lists the Python packages needed by `app.py`:

- `streamlit`
- `pandas`
- `plotly`

### `build/`

Generated build directory. It contains CMake metadata, object files, test logs,
and executables such as:

- `build/cli` - C++ command-line application;
- `build/tests` - C++ assertion test executable.

The `build/` directory is normally recreated rather than edited by hand.
Re-running CMake may also create additional targets or generated benchmarks
depending on the build configuration.

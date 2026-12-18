# QuickSort + Binary Search pseudocode

This describes `QuickSortSearcher` in [`BookSearch.h`](BookSearch.h).

## Build and quicksort

```text
build(books):
    copy books into the internal vector
    if vector has more than one book:
        quickSort(0, vector length)

quickSort(first, last):                 # half-open range [first, last)
    while last - first >= 16:
        split = partition(first, last)
        leftSize = split - first
        rightSize = last - split
        if leftSize < rightSize:
            quickSort(first, split)     # recurse on the smaller side
            first = split              # loop over the larger side
        else:
            quickSort(split, last)
            last = split
    if last - first > 1:
        insertionSort(first, last)

medianOfThree(first, middle, last):
    compare the books at first, middle, and last
    return the index of the median ID

partition(first, last):                # Hoare partition
    middle = first + (last - first) / 2
    pivot = copy of the median-of-three book among:
            vector[first], vector[middle], vector[last - 1]
    left = first
    right = last - 1
    repeat:
        increment left while vector[left].id < pivot.id
        decrement right while pivot.id < vector[right].id
        if left >= right:
            return right + 1
        swap vector[left] and vector[right]
        increment left
        decrement right

insertionSort(first, last):
    for i from first + 1 to last - 1:
        value = vector[i]
        position = i
        while position > first and value.id < vector[position - 1].id:
            vector[position] = vector[position - 1]
            decrement position
        vector[position] = value
```

Partition is O(k) for k books. Quicksort is O(n log n) on average and has a
theoretical O(n²) worst case. Median-of-three avoids the simple sorted-input
worst case in practice. Recursing on the smaller partition and looping over the
larger one bounds recursion depth to O(log n). Insertion sort is O(k²), but is
only used when k < 16.

## Search by ID

```text
findById(id):
    low = 0
    high = vector length
    while low < high:
        middle = low + (high - low) / 2
        if vector[middle].id < id:
            low = middle + 1
        else if vector[middle].id == id:
            return address of vector[middle]
        else:
            high = middle
    return null
```

The midpoint avoids overflow from adding the bounds. ID search takes O(log n).
The convenience method `search(id)` returns the title or `"Not found"`.

## Search by title

```text
findByTitle(title):
    for each book in the ID-sorted vector, from beginning to end:
        if book.title equals title:
            return address of book
    return null
```

If titles repeat, this returns the match with the lowest ID. Title search is
O(n) because the vector is ordered by ID, not title.

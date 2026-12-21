# QuickSort + Binary Search pseudocode

This describes `QuickSortSearcher` in [`BookSearch.h`](BookSearch.h). Titles
are compared case-insensitively; IDs break ties between identical titles.

## Build and quicksort

```text
build(books):
    copy the first book for each ID into the internal vector
    if vector has more than one book:
        quickSort(0, vector length)

less(left, right):
    if lowercase(left.title) != lowercase(right.title):
        return lowercase(left.title) < lowercase(right.title)
    return left.id < right.id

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
    compare the books at first, middle, and last using less()
    return the index of the median book

partition(first, last):                # Hoare partition
    middle = first + (last - first) / 2
    pivot = copy of the median-of-three book among:
            vector[first], vector[middle], vector[last - 1]
    left = first
    right = last - 1
    repeat:
        increment left while less(vector[left], pivot)
        decrement right while less(pivot, vector[right])
        if left >= right:
            return right + 1
        swap vector[left] and vector[right]
        increment left
        decrement right

insertionSort(first, last):
    for i from first + 1 to last - 1:
        value = vector[i]
        position = i
        while position > first and less(value, vector[position - 1]):
            vector[position] = vector[position - 1]
            decrement position
        vector[position] = value
```

Partition is O(k) for k books. Quicksort is O(n log n) on average and has a
theoretical O(n²) worst case. Median-of-three avoids the simple sorted-input
worst case in practice. Recursing on the smaller partition and looping over
the larger one bounds recursion depth to O(log n). Insertion sort is O(k²),
but is only used when k < 16.

## Search by title

```text
findByTitle(title):
    low = 0
    high = vector length
    while low < high:
        middle = low + (high - low) / 2
        if lowercase(vector[middle].title) < lowercase(title):
            low = middle + 1
        else:
            high = middle
    if low < vector length and lowercase(vector[low].title) == lowercase(title):
        return address of vector[low]
    return null
```

The title-sorted vector lets the search use binary search in O(log n). When
titles match ignoring case, the lowest-ID book is returned.

## Search by ID

```text
findById(id):
    for each book in the title-sorted vector:
        if book.id equals id:
            return address of book
    return null
```

Because the vector is ordered by title rather than ID, ID lookup takes O(n).
The convenience method `search(id)` returns the title or `"Not found"`.

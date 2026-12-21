# BST pseudocode

This describes `BSTSearcher` in [`BookSearch.h`](BookSearch.h). A node stores
one `Book`, a left pointer, and a right pointer. Titles, compared
case-insensitively, are the primary tree keys; IDs break ties between identical
titles.

## Build and insert

```text
build(books):
    clear the old tree and ID lookup list
    for each book in input order:
        if its ID has already appeared:
            continue
        add book to the ID lookup list
        insert(book)

insert(book):
    link = address of root
    while *link is not null:
        if lowercase(book.title) < lowercase((*link).book.title):
            link = address of (*link).left
        else if lowercase(book.title) > lowercase((*link).book.title):
            link = address of (*link).right
        else if book.id < (*link).book.id:
            link = address of (*link).left
        else if book.id > (*link).book.id:
            link = address of (*link).right
        else:
            return
    *link = new Node(book)
```

The first CSV record becomes the root. Each later title goes left when it is
alphabetically smaller, or right when it is larger. The tree is not
self-balancing, so its shape depends on input order. Inserting already sorted
titles can make a chain. Building n books takes O(nh), where h is tree height.

## Search by title

```text
findByTitle(title):
    node = root
    match = null
    while node is not null:
        compare lowercase(node.book.title) with lowercase(title)
        if node title is smaller:
            node = node.right
        else:
            if titles are equal:
                match = node
            node = node.left
    return match
```

This follows the BST ordering and finds the first matching title in
title-and-ID order. Title search takes O(h) time.

## Search by ID

```text
findById(id):
    for each book in the ID lookup list:
        if book.id equals id:
            return address of book
    return null
```

The tree is ordered by title, not ID, so ID lookup scans the list and takes
O(n). The convenience method `search(id)` returns the found title or
`"Not found"`.

## Destruction

```text
while root is not null:
    if root.left is not null:
        left = root.left
        root.left = left.right
        left.right = root
        root = left
    else:
        next = root.right
        delete root
        root = next
```

This rotation-based deletion is iterative and takes O(n) time, including for a
degenerate tree.

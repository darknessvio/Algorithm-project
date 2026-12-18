# BST pseudocode

This describes `BSTSearcher` in [`BookSearch.h`](BookSearch.h). A node stores
one `Book`, a left pointer, and a right pointer. IDs are the tree keys.

## Build and insert

```text
build(books):
    clear the old tree iteratively
    for each book in books, in input order:
        insert(book)

insert(book):
    link = address of root
    while *link is not null:
        if book.id < (*link).book.id:
            link = address of (*link).left
        else if (*link).book.id < book.id:
            link = address of (*link).right
        else:
            return                    # duplicate ID; keep existing book
    *link = new Node(book)
```

An insertion takes O(h) time, where h is tree height. Building n books takes
O(nh), which is O(n²) for sorted IDs and O(n log n) for a balanced tree.
Insertion is iterative.

## Search by ID

```text
findById(id):
    node = root
    while node is not null:
        if id < node.book.id:
            node = node.left
        else if node.book.id < id:
            node = node.right
        else:
            return address of node.book
    return null
```

The convenience method `search(id)` returns the found title or `"Not found"`.
ID search takes O(h) time.

## Search by title

```text
findByTitle(title):
    pending = empty stack
    node = root
    while node is not null or pending is not empty:
        while node is not null:
            push node onto pending
            node = node.left
        node = pop pending
        if node.book.title equals title:
            return address of node.book
        node = node.right
    return null
```

In-order traversal visits books from lowest ID to highest ID. If multiple books
share a title, this returns the one with the lowest ID. Title search takes O(n)
time and O(h) extra stack space.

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

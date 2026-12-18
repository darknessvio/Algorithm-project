#ifndef BOOK_SEARCH_H
#define BOOK_SEARCH_H

#include <cstddef>
#include <string>
#include <utility>
#include <vector>

struct Book {
    int id;
    std::string title;
};

class Searcher {
public:
    virtual ~Searcher() = default;
    virtual void build(const std::vector<Book>& books) = 0;
    virtual const Book* findById(int id) const = 0;
    virtual const Book* findByTitle(const std::string& title) const = 0;
    virtual std::string search(int id) const = 0;
    virtual const char* name() const = 0;
};

class BSTSearcher final : public Searcher {
public:
    ~BSTSearcher() override {
        clear();
    }

    BSTSearcher() = default;
    BSTSearcher(const BSTSearcher&) = delete;
    BSTSearcher& operator=(const BSTSearcher&) = delete;

    void build(const std::vector<Book>& books) override {
        clear();
        for (const Book& book : books) {
            insert(book);
        }
    }

    const Book* findById(int id) const override {
        // Iterative search takes O(h), where h is the tree height.
        const Node* current = root_;
        while (current != nullptr) {
            if (id < current->book.id) {
                current = current->left;
            } else if (current->book.id < id) {
                current = current->right;
            } else {
                return &current->book;
            }
        }
        return nullptr;
    }

    const Book* findByTitle(const std::string& title) const override {
        // In-order traversal takes O(n) time and returns the lowest-ID title match.
        std::vector<const Node*> pending;
        const Node* current = root_;
        while (current != nullptr || !pending.empty()) {
            while (current != nullptr) {
                pending.push_back(current);
                current = current->left;
            }
            current = pending.back();
            pending.pop_back();
            if (current->book.title == title) {
                return &current->book;
            }
            current = current->right;
        }
        return nullptr;
    }

    std::string search(int id) const override {
        const Book* book = findById(id);
        return book == nullptr ? "Not found" : book->title;
    }

    const char* name() const override {
        return "BST";
    }

private:
    struct Node {
        explicit Node(const Book& value) : book(value) {}
        Book book;
        Node* left = nullptr;
        Node* right = nullptr;
    };

    void insert(const Book& book) {
        // Iterative insertion takes O(h); sorted IDs can make h = n.
        Node** link = &root_;
        while (*link != nullptr) {
            if (book.id < (*link)->book.id) {
                link = &((*link)->left);
            } else if ((*link)->book.id < book.id) {
                link = &((*link)->right);
            } else {
                return;
            }
        }
        *link = new Node(book);
    }

    void clear() noexcept {
        // Iterative rotations free even a degenerate tree without recursion.
        while (root_ != nullptr) {
            if (root_->left != nullptr) {
                Node* left = root_->left;
                root_->left = left->right;
                left->right = root_;
                root_ = left;
            } else {
                Node* right = root_->right;
                delete root_;
                root_ = right;
            }
        }
    }

    Node* root_ = nullptr;
};

class QuickSortSearcher final : public Searcher {
public:
    void build(const std::vector<Book>& books) override {
        books_ = books;
        if (books_.size() > 1) {
            quickSort(0, books_.size());
        }
    }

    const Book* findById(int id) const override {
        // Binary search takes O(log n) on the ID-sorted vector.
        std::size_t low = 0;
        std::size_t high = books_.size();
        while (low < high) {
            const std::size_t middle = low + (high - low) / 2;
            if (books_[middle].id < id) {
                low = middle + 1;
            } else if (books_[middle].id == id) {
                return &books_[middle];
            } else {
                high = middle;
            }
        }
        return nullptr;
    }

    const Book* findByTitle(const std::string& title) const override {
        // The vector is ID-sorted, so the first linear match has the lowest ID.
        for (const Book& book : books_) {
            if (book.title == title) {
                return &book;
            }
        }
        return nullptr;
    }

    std::string search(int id) const override {
        const Book* book = findById(id);
        return book == nullptr ? "Not found" : book->title;
    }

    const char* name() const override {
        return "QuickSort + Binary Search";
    }

private:
    static bool less(const Book& left, const Book& right) {
        return left.id < right.id;
    }

    std::size_t medianOfThree(
        std::size_t first,
        std::size_t middle,
        std::size_t last) const {
        if (less(books_[first], books_[middle])) {
            if (less(books_[middle], books_[last])) {
                return middle;
            }
            return less(books_[first], books_[last]) ? last : first;
        }
        if (less(books_[first], books_[last])) {
            return first;
        }
        return less(books_[middle], books_[last]) ? last : middle;
    }

    std::size_t partition(std::size_t first, std::size_t last) {
        // Hoare partition takes O(k) on a range of k books.
        const std::size_t middle = first + (last - first) / 2;
        const Book pivot = books_[medianOfThree(first, middle, last - 1)];
        std::size_t left = first;
        std::size_t right = last - 1;

        while (true) {
            while (less(books_[left], pivot)) {
                ++left;
            }
            while (less(pivot, books_[right])) {
                --right;
            }
            if (left >= right) {
                return right + 1;
            }
            std::swap(books_[left], books_[right]);
            ++left;
            --right;
        }
    }

    void insertionSort(std::size_t first, std::size_t last) {
        // Insertion sort is O(k^2), used only for ranges smaller than 16.
        for (std::size_t i = first + 1; i < last; ++i) {
            Book value = std::move(books_[i]);
            std::size_t position = i;
            while (position > first && less(value, books_[position - 1])) {
                books_[position] = std::move(books_[position - 1]);
                --position;
            }
            books_[position] = std::move(value);
        }
    }

    void quickSort(std::size_t first, std::size_t last) {
        constexpr std::size_t insertionSortCutoff = 16;
        while (last - first >= insertionSortCutoff) {
            const std::size_t split = partition(first, last);
            const std::size_t leftSize = split - first;
            const std::size_t rightSize = last - split;
            if (leftSize < rightSize) {
                quickSort(first, split);
                first = split;
            } else {
                quickSort(split, last);
                last = split;
            }
        }
        if (last > first + 1) {
            insertionSort(first, last);
        }
    }

    std::vector<Book> books_;
};

#endif

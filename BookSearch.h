#ifndef BOOK_SEARCH_H
#define BOOK_SEARCH_H

#include <cctype>
#include <cstddef>
#include <string>
#include <string_view>
#include <unordered_set>
#include <utility>
#include <vector>

struct Book {
    int id;
    std::string title;
};

namespace book_search_detail {

inline int compareTitles(std::string_view left, std::string_view right) {
    std::size_t index = 0;
    while (index < left.size() && index < right.size()) {
        const int leftChar =
            std::tolower(static_cast<unsigned char>(left[index]));
        const int rightChar =
            std::tolower(static_cast<unsigned char>(right[index]));
        if (leftChar != rightChar) {
            return leftChar < rightChar ? -1 : 1;
        }
        ++index;
    }
    if (left.size() == right.size()) {
        return 0;
    }
    return left.size() < right.size() ? -1 : 1;
}

inline bool bookLess(const Book& left, const Book& right) {
    const int titleOrder = compareTitles(left.title, right.title);
    return titleOrder == 0 ? left.id < right.id : titleOrder < 0;
}

}  // namespace book_search_detail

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
        idLookup_.clear();
        std::unordered_set<int> seenIds;
        for (const Book& book : books) {
            if (!seenIds.insert(book.id).second) {
                continue;
            }
            idLookup_.push_back(book);
            insert(book);
        }
    }

    const Book* findById(int id) const override {
        for (const Book& book : idLookup_) {
            if (book.id == id) {
                return &book;
            }
        }
        return nullptr;
    }

    const Book* findByTitle(const std::string& title) const override {
        const Node* current = root_;
        const Node* match = nullptr;
        while (current != nullptr) {
            const int order =
                book_search_detail::compareTitles(current->book.title, title);
            if (order < 0) {
                current = current->right;
            } else {
                if (order == 0) {
                    match = current;
                }
                current = current->left;
            }
        }
        return match == nullptr ? nullptr : &match->book;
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
        // Titles are the primary key; IDs order books with identical titles.
        Node** link = &root_;
        while (*link != nullptr) {
            if (book_search_detail::bookLess(book, (*link)->book)) {
                link = &((*link)->left);
            } else if (book_search_detail::bookLess((*link)->book, book)) {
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
    std::vector<Book> idLookup_;
};

class QuickSortSearcher final : public Searcher {
public:
    void build(const std::vector<Book>& books) override {
        books_.clear();
        std::unordered_set<int> seenIds;
        for (const Book& book : books) {
            if (seenIds.insert(book.id).second) {
                books_.push_back(book);
            }
        }
        if (books_.size() > 1) {
            quickSort(0, books_.size());
        }
    }

    const Book* findById(int id) const override {
        for (const Book& book : books_) {
            if (book.id == id) {
                return &book;
            }
        }
        return nullptr;
    }

    const Book* findByTitle(const std::string& title) const override {
        // The vector is title-sorted; lower_bound finds the lowest-ID title match.
        std::size_t low = 0;
        std::size_t high = books_.size();
        while (low < high) {
            const std::size_t middle = low + (high - low) / 2;
            if (book_search_detail::compareTitles(
                    books_[middle].title, title) < 0) {
                low = middle + 1;
            } else {
                high = middle;
            }
        }
        if (low < books_.size() &&
            book_search_detail::compareTitles(books_[low].title, title) == 0) {
            return &books_[low];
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
        return book_search_detail::bookLess(left, right);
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

#include "BookSearch.h"

#include <algorithm>
#include <cassert>
#include <limits>
#include <random>
#include <string>
#include <vector>

namespace {

void checkBoth(
    const std::vector<Book>& books,
    const std::vector<int>& queries,
    const std::vector<std::string>& expected) {
    assert(queries.size() == expected.size());
    BSTSearcher bst;
    QuickSortSearcher quickSort;
    bst.build(books);
    quickSort.build(books);

    for (std::size_t i = 0; i < queries.size(); ++i) {
        assert(bst.search(queries[i]) == expected[i]);
        assert(quickSort.search(queries[i]) == expected[i]);
    }
}

void testEmptySingleAndRepeatedQueries() {
    const std::vector<Book> empty;
    const std::vector<Book> single{{42, "Only book"}};
    checkBoth(empty, {0, 0, -1}, {"Not found", "Not found", "Not found"});
    checkBoth(single, {41, 42, 42, 43},
              {"Not found", "Only book", "Only book", "Not found"});
}

void testExampleAndIDBoundaries() {
    checkBoth(
        {{12, "Math"}, {5, "Physics"}, {9, "English"}},
        {5, 8, 5},
        {"Physics", "Not found", "Physics"});

    checkBoth(
        {{std::numeric_limits<int>::max(), "Maximum"},
         {-12, "Negative"},
         {0, ""},
         {std::numeric_limits<int>::min(), "Minimum"}},
        {std::numeric_limits<int>::min(), -13, -12, -1, 0, 1,
         std::numeric_limits<int>::max()},
        {"Minimum", "Not found", "Negative", "Not found", "",
         "Not found", "Maximum"});
}

void testTitleSearch() {
    const std::vector<Book> books{
        {12, "Shared title"},
        {5, "Physics"},
        {-3, "Shared title"},
        {0, ""}};
    BSTSearcher bst;
    QuickSortSearcher quickSort;
    bst.build(books);
    quickSort.build(books);

    const Book* bstMatch = bst.findByTitle("Shared title");
    const Book* quickSortMatch = quickSort.findByTitle("Shared title");
    assert(bstMatch != nullptr && bstMatch->id == -3);
    assert(quickSortMatch != nullptr && quickSortMatch->id == -3);
    assert(bst.findByTitle("SHARED TITLE")->id == -3);
    assert(quickSort.findByTitle("SHARED TITLE")->id == -3);

    assert(bst.findByTitle("Physics")->id == 5);
    assert(quickSort.findByTitle("Physics")->id == 5);
    assert(bst.findByTitle("") != nullptr && bst.findByTitle("")->id == 0);
    assert(quickSort.findByTitle("") != nullptr && quickSort.findByTitle("")->id == 0);
    assert(bst.findByTitle("Missing") == nullptr);
    assert(quickSort.findByTitle("Missing") == nullptr);
}

void testAlphabeticalTitleOrderingAndIdLookup() {
    const std::vector<Book> books{
        {50, "Math"},
        {20, "Physics"},
        {70, "English"},
        {10, "Computer Science"},
        {30, "World History"},
        {60, "Biology"},
        {40, "ENGLISH"},
        {50, "Duplicate ID"}};
    BSTSearcher bst;
    QuickSortSearcher quickSort;
    bst.build(books);
    quickSort.build(books);

    for (const Searcher* searcher : {
             static_cast<const Searcher*>(&bst),
             static_cast<const Searcher*>(&quickSort)}) {
        assert(searcher->findByTitle("math")->id == 50);
        assert(searcher->findByTitle("PHYSICS")->id == 20);
        assert(searcher->findByTitle("english")->id == 40);
        assert(searcher->findByTitle("missing") == nullptr);
        assert(searcher->findById(50)->title == "Math");
    }
}

void testQuickSortCutoffAndOrder() {
    for (int count : {2, 15, 16, 17, 40}) {
        std::vector<Book> descending;
        std::vector<int> queries;
        std::vector<std::string> expected;
        for (int id = count - 1; id >= 0; --id) {
            descending.push_back({id, "Book_" + std::to_string(id)});
        }
        for (int id = -1; id <= count; ++id) {
            queries.push_back(id);
            expected.push_back(
                id >= 0 && id < count ? "Book_" + std::to_string(id) : "Not found");
        }
        checkBoth(descending, queries, expected);

        std::vector<Book> ascending(descending.rbegin(), descending.rend());
        checkBoth(ascending, queries, expected);
    }
}

void testLongSortedBST() {
    std::vector<Book> sorted;
    for (int id = 0; id < 2000; ++id) {
        sorted.push_back({id, "Book_" + std::to_string(id)});
    }
    checkBoth(sorted, {0, 999, 1999, 2000}, {
        "Book_0", "Book_999", "Book_1999", "Not found"});
}

void testShuffledCatalogue() {
    std::vector<int> ids;
    for (int id = -250; id < 250; ++id) {
        ids.push_back(id);
    }
    std::mt19937 generator(12345);
    std::shuffle(ids.begin(), ids.end(), generator);

    std::vector<Book> books;
    for (int id : ids) {
        books.push_back({id, "Book_" + std::to_string(id)});
    }

    BSTSearcher bst;
    QuickSortSearcher quickSort;
    bst.build(books);
    quickSort.build(books);
    for (int id = -250; id < 250; ++id) {
        const std::string expected = "Book_" + std::to_string(id);
        assert(bst.search(id) == expected);
        assert(quickSort.search(id) == expected);
    }
    assert(bst.search(250) == "Not found");
    assert(quickSort.search(250) == "Not found");
}

}  // namespace

int main() {
    testEmptySingleAndRepeatedQueries();
    testExampleAndIDBoundaries();
    testTitleSearch();
    testAlphabeticalTitleOrderingAndIdLookup();
    testQuickSortCutoffAndOrder();
    testLongSortedBST();
    testShuffledCatalogue();
    return 0;
}

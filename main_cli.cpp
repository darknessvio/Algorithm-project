#include "BookSearch.h"

#include <charconv>
#include <chrono>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <memory>
#include <string>
#include <string_view>
#include <vector>

namespace {

std::string_view trim(std::string_view text) {
    while (!text.empty() &&
           (text.front() == ' ' || text.front() == '\t' || text.front() == '\r')) {
        text.remove_prefix(1);
    }
    while (!text.empty() &&
           (text.back() == ' ' || text.back() == '\t' || text.back() == '\r')) {
        text.remove_suffix(1);
    }
    return text;
}

bool parseInteger(std::string_view text, int& value) {
    if (text.empty()) {
        return false;
    }
    const auto parsed = std::from_chars(text.data(), text.data() + text.size(), value);
    return parsed.ec == std::errc{} && parsed.ptr == text.data() + text.size();
}

const Book* findMatch(const Searcher& searcher, std::string_view query) {
    int id = 0;
    if (parseInteger(query, id)) {
        return searcher.findById(id);
    }

    if (const Book* match = searcher.findByTitle(std::string(query))) {
        return match;
    }

    const std::size_t separator = query.find_last_of(" \t");
    if (separator == std::string_view::npos) {
        return nullptr;
    }

    const std::string_view title = trim(query.substr(0, separator));
    const std::string_view idText = trim(query.substr(separator + 1));
    if (title.empty() || !parseInteger(idText, id)) {
        return nullptr;
    }

    if (const Book* match = searcher.findByTitle(std::string(title))) {
        return match;
    }
    return searcher.findById(id);
}

bool loadBooks(const std::string& path, std::vector<Book>& books) {
    std::ifstream input(path);
    if (!input) {
        std::cerr << "Could not open catalogue: " << path << '\n';
        return false;
    }

    std::string line;
    std::size_t lineNumber = 0;
    while (std::getline(input, line)) {
        ++lineNumber;
        if (lineNumber == 1 && line.size() >= 3 &&
            static_cast<unsigned char>(line[0]) == 0xEF &&
            static_cast<unsigned char>(line[1]) == 0xBB &&
            static_cast<unsigned char>(line[2]) == 0xBF) {
            line.erase(0, 3);
        }

        const std::string_view record = trim(line);
        if (record.empty()) {
            continue;
        }
        const std::size_t comma = record.find(',');
        if (comma == std::string_view::npos) {
            continue;
        }

        const std::string_view idText = trim(record.substr(0, comma));
        int id = 0;
        const auto parsed =
            std::from_chars(idText.data(), idText.data() + idText.size(), id);
        if (idText.empty() || parsed.ec != std::errc{} ||
            parsed.ptr != idText.data() + idText.size()) {
            continue;
        }

        const std::string_view title = trim(record.substr(comma + 1));
        books.push_back({id, std::string(title)});
    }

    if (input.bad()) {
        std::cerr << "Error while reading catalogue: " << path << '\n';
        return false;
    }
    return true;
}

}  // namespace

int main() {
    std::string path;
    std::cout << "Catalogue CSV path: ";
    if (!std::getline(std::cin, path)) {
        return 0;
    }

    std::vector<Book> books;
    if (!loadBooks(path, books)) {
        return 1;
    }

    std::unique_ptr<Searcher> searcher;
    std::string algorithm;
    while (!searcher) {
        std::cout << "Choose algorithm (1 = BST, 2 = QuickSort): ";
        if (!std::getline(std::cin, algorithm)) {
            return 0;
        }
        if (algorithm == "BST" || algorithm == "1") {
            searcher = std::make_unique<BSTSearcher>();
        } else if (algorithm == "QuickSort" || algorithm == "2") {
            searcher = std::make_unique<QuickSortSearcher>();
        } else {
            std::cout << "Enter BST or QuickSort (1 or 2).\n";
        }
    }

    using Clock = std::chrono::steady_clock;
    const auto buildStart = Clock::now();
    searcher->build(books);
    const auto buildEnd = Clock::now();
    const double buildMs =
        std::chrono::duration<double, std::milli>(buildEnd - buildStart).count();

    std::cout << "Loaded " << books.size() << " books using "
              << searcher->name() << ".\n"
              << std::fixed << std::setprecision(6)
              << "Preprocessing time: " << buildMs << " ms\n"
              << "Enter an ID, title, or title followed by an ID; enter q to finish.\n";

    double queryMs = 0.0;
    std::string query;
    while (std::cout << "> " && std::getline(std::cin, query)) {
        const std::string_view queryText = trim(query);
        if (queryText == "q" || queryText == "Q") {
            break;
        }

        const auto queryStart = Clock::now();
        const Book* match = findMatch(*searcher, queryText);
        const auto queryEnd = Clock::now();
        const double thisQueryMs =
            std::chrono::duration<double, std::milli>(queryEnd - queryStart).count();
        queryMs += thisQueryMs;

        if (match == nullptr) {
            std::cout << "Not found\n";
        } else {
            std::cout << "ID: " << match->id << ", Title: " << match->title << '\n';
        }
        std::cout << "Query time: " << thisQueryMs << " ms\n";
    }

    std::cout << "Total query time: " << queryMs << " ms\n"
              << "Total time (preprocessing + queries): "
              << buildMs + queryMs << " ms\n";
    return 0;
}

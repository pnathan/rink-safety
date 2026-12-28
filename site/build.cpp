#include <array>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_set>
#include <utility>

namespace fs = std::filesystem;

std::string read(const fs::path& path) {
    std::ifstream input(path, std::ios::binary);
    if (!input) throw std::runtime_error("Cannot read " + path.string());
    std::ostringstream contents;
    contents << input.rdbuf();
    if (input.bad()) throw std::runtime_error("Failed reading " + path.string());
    return contents.str();
}

void insert_value(std::string& page, std::string_view marker, std::string_view value) {
    const auto position = page.find(marker);
    if (position == std::string::npos) {
        throw std::runtime_error("Missing template marker " + std::string(marker));
    }
    page.replace(position, marker.size(), value);
}

// Keep data inside its script element, even if a value contains an HTML tag.
std::string script_json(std::string json) {
    for (auto pos = json.find('<'); pos != std::string::npos; pos = json.find('<', pos + 6)) {
        json.replace(pos, 1, "\\u003c");
    }
    return json;
}

std::string json_string(std::string_view text) {
    constexpr std::string_view hex = "0123456789abcdef";
    std::string result = "\"";
    for (unsigned char character : text) {
        if (character == '"' || character == '\\') result += '\\';
        if (character < 32 || character == '<') {
            result += "\\u00";
            result += hex[character >> 4];
            result += hex[character & 15];
        } else {
            result += static_cast<char>(character);
        }
    }
    return result + '"';
}

using Keys = std::unordered_set<std::string>;

Keys row_keys(std::istream& table, char separator, std::string_view name) {
    Keys keys;
    for (std::string line; std::getline(table, line);) {
        const auto end = line.find(separator);
        if (end == 0 || end == std::string::npos || !keys.insert(line.substr(0, end)).second) {
            throw std::runtime_error("Invalid or duplicate record key in " + std::string(name));
        }
    }
    return keys;
}

std::string screen_page() {
    const auto results = read("cervical/comparison.csv");
    std::istringstream summary(results);
    std::istringstream inputs(read("cervical/screen.tsv"));
    std::string header;
    std::getline(summary, header);
    const auto keys = row_keys(summary, ',', "comparison.csv");
    if (!header.starts_with("key,") || keys.empty() || keys != row_keys(inputs, '\t', "screen.tsv")) {
        throw std::runtime_error("Screen results do not match the pinned simulation inputs");
    }

    auto page = read("cervical/screen-template.html");
    insert_value(page, "/*INVENTORY*/", script_json(read("cervical/inventory.json")));
    insert_value(page, "/*SUMMARY*/", json_string(results));
    return page;
}

void publish(const fs::path& directory, std::string_view name, std::string page) {
    constexpr std::string_view navigation = R"HTML(
<div role="navigation" aria-label="Research pages" style="padding:1rem;text-align:center">
<a href="index.html">Impact simulator</a> · <a href="archive.html">Earlier atlas</a> ·
<a href="Comparison.html">Descent validation</a> · <a href="Cervical.html">Cervical model</a>
</div>
)HTML";
    if (name != "index.html") {
        auto closing = page.rfind("</body>");
        if (closing == std::string::npos) closing = page.rfind("</html>");
        page.insert(closing == std::string::npos ? page.size() : closing, navigation);
    }
    const auto path = directory / name;
    std::ofstream output(path, std::ios::binary);
    output << page;
    output.close();
    if (!output) throw std::runtime_error("Cannot write " + path.string());
}

int main(int argc, char** argv) try {
    if (argc != 2) throw std::runtime_error("Usage: site-build OUTPUT_DIRECTORY (from repository root)");
    auto atlas = read("atlas/index.html");
    insert_value(atlas, "/*DATA*/", script_json(read("atlas/published.json")));
    insert_value(atlas, "/*SCRIPT*/", read("atlas/app.js"));
    auto screen = screen_page();

    const fs::path directory = argv[1];
    fs::create_directories(directory);
    auto current = read("atlas/site.html");
    std::string data = "{inventory:" + script_json(read("cervical/inventory.json"))
                     + ",supplement:" + json_string(read("cervical/supplement.tsv"));
    constexpr std::array tables{
        "rotation-summary", "records", "bench-audit", "angular-check",
        "rotation-fixed", "rotation-slip", "comparison"
    };
    for (const std::string_view table : tables) {
        const auto name = std::string(table) + ".csv";
        const auto source = fs::path("cervical") / name;
        fs::copy_file(source, directory / name, fs::copy_options::overwrite_existing);
        if (table == "rotation-summary" || table == "bench-audit" ||
            table == "angular-check" || table == "comparison") {
            data += "," + json_string(table) + ":" + json_string(read(source));
        }
    }
    data += "}";
    insert_value(current, "/*STYLE*/", read("atlas/site.css"));
    insert_value(current, "/*DATA*/", data);
    insert_value(current, "/*APP*/", read("atlas/site.js"));
    insert_value(current, "/*SIMULATION*/", read("atlas/simulation.js"));
    publish(directory, "index.html", std::move(current));
    publish(directory, "archive.html", std::move(atlas));
    publish(directory, "Screen.html", std::move(screen));

    constexpr std::array sources{
        "human/Human.html", "human/Model.html",
        "cervical/Cervical.html", "cervical/Cervical-model.html", "cervical/Comparison.html",
        "cervical/handoff.html",
        "site/reports/bare.html", "site/reports/surfaces.html", "site/reports/fall.html",
        "site/reports/review.html"
    };
    for (const fs::path source : sources) {
        publish(directory, source.filename().string(), read(source));
    }
} catch (const std::exception& error) {
    std::cerr << error.what() << '\n';
    return 1;
}

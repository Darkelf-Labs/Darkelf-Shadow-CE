// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only
#include "../darkelf-native/abi/darkelf_abi.h"
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
static std::string target(const std::string& text) {
    const std::string base = "search";
    auto t = reinterpret_cast<const uint8_t*>(text.data());
    auto b = reinterpret_cast<const uint8_t*>(base.data());
    auto n = darkelf_navigation_target(t, text.size(), b, base.size(), nullptr, 0);
    assert(n >= 0);
    std::vector<uint8_t> out(static_cast<size_t>(n));
    assert(darkelf_navigation_target(t, text.size(), b, base.size(), out.data(), out.size()) == n);
    return std::string(out.begin(), out.end());
}
int main() {
    assert(darkelf_abi_version() == 1);
    assert(darkelf_tab_cycle(3, 2, 1) == 0);
    assert(darkelf_tab_cycle(3, 0, 0) == 2);
    assert(darkelf_tab_cycle(1, 0, 1) == -1);
    assert(darkelf_tab_cycle(3, 0, 2) == -1);
    assert(darkelf_tab_close(3, 1, -1) == 1);
    assert(darkelf_tab_close(3, 1, 3) == -1);
    assert(target("example.com/a") == "https://example.com/a");
    assert(target("https://example.com") == "https://example.com");
    assert(target("a+b \xc3\xa9") == "search?q=a%2Bb+%C3%A9");
    assert(target("localhost:8080") == "https://localhost:8080");
    assert(darkelf_navigation_target(nullptr, 0, nullptr, 0, nullptr, 0) == -1);
    assert(darkelf_navigation_target(nullptr, 1, nullptr, 0, nullptr, 0) == -2);
    const uint8_t bad[] = {0xff};
    assert(darkelf_navigation_target(bad, 1, nullptr, 0, nullptr, 0) == -2);
    int64_t percent = -1;
    assert(darkelf_download_percent(25, 100, &percent) == 1 && percent == 25);
    assert(darkelf_download_percent(25, 0, &percent) == 0);
    assert(darkelf_download_percent(25, 100, nullptr) == -2);
    const std::string url = "https://example.com";
    auto u = reinterpret_cast<const uint8_t*>(url.data());
    assert(darkelf_bookmark_can_add(u, url.size(), nullptr, 0) == 1);
    assert(darkelf_bookmark_can_add(u, url.size(), u, url.size()) == 0);
    assert(darkelf_bookmark_can_add(nullptr, 0, nullptr, 0) == 0);
    assert(darkelf_bookmark_can_add(bad, 1, nullptr, 0) == -2);
    uint8_t action[32] = {};
    assert(darkelf_shortcut_match(84, 0x04000000, nullptr, 0, 0, action, sizeof(action)) == 7);
    assert(std::string(reinterpret_cast<char*>(action), 7) == "new_tab");
    assert(darkelf_shortcut_match(84, 0x0c000000, nullptr, 0, 0, nullptr, 0) == 0);
    assert(darkelf_shortcut_match(0x01000000, 0, nullptr, 0, 1, nullptr, 0) == 10);
    assert(darkelf_shortcut_match(84, 0, bad, 1, 0, nullptr, 0) == -2);
    std::cout << "Direct C++/Rust ABI smoke passed\n";
}

// Copyright Darkelf Shadow CE contributors.
// SPDX-License-Identifier: LGPL-3.0-only
#pragma once
#include <stdint.h>
#include <stddef.h>
#ifdef __cplusplus
extern "C" {
#endif
uint32_t darkelf_abi_version(void);
int32_t darkelf_tab_cycle(int32_t count, int32_t current, uint8_t forward);
int32_t darkelf_tab_close(int32_t count, int32_t current, int32_t requested);
/* UTF-8, no NUL terminator. Query with NULL/0; negative values are errors. */
intptr_t darkelf_navigation_target(const uint8_t *text, size_t text_len,
    const uint8_t *base, size_t base_len, uint8_t *output, size_t capacity);
/* 1 = written, 0 = unknown total, -2 = invalid output. */
int32_t darkelf_download_percent(int64_t received, int64_t total, int64_t *output);
/* Existing URLs are NUL-separated UTF-8. 1 = eligible, 0 = rejected. */
int32_t darkelf_bookmark_can_add(const uint8_t *url, size_t url_len,
    const uint8_t *existing, size_t existing_len);
/* ASCII action name, no terminator; zero = no match. Query with NULL/0. */
intptr_t darkelf_shortcut_match(uint32_t key, uint32_t modifiers,
    const uint8_t *text, size_t text_len, uint8_t address_focused,
    uint8_t *output, size_t capacity);
#ifdef __cplusplus
}
#endif

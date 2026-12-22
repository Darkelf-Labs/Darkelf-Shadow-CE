# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from darkelf_native import core_subscription_urls, subscription_max_bytes

special = "https://filters.adtidy.org/extension/chromium/filters/3.txt"
for url in [*core_subscription_urls(), "", special + "?x=1", special.upper(), special + "/"]:
    expected = (32 if url == special else 16) * 1024 * 1024
    if subscription_max_bytes(url) != expected:
        raise RuntimeError(f"Download cap mismatch: {url}")
print("Download cap parity passed")

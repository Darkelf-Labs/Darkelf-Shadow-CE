# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

from darkelf_native import core_subscription_urls, subscription_refresh_hours

for url in [*core_subscription_urls(), "", "fanboy", "Fanboy", "uBlockOrigin/uAssets/fanboy"]:
    expected = 6 if "uBlockOrigin/uAssets/" in url else 24 if "fanboy" in url else 12
    if subscription_refresh_hours(url) != expected:
        raise RuntimeError(f"Refresh policy mismatch: {url}")
print("Refresh policy parity passed")

# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import os
import tempfile
import time
from pathlib import Path

from darkelf_native import (
    core_subscription_urls,
    subscription_cache_name,
    subscription_cache_needs_refresh,
    subscription_refresh_count,
    subscription_refresh_hours,
    cache_needs_refresh,
)

core = core_subscription_urls()
urls = core + [core[0], "https://example.org/fanboy", "https://example.org/uBlockOrigin/uAssets/x"]
with tempfile.TemporaryDirectory() as directory:
    for age in (None, 0, 7 * 3600, 13 * 3600, 25 * 3600, -3600):
        expected = 0
        for url in dict.fromkeys(urls):
            path = Path(directory) / subscription_cache_name(url)
            if age is not None:
                path.touch()
                stamp = time.time() - age
                os.utime(path, (stamp, stamp))
            seconds = subscription_refresh_hours(url) * 3600 if url in core else 86400
            want = cache_needs_refresh(str(path), seconds)
            if subscription_cache_needs_refresh(str(path), url) != want:
                raise RuntimeError(f"Refresh mismatch: {url}, {age}")
            expected += int(want)
        if subscription_refresh_count(directory, urls) != expected:
            raise RuntimeError(f"Refresh count mismatch: {age}")
    if subscription_cache_needs_refresh(str(path)) != cache_needs_refresh(str(path), 86400):
        raise RuntimeError("Default refresh mismatch")
print("Refresh count parity passed")

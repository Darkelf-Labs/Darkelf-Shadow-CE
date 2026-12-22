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
    subscription_max_bytes,
    subscription_plan_metadata,
)

with tempfile.TemporaryDirectory() as directory:
    for url in [*core_subscription_urls(), "https://example.org/fanboy", ""]:
        path = Path(directory) / subscription_cache_name(url)
        for age in (None, 0, 7 * 3600, 13 * 3600, 25 * 3600, -3600):
            if age is not None:
                path.touch()
                stamp = time.time() - age
                os.utime(path, (stamp, stamp))
            expected = (str(path), subscription_cache_needs_refresh(str(path), url), subscription_max_bytes(url))
            actual = subscription_plan_metadata(directory, url)
            if actual != expected:
                raise RuntimeError(f"Plan mismatch: {url}, {age}: {actual!r} != {expected!r}")
print("Subscription plan metadata parity passed")

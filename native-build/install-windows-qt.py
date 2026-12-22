# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit


def validate_https(url):
    parsed = urlsplit(url)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username is not None
        or parsed.password is not None
        or parsed.port not in (None, 443)
    ):
        raise RuntimeError("Unsafe Qt download URL")


class HTTPSOnlyRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        validate_https(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


opener = urllib.request.build_opener(HTTPSOnlyRedirect())


def open_https(url):
    validate_https(url)
    return opener.open(url, timeout=60)


BASE = (
    "https://download.qt.io/online/qtsdkrepository/"
    "windows_x86/desktop/qt6_6121/"
    "qt6_6121_msvc2022_64/"
    "qt.qt6.6121.win64_msvc2022_64/"
)

VERSION = "6.12.1-0-202611180427"

DEST = Path(os.environ["RUNNER_TEMP"]) / "qt"
DEST.mkdir(parents=True, exist_ok=True)

SEVENZIP = Path(r"C:\Program Files\7-Zip\7z.exe")

if not SEVENZIP.is_file():
    raise RuntimeError("7-Zip executable not found")

with tempfile.TemporaryDirectory() as temp:
    for module in ("qtbase", "qtsvg"):
        archive = f"{VERSION}{module}-Windows-Windows_11_24H2-MSVC2022-Windows-Windows_11_24H2-X86_64.7z"

        url = BASE + archive
        local = Path(temp) / archive

        print(f"Downloading {module}", flush=True)

        with open_https(url + ".sha256") as response:
            checksum = response.read().decode().strip()

        expected = checksum.split()[0].lower()

        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise RuntimeError("Invalid SHA-256 checksum")

        with open_https(url) as response, local.open("wb") as output:
            shutil.copyfileobj(response, output)

        with local.open("rb") as f:
            actual = hashlib.file_digest(f, "sha256").hexdigest()

        if actual != expected:
            raise RuntimeError(f"Checksum mismatch: {module}")

        print(f"PASS: {module} SHA-256 verified", flush=True)

        subprocess.run(
            [str(SEVENZIP), "x", str(local), f"-o{DEST}", "-y"],
            check=True,
        )

configs = list(DEST.rglob("Qt6Config.cmake"))

if len(configs) != 1:
    raise RuntimeError(f"Unexpected Qt SDK layout: {configs}")

sdk = configs[0].parents[3]

print(f"Qt6Config.cmake: {configs[0]}")
print(f"Resolved SDK root: {sdk}")

for component in ("Core", "Gui", "Widgets", "Svg"):
    config = sdk / "lib" / "cmake" / f"Qt6{component}" / f"Qt6{component}Config.cmake"

    if not config.is_file():
        raise RuntimeError(f"Missing Qt component: {component}")

    print(f"PASS: Qt6{component}")

print(f"PASS: Windows Qt 6.12.1 SDK installed at {sdk}")

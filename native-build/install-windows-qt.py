import hashlib
import os
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path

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
        archive = (
            f"{VERSION}{module}-Windows-Windows_11_24H2-"
            "MSVC2022-Windows-Windows_11_24H2-X86_64.7z"
        )

        url = BASE + archive
        local = Path(temp) / archive

        print(f"Downloading {module}", flush=True)

        with urllib.request.urlopen(
            url + ".sha256", timeout=60
        ) as response:
            checksum = response.read().decode().strip()

        expected = checksum.split()[0].lower()

        if not re.fullmatch(r"[0-9a-f]{64}", expected):
            raise RuntimeError("Invalid SHA-256 checksum")

        urllib.request.urlretrieve(url, local)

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
    config = (
        sdk / "lib" / "cmake" / f"Qt6{component}"
        / f"Qt6{component}Config.cmake"
    )

    if not config.is_file():
        raise RuntimeError(f"Missing Qt component: {component}")

    print(f"PASS: Qt6{component}")

print(f"PASS: Windows Qt 6.12.1 SDK installed at {sdk}")

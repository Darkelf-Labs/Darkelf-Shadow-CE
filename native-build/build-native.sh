#!/bin/bash
# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

set -euo pipefail
cd "$(dirname "$0")/.."

SDK="${QT_SDK:-$HOME/Desktop/darkelf-qt612-build/qt-6.12/6.12.1/macos}"

[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]]

python3 - "$SDK" <<'PY'
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sdk = Path(sys.argv[1])

output = Path(os.environ.get(
    "DARKELF_BRIDGE_OUT",
    "shadow/_native/libdarkelf_qt_bridge.dylib",
)).resolve()

output.parent.mkdir(parents=True, exist_ok=True)

def flags(name):
    return shlex.split(os.environ.get(name, ""))

def run(command):
    command = [str(arg) for arg in command]
    print("+", shlex.join(command), flush=True)
    subprocess.run(command, check=True)

compiler = shlex.split(
    os.environ.get("CXX") or "xcrun clang++"
)

cppflags = flags("CPPFLAGS")
cxxflags = flags("CXXFLAGS")
objcxxflags = flags("OBJCXXFLAGS")
ldflags = flags("LDFLAGS")

# Opt-in only for source-tree testing against an existing PySide6 runtime.
# Do not embed a machine-specific runtime path in a distribution build.
runtime_lib = os.environ.get("DARKELF_QT_RUNTIME_LIB")
if runtime_lib:
    runtime = Path(runtime_lib).resolve(strict=True)
    for framework in ("QtCore", "QtGui", "QtWidgets", "QtSvg"):
        if not (runtime / f"{framework}.framework/Versions/A/{framework}").is_file():
            raise SystemExit(f"Missing runtime framework: {framework}")
    ldflags += ["-Wl,-headerpad_max_install_names", "-Xlinker", "-rpath", "-Xlinker", str(runtime)]

common = [
    "-std=c++17",
    "-O2",
    "-arch", "arm64",
    "-mmacosx-version-min=14.4",
    "-F" + str(sdk / "lib"),
]

frameworks = [
    "-framework", "QtSvg",
    "-framework", "QtWidgets",
    "-framework", "QtGui",
    "-framework", "QtCore",
    "-framework", "AppKit",
    "-framework", "QuartzCore",
]

sources = (
    sorted(Path("darkelf-native/cpp").glob("qt_*_bridge.cpp"))
    + sorted(Path("darkelf-native/cpp").glob("qt_*_bridge.mm"))
)

if not sources:
    raise SystemExit("Native bridge sources not found")

debug_requested = any(
    arg.startswith("-g") and arg != "-g0"
    for arg in cppflags + cxxflags + objcxxflags + ldflags
)

with tempfile.TemporaryDirectory(
    prefix="darkelf-native-",
    dir=output.parent,
) as directory:
    work = Path(directory)
    objects = []

    for index, source in enumerate(sources):
        obj = work / f"{index}.o"
        extra = objcxxflags if source.suffix == ".mm" else []
        run(
            compiler + common + cppflags + cxxflags + extra
            + ["-c", source, "-o", obj]
        )
        objects.append(obj)

    binary = work / output.name

    run(
        compiler + common + cxxflags
        + ["-dynamiclib"]
        + frameworks
        + ["-install_name", "@rpath/libdarkelf_qt_bridge.dylib"]
        + objects + ldflags
        + ["-o", binary]
    )

    run(["lipo", "-verify_arch", "arm64", binary])

    dependencies = subprocess.check_output(
        ["otool", "-L", str(binary)], text=True
    )
    print(dependencies)

    for line in dependencies.splitlines()[1:]:
        if line.strip().startswith(
            ("/Users/", "/opt/homebrew/", "/usr/local/")
        ):
            raise SystemExit(
                f"External runtime dependency: {line}"
            )

    if debug_requested:
        dsym = work / (output.name + ".dSYM")
        run(["xcrun", "dsymutil", binary, "-o", dsym])

        destination = Path(str(output) + ".dSYM")

        if destination.is_symlink():
            raise SystemExit("Unsafe dSYM destination")

        if destination.exists():
            shutil.rmtree(destination)

        shutil.move(str(dsym), str(destination))
        print("Debug symbols preserved:", destination)

    os.replace(binary, output)

print("Native bridge created:", output)
PY

#!/bin/bash
# Copyright Darkelf Shadow CE contributors.
# SPDX-License-Identifier: LGPL-3.0-only

set -euo pipefail

cd "$SRC/darkelf-shadow"

export CARGO_TARGET_DIR="$WORK/darkelf-fuzz-target"

cargo fuzz build \
  --fuzz-dir ./fuzz \
  --target x86_64-unknown-linux-gnu \
  host_suffixes

cp "$CARGO_TARGET_DIR/x86_64-unknown-linux-gnu/release/host_suffixes" "$OUT/"

#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="$ROOT/out"
mkdir -p "$OUT"
SDK="$(xcrun --sdk iphoneos --show-sdk-path)"
xcrun --sdk iphoneos clang \
  -arch arm64 -isysroot "$SDK" -miphoneos-version-min=15.0 \
  -dynamiclib -fobjc-arc -Wall -Wextra -Werror -fvisibility=hidden \
  -framework Foundation \
  -install_name @rpath/RuslanGramProbe.dylib \
  "$ROOT/src/Probe.m" -o "$OUT/RuslanGramProbe.dylib"
test -s "$OUT/RuslanGramProbe.dylib"
test "$(xcrun lipo -archs "$OUT/RuslanGramProbe.dylib")" = arm64
xcrun nm -gU "$OUT/RuslanGramProbe.dylib" | grep -q ' _RuslanGramProbeVersion$'
xcrun vtool -show-build "$OUT/RuslanGramProbe.dylib"
xcrun otool -L "$OUT/RuslanGramProbe.dylib"
echo "Verified arm64 probe: $OUT/RuslanGramProbe.dylib"

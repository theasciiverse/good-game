#!/bin/sh
# Builds Good Game for the Asciiverse catalog, runs its unit tests where they
# can run, and lays out the archive in out/: gg (gg.exe), notes and license.
#   Linux:   docker run --rm -v "$PWD":/src -w /src alpine:3.22 sh asciiverse/build.sh
#            (fully static)
#   macOS:   sh asciiverse/build.sh
#   Windows: sh asciiverse/build.sh x86_64-w64-mingw32    (or aarch64-, from
#            Linux: MinGW-w64 or llvm-mingw)
set -eu
cross=${1:-}
exe=
cc=cc
flags="-std=c99 -Wall -Wextra -Wpedantic -Werror -O2 -Iinclude"
link=-lm
if [ -n "$cross" ]; then
  exe=.exe
  cc=$cross-gcc
  link="-static -s"
else
  flags="$flags -D_POSIX_C_SOURCE=200809L"
  if [ -f /etc/alpine-release ]; then
    apk add --no-cache build-base >/dev/null
    link="-static -s -lm"
  fi
fi
rm -rf out
mkdir -p out build
if [ -z "$cross" ]; then
  core=$(ls src/*.c | grep -v src/main.c)
  $cc $flags -o build/test_gg $core tests/test_gg.c $link
  build/test_gg
fi
$cc $flags -o "out/gg$exe" src/*.c $link
[ "$(uname)" != Darwin ] || strip out/gg
cp README.md PATCHES.md LICENSE out/

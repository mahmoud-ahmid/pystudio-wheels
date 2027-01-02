#!/usr/bin/env bash
set -euo pipefail
# Usage: NDK=/path/to/ndk PREFIX=/path/to/sysroot bash recipes/zlib.sh

ZLIB_VER="${ZLIB_VER:-1.3.1}"
ANDROID_API="${ANDROID_API:-26}"
: "${NDK:?Set NDK path}"
: "${PREFIX:?Set PREFIX install path}"

BIN="$NDK/toolchains/llvm/prebuilt/linux-x86_64/bin"
export CC="$BIN/aarch64-linux-android${ANDROID_API}-clang"
export AR="$BIN/llvm-ar"
export RANLIB="$BIN/llvm-ranlib"
export CFLAGS="-fPIC -O2"
export LDFLAGS="-Wl,-z,max-page-size=16384"

mkdir -p work_recipes
cd work_recipes
curl -sL "https://zlib.net/zlib-${ZLIB_VER}.tar.gz" | tar -xz
cd "zlib-${ZLIB_VER}"
./configure --prefix="$PREFIX" --static
make -j"$(nproc)"
make install
echo "zlib ${ZLIB_VER} installed -> $PREFIX"

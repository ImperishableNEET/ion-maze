#!/usr/bin/env bash
set -eu
core="$1"
export GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=safe.directory GIT_CONFIG_VALUE_0="$core"
make -C "$core/libretro" -j6 platform=emscripten CC="emcc -sUSE_ZLIB=1" AR=emar
archive=$(mktemp -d)
trap 'rm -rf -- "$archive"' EXIT
cp "$core/libretro/geolith_libretro_emscripten.bc" "$archive/geolith.a"
emcc -O2 -flto -I"$core/deps/libretro-common/include" web/frontend.c \
  "$archive/geolith.a" -sUSE_ZLIB=1 \
  -sMODULARIZE=1 -sEXPORT_NAME=createGeolith -sEXPORTED_RUNTIME_METHODS=FS,HEAPU8 \
  -sALLOW_MEMORY_GROWTH=1 -sINITIAL_MEMORY=536870912 -o web/geolith.js

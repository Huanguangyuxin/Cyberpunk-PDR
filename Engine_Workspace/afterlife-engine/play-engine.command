#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="$HOME/.local/share/forgeax-toolchain/engine-0.4.18-bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
print '第一人称自由行走入口 http://127.0.0.1:64862/'
exec node scripts/forgeax-native.mjs project preview --dist dist --port 64862 --json

#!/bin/zsh
set -eu
cd "${0:A:h}"
export PATH="$HOME/.local/share/forgeax-toolchain/engine-0.4.18-bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
print '吧台正面验收机位 http://127.0.0.1:64857/?view=bar-wall-sign'
exec node scripts/forgeax-native.mjs project preview --dist dist --port 64857 --json

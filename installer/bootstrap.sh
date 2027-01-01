#!/bin/sh
set -eu
cd "$(dirname "$0")"
case "@PLATFORM@:$(uname -s):$(uname -m)" in
  linux:Linux:x86_64|macos:Darwin:arm64) ;;
  *) echo "Wrong package for this OS or CPU / 系统或架构不匹配"; exit 1 ;;
esac
tmp=$(mktemp -d "$PWD/.setup.XXXXXXXX")
trap 'rm -rf "$tmp"' EXIT
archive=cache/@PLATFORM@.tar.gz
if command -v sha256sum >/dev/null; then
  sum=$(sha256sum "$archive")
else
  sum=$(shasum -a 256 "$archive")
fi
[ "${sum%% *}" = "@SHA@" ] || { echo "Python SHA-256 mismatch"; exit 1; }
tar -xzf "$archive" -C "$tmp"
"$tmp/python/bin/python3" -I -B -X utf8 install.py @ACTION@

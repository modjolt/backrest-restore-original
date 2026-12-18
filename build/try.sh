#!/usr/bin/env bash
# Tries a download on this system: unpacks it, checks its version, gets restic 0.20.0 (checked against its published
# SHA-256), and runs the mod's two checks against the real server. Usage: build/try.sh <folder with the downloads>
set -euo pipefail
dist=$(cd "$1" && pwd); here=$(cd "$(dirname "$0")/.." && pwd); work=$(mktemp -d)
case "$(uname -s)/$(uname -m)" in
  Linux/x86_64) f=backrest_linux_amd64; r=linux_amd64; sum=0ccd9fa7885074a24603b051e01bf9bd8b5e45d6a1791e9d9887e9e9372107f7 ;;
  Linux/aarch64) f=backrest_linux_arm64; r=linux_arm64; sum=1188daded239bccb5952a01d2ad33e77a0d3dc34f9d9fc1e7fdda618d44938ef ;;
  Darwin/x86_64) f=backrest_darwin_amd64; r=darwin_amd64; sum=21f0070ef2bc6f3da2e33c070628e3e026e5237ba5fcddb1f9e0e8cabdd809d5 ;;
  Darwin/arm64) f=backrest_darwin_arm64; r=darwin_arm64; sum=0962c515acd9fb6937a658e9d8505200f72a6a0c6a2d334c0290b8002377dfb7 ;;
  *) echo "no download for $(uname -s)/$(uname -m)"; exit 1 ;;
esac
tar -xzf "$dist/$f.tar.gz" -C "$work"
v=$("$work/backrest/backrest" --version); echo "$v"
grep -qF 'backrest version: v1.15.1-modjolt.1,' <<< "$v"
curl -fsSL -o "$work/restic.bz2" "https://github.com/restic/restic/releases/download/v0.20.0/restic_0.20.0_$r.bz2"
if command -v sha256sum > /dev/null; then got=$(sha256sum "$work/restic.bz2"); else got=$(shasum -a 256 "$work/restic.bz2"); fi
test "${got%% *}" = "$sum"
bunzip2 "$work/restic.bz2" && chmod +x "$work/restic"
export BACKREST_BIN="$work/backrest/backrest" RESTIC_BIN="$work/restic"
python3 "$here/restore-original/checks/restore.py" original
python3 "$here/restore-original/checks/restore.py" stock

#!/data/data/com.termux/files/usr/bin/bash
set -e
mkdir -p "$PREFIX/etc/apt/trusted.gpg.d" "$PREFIX/etc/apt/sources.list.d"
curl -fsSL https://prpleio.github.io/prpleai/prpleai.gpg -o "$PREFIX/etc/apt/trusted.gpg.d/prpleai.gpg"
echo "deb https://prpleio.github.io/prpleai ./" > "$PREFIX/etc/apt/sources.list.d/prpleai.list"
pkg update
echo "Done. Now run: pkg install prpleai"

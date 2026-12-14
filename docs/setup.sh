#!/data/data/com.termux/files/usr/bin/bash
set -e
curl -fsSL https://imonss.github.io/prpleai/prpleai.gpg -o "$PREFIX/etc/apt/trusted.gpg.d/prpleai.gpg"
echo "deb https://imonss.github.io/prpleai ./" > "$PREFIX/etc/apt/sources.list.d/prpleai.list"
pkg update
echo "Done. Now run: pkg install prpleai"

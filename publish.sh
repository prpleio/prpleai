#!/usr/bin/env bash
# One command: logs in to GitHub, uploads the project and publishes a signed Termux repository.
set -euo pipefail
umask 022
[ -f prpleai.py ] || { echo "Run this inside your prpleai folder."; exit 1; }

export GPG_TTY=$(tty || true)

echo "==> Installing tools"
if command -v pkg >/dev/null; then pkg install -y git gh gnupg dpkg python; fi

echo "==> Checking GitHub login"
gh auth status >/dev/null 2>&1 || gh auth login --hostname github.com --git-protocol https --web
gh auth setup-git
USER_NAME=$(gh api user -q .login)
USER_ID=$(gh api user -q .id)

[ -d .git ] || git init -q -b main
git config user.name >/dev/null || git config user.name "$USER_NAME"
git config user.email >/dev/null || git config user.email "$USER_ID+$USER_NAME@users.noreply.github.com"
sed -i "s/YOUR_USERNAME/${USER_NAME,,}/g" README.md
echo "==> Building version $(sed -n 's/^__version__ = "\(.*\)"/\1/p' prpleai.py)"
URL="https://${USER_NAME,,}.github.io/prpleai"
VERSION=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' prpleai.py)
TPREFIX=/data/data/com.termux/files/usr
KEY_ID="Prple AI repo"

# 1. signing key (created only the first time)
gpg --list-secret-keys "$KEY_ID" >/dev/null 2>&1 || gpg --pinentry-mode loopback --quick-gen-key "$KEY_ID" rsa4096 sign never

# 2. build the .deb package
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT
mkdir -p "$WORK/pkg/DEBIAN" "$WORK/pkg$TPREFIX/bin" docs
{ echo "#!$TPREFIX/bin/python3"; tail -n +2 prpleai.py; } > "$WORK/pkg$TPREFIX/bin/prpleai"
chmod 755 "$WORK/pkg" "$WORK/pkg/DEBIAN" "$WORK/pkg$TPREFIX/bin/prpleai"
cat > "$WORK/pkg/DEBIAN/control" <<CTRL
Package: prpleai
Version: $VERSION
Architecture: all
Maintainer: prple.io
Depends: python
Homepage: https://github.com/$USER_NAME/prpleai
Description: AI agent for the terminal
CTRL
rm -f docs/*.deb
DEB="prpleai_${VERSION}_all.deb"
dpkg-deb --root-owner-group -Zxz --build "$WORK/pkg" "docs/$DEB"

# 3. repository index, signed
cd docs
{ dpkg-deb -f "$DEB"
  echo "Filename: ./$DEB"
  echo "Size: $(wc -c < "$DEB" | tr -d ' ')"
  echo "SHA256: $(sha256sum "$DEB" | cut -d' ' -f1)"
  echo; } > Packages
gzip -9nkf Packages
{ echo "Origin: Prple AI"
  echo "Date: $(date -Ru)"
  echo "SHA256:"
  for f in Packages Packages.gz; do
    echo " $(sha256sum "$f" | cut -d' ' -f1) $(wc -c < "$f" | tr -d ' ') $f"
  done; } > Release
rm -f InRelease
gpg --pinentry-mode loopback --local-user "$KEY_ID" --clearsign -o InRelease Release
gpg --export "$KEY_ID" > prpleai.gpg
touch .nojekyll

# 4. one-time setup script for your users
cat > setup.sh <<SETUP
#!/data/data/com.termux/files/usr/bin/bash
set -e
mkdir -p "\$PREFIX/etc/apt/trusted.gpg.d" "\$PREFIX/etc/apt/sources.list.d"
curl -fsSL $URL/prpleai.gpg -o "\$PREFIX/etc/apt/trusted.gpg.d/prpleai.gpg"
echo "deb $URL ./" > "\$PREFIX/etc/apt/sources.list.d/prpleai.list"
pkg update
echo "Done. Now run: pkg install prpleai"
SETUP
cd ..

# 5. upload and switch on GitHub Pages
echo "==> Uploading"
git add .
git commit -qm "Release $VERSION" || true
if git remote get-url origin >/dev/null 2>&1; then
  git push -u origin HEAD
else
  gh repo create prpleai --public --source=. --push
fi
gh api "repos/$USER_NAME/prpleai/pages" >/dev/null 2>&1 ||
  gh api -X POST "repos/$USER_NAME/prpleai/pages" -f 'source[branch]=main' -f 'source[path]=/docs' >/dev/null

echo "==> Waiting for the website (up to 5 minutes)"
for _ in $(seq 30); do
  if curl -fsSL "$URL/Release" 2>/dev/null | cmp -s - docs/Release; then echo "Live!"; break; fi
  sleep 10
done
echo
echo "Share these two lines with your users:"
echo "  curl -fsSL $URL/setup.sh | bash"
echo "  pkg install prpleai"

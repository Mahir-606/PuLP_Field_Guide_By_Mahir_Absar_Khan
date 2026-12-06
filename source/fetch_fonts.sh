#!/usr/bin/env bash
# Download the open-source fonts used by the book (SIL Open Font License)
# into source/fonts/. Requires Node.js (npm). Inter should be installed on
# your system (https://rsms.me/inter/); otherwise a fallback sans font is used.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p fonts .fonttmp
cd .fonttmp
npm pack @fontsource/fraunces @fontsource/source-serif-4 @fontsource/jetbrains-mono >/dev/null
for f in *.tgz; do d="${f%.tgz}"; mkdir -p "$d"; tar xzf "$f" -C "$d"; done
cp fontsource-fraunces-*/package/files/fraunces-latin-{300,400,500,600,700,900}-normal.woff2 ../fonts/
cp fontsource-fraunces-*/package/files/fraunces-latin-{400,600}-italic.woff2 ../fonts/
cp fontsource-source-serif-4-*/package/files/source-serif-4-latin-{400,600,700}-normal.woff2 ../fonts/
cp fontsource-source-serif-4-*/package/files/source-serif-4-latin-{400,600}-italic.woff2 ../fonts/
cp fontsource-jetbrains-mono-*/package/files/jetbrains-mono-latin-{400,700}-normal.woff2 ../fonts/
cp fontsource-jetbrains-mono-*/package/files/jetbrains-mono-latin-400-italic.woff2 ../fonts/
cd .. && rm -rf .fonttmp
echo "Fonts installed in source/fonts/"

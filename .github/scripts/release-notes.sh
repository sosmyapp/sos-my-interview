#!/usr/bin/env bash
# Prints the install section of the release notes for a built installer.
# GitHub's generated list of changes is appended after it by `gh release create`.
set -euo pipefail

tag="${1:?usage: release-notes.sh <tag> <dmg>}"
dmg="${2:?usage: release-notes.sh <tag> <dmg>}"
# GitHub replaces spaces in uploaded file names with dots.
asset="$(basename "$dmg" | tr ' ' '.')"
sha256="$(shasum -a 256 "$dmg" | cut -d ' ' -f 1)"

cat <<NOTES
## Install (macOS, Apple Silicon)
1. Download \`$asset\` below, open it, and drag the app to Applications.
2. The build is not signed with an Apple developer certificate, so macOS blocks it at first. Run this once in Terminal, then open the app:
   \`\`\`bash
   xattr -cr "/Applications/SOS My Interview.app"
   \`\`\`
3. The first launch after installing or updating downloads Python and the Python packages, so it needs an internet connection and can take a few minutes. Nothing else has to be installed.

Already have the app? From version 0.9.1 on it installs new versions by itself when you accept the offer at startup (or choose **SOS My Interview → Check for Updates…**), so there is no need to download anything here. The \`.zip\` file is what the app uses for that. **Version 0.9.0 or older cannot install this update by itself**, because the project moved to a new address: install it once by hand with the steps above. Your interviews and settings are kept.

## Install (Windows, 64-bit)
1. Download \`SOS-My-Interview-Setup-${tag#v}.exe\` below and run it. It is added to this page a few minutes after the macOS files.
2. The installer is not signed, so Windows shows "Windows protected your PC": choose **More info**, then **Run anyway**.
3. The first launch downloads the Python packages, so it needs an internet connection and can take a few minutes. A newer version is installed by running its installer; your interviews and settings are kept.

## Install (Linux, 64-bit PC or 64-bit ARM)
They are added to this page a few minutes after the macOS files. Take the files for your processor: \`amd64\` / \`x86_64\` for a PC with an Intel or AMD processor, \`arm64\` for 64-bit ARM (for example Linux in a virtual machine on an Apple Silicon Mac). \`dpkg --print-architecture\` or \`uname -m\` tells which one you have.

- Debian, Ubuntu, and their relatives: download \`SOS-My-Interview-${tag#v}-amd64.deb\` (or \`-arm64.deb\`) below and install it with \`sudo apt install ./SOS-My-Interview-${tag#v}-amd64.deb\` (or the \`-arm64.deb\`). Open **SOS My Interview** from the applications menu.
- Other distributions: download \`SOS-My-Interview-${tag#v}-x86_64.AppImage\` (or \`-arm64.AppImage\`) below, make it executable (\`chmod +x\`), and run it. On Ubuntu 24.04 or later, use the \`.deb\` instead: Ubuntu may stop the AppImage at launch with a sandbox error.

The first launch downloads Python and the Python packages, as on macOS. A newer version is installed by installing its package; your interviews and settings are kept.

Intel Macs have no installer yet; the app can be run from source there (see the README).

SHA-256 of \`$asset\`: \`$sha256\`

NOTES

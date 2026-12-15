---
title: Build and release the desktop app for Linux (AppImage and deb)
date: 2026-12-15
branch: feat/linux-installer
request-source: Claude Code chat, 2026-12-15
---

## Request

Make a Linux version of the desktop app, following how SOS My Feed (an app of the same series)
added its Linux packages: releases had installers for macOS and Windows only, and Linux users
had to run the app from source.

## Changes

- **Packages** (`desktop/package.json`): electron-builder now builds an AppImage and a Debian
  package for 64-bit PCs (x64), named `SOS-My-Interview-<version>-x86_64.AppImage` and
  `SOS-My-Interview-<version>-amd64.deb` like the other downloads. The deb names a maintainer
  (the project's GitHub page, no personal address), and `desktopName` ties the window to its
  menu entry, so the desktop shows the app's icon for it.
- **Libraries the deb needs**: electron-builder's default `Depends` leaves out `libasound2` and
  `libgbm1`, without which Electron stops at launch (found in SOS My Feed). The deb lists them,
  with `libasound2t64` as the alternative for Ubuntu 24.04.
- **Install folder without spaces** (`desktop/scripts/dist.mjs`): the deb installs into
  `/opt/<product name>`, and from a folder with spaces Chromium's setuid sandbox helper cannot
  start the app. On Linux, `npm run dist` and `npm run package` pass
  `-c.productName=sos-my-interview` to electron-builder, so only the files are named
  `sos-my-interview`; the window title, the menu entry (`linux.desktop.entry.Name`), and the data
  folder `~/.config/SOS My Interview/` keep "SOS My Interview". Rejected: renaming the product
  everywhere, which would change the macOS bundle name that the updater and the install
  instructions depend on.
- **uv for Linux** (`desktop/scripts/fetch-uv.mjs`): the pinned uv 0.13.9 gains its
  `x86_64-unknown-linux-gnu` build and SHA-256. Python is not shipped: as on macOS, uv
  downloads it on the first launch.
- **Camera and microphone on Linux** (`desktop/src/main.ts`): when the page asks for them, the
  app checked the system's access status to offer the privacy settings. Electron reads that
  status only on macOS and Windows, and Linux has no such settings page, so on Linux the check
  is now skipped instead of failing. The page itself is allowed the devices as before.
- **Updates**: unchanged code. On Linux, as on Windows, the app says a new version is out and
  opens the download page.
- **CI** (`.github/workflows/ci.yml`): a `linux` job starts the server the way the installed app
  does on the shipped uv, builds both packages, checks what they hold and the deb's `Depends`,
  and keeps them as an artifact for 7 days.
- **Release** (`.github/workflows/release.yml`, `.github/scripts/release-notes.sh`): a `linux`
  job adds the AppImage and the deb to the release; the release notes say how to install them.
- **Docs**: `README.md`, `README.ko.md`, and `docs/git-workflow/versioning.md` describe the Linux
  packages, the data folder `~/.config/SOS My Interview/`, uninstalling, and updating on Linux.
  Both READMEs say the AppImage may be stopped by Ubuntu 24.04's sandbox restrictions and
  recommend the deb there (a known Electron issue, not reproduced here).

## Verification

- `cd desktop && npm test` (60 tests; new: the Linux targets, names, maintainer, dependencies,
  menu entry, the build script, and the build arguments per system) and `npx tsc --noEmit` pass.
- Built in a `node:22-bookworm` container (linux/amd64): `npm run dist -- --publish never`
  produced both packages; the deb installs into `/opt/sos-my-interview` with the backend, uv, a
  menu entry, and the `Depends` above.
- Deb, installed with `apt install` in a fresh `node:22-bookworm` container (linux/amd64) and run
  as a normal user under Xvfb with the sandbox on: it installed into `/opt/sos-my-interview`
  with `/usr/bin/sos-my-interview` and a menu entry named "SOS My Interview", started, downloaded
  Python and the packages, and its backend answered within a minute; the pages requested
  `/api/settings`, `/api/voices`, `/api/settings/llm`, and `/api/models` with `200 OK`, and the
  speech models began to download. Data went to `~/.config/SOS My Interview/`. The app logged
  no error about the camera and microphone check. Recording an answer was not tried: the
  container has no camera or microphone.
- Not tried on a desktop by hand.

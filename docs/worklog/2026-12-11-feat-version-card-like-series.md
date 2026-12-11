---
title: "feat: lay out the version card as the other SOS apps do"
date: 2026-12-11
branch: feat/version-card-like-series
request-source: Claude Code chat, 2026-12-11
---

## Request

The version card in Settings should look and work the same as in SOS My Language, an app of the same series.

## Changes

- **Tidying** (`refactor:`):
  - The desktop app's update code is split as in SOS My Language: `latestUpdate()` finds the release, and `installation()` says whether the app can replace itself and why not.
  - The version texts use the same keys as SOS My Language: `settings.currentVersion`, `checkUpdates`, `checking`, `upToDate`, `newVersion`, `download`, `checkFailed`.
- **Card**: laid out as in SOS My Language:
  - "You have version x.y.z.";
  - a regular-size "Check for updates" button;
  - the result in a coloured notice, with the download or update button on the right.
- **Texts**: the card's texts are copied from SOS My Language in every language, for example "최신 버전입니다." and "{version} 버전이 나왔습니다.".
- **Desktop app**: Settings asks the app itself over a preload bridge, as SOS My Language does.
  - `check-for-updates` looks for a release without the app's English dialog, so the page shows the result in the user's language.
  - When there is a release, the page shows "Update and restart" where the app can replace itself, or "Download" where it cannot.
  - `install-update` then installs the release as the menu item does, or opens its download page.
  - Both handlers answer only the app's own page.
- **In a browser**: the version check still goes through the backend (`/api/version/latest`), with a link to the release page.
- README and README.ko describe the button as SOS My Language's READMEs do.

## Verification

- `cd frontend && npm test`: 153 passed. New store tests cover:
  - in the desktop app, the app is asked and not the backend;
  - an installable update is offered;
  - no update means up to date;
  - an install that fails keeps its reason.

  `npm run build` passed.
- `cd desktop && npm test`: 51 passed, and `npx tsc --noEmit` passed. `cd backend && uv run pytest`: 162 passed.
- Served Settings from a local server, and compared the card's markup with SOS My Language's SettingsView. It is in the same place, above "Open source".
- The in-app update from Settings was not run in a packaged app. It uses the same install path as the menu's **Check for Updates…**.

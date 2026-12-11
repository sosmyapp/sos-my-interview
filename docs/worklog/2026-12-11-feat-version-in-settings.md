---
title: "feat: show the version and check for a new one in Settings"
date: 2026-12-11
branch: feat/version-in-settings
request-source: Claude Code chat, 2026-12-11
---

## Request

Show the current version on the Settings page, and let the user check there whether a new version has been released.

## Changes

- Backend: new `app/version.py` with two endpoints.
  - `GET /api/version` returns the running version, read from `pyproject.toml`. The project is not installed as a package, so `importlib.metadata` cannot be used; `pyproject.toml` already ships inside the desktop app. The three version files always match (see `docs/git-workflow/versioning.md`), so the backend's version stands for the whole app.
  - `GET /api/version/latest` asks GitHub for the latest release and returns its version, release page, and whether it is newer. Drafts, pre-releases, tags without a `v` prefix, and pages outside this repository are rejected, the same checks as `desktop/src/update.ts`. Failures return 502.
  - GitHub is asked only when the user presses the button, never on page load: the desktop app already checks on launch.
- Frontend: a `version` Pinia store and a **Version** card on the Settings page (above Open source) showing the current version, a **Check for updates** button, and the result: up to date, a newer version with a link to its release page, or the error. Texts added to every language file.
- In the desktop app the release link opens in the browser. Installing in place stays with the existing menu item **Check for Updates…**; calling it from the page would need a preload bridge into Electron, which was left out to keep the change small.
- README.md and README.ko.md mention the new card in their Updates sections.

## Verification

- `cd backend && uv run pytest`: all passed, including the new `tests/test_version.py` (network mocked).
- `cd frontend && npm test`: all passed, including `src/stores/version.test.ts` and the i18n completeness tests; `npm run build` passed.
- Ran the backend locally: `/api/version` returned `0.9.1`, and `/api/version/latest` returned the real v0.9.1 release with `newer: false`.

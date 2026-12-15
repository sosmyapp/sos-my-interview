---
title: "chore: release v0.11.0"
date: 2026-12-15
branch: chore/release-v0.11.0
request-source: Claude Code session, 2026-12-15
---

## Request

Release the features merged since `v0.10.0`, so the Linux packages can be tried from a release.

## Changes

- **Version 0.11.0** in `backend/pyproject.toml`, `frontend/package.json`, and
  `desktop/package.json`, with their lock files. MINOR is raised because there are new features since `v0.10.0`:
  - the version card laid out as in the other SOS apps, updating from it in the desktop app (#38);
  - the desktop app for Linux, as an AppImage and a Debian package (#39).

  No database changes.

After this is merged, the merge commit is tagged `v0.11.0`. The release workflow then publishes
the dmg and the zip, and the Windows and Linux jobs add the installer and the packages to the
same release.

## Verification

- `.github/scripts/check-version.sh v0.11.0` passes, so the tag will match the three packages.
- `uv lock --check` passes. `cd backend && uv run pytest`: 162 passed, 3 live tests deselected;
  `cd frontend && npm test`: 153 passed, and `npm run build` passes; `cd desktop && npm test`:
  60 passed, and `npx tsc --noEmit` passes.

---
title: "chore: release v0.10.0"
date: 2026-12-11
branch: chore/release-v0.10.0
request-source: Claude Code session, 2026-12-11
---

## Request

Release the features merged since `v0.9.1`.

## Changes

- **Version 0.10.0** in `backend/pyproject.toml`, `frontend/package.json`, and
  `desktop/package.json`, with their lock files. MINOR is raised because there are new features since `v0.9.1`:
  - the app version and a check for a new one in Settings (#34);
  - company information for a job posting (#35);
  - questions to ask the interviewer for a posting (#36).

  The new database columns are added on startup, so existing data keeps working.

After this is merged, the merge commit is tagged `v0.10.0`. The release workflow then publishes
the dmg and the zip, and the Windows job adds the installer to the same release.

## Verification

- `.github/scripts/check-version.sh v0.10.0` passes, so the tag will match the three packages.
- `uv lock --check` passes. `cd backend && uv run pytest`: 162 passed, 3 live tests deselected;
  `cd frontend && npm test`: 150 passed, and `npm run build` passes; `cd desktop && npm test`:
  51 passed, and `npx tsc --noEmit` passes.

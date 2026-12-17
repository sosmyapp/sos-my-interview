---
title: "chore: release v0.12.0"
date: 2026-12-17
branch: chore/release-v0.12.0
request-source: Claude Code chat, 2026-12-17
---

## Request

Release the arm64 Linux packages merged since `v0.11.0`, so they can be installed from a release.

## Changes

- **Version 0.12.0** in `backend/pyproject.toml`, `frontend/package.json`, and
  `desktop/package.json`, with their lock files. MINOR is raised because there is a new feature
  since `v0.11.0`:
  - the Linux packages for 64-bit ARM, and the deb asking for `libasound2t64` first (#41).

  No database changes.

After this is merged, the merge commit is tagged `v0.12.0`. The release workflow then publishes
the dmg and the zip, and the Windows and Linux (x64 and arm64) jobs add the installer and the
packages to the same release.

## Verification

- `.github/scripts/check-version.sh v0.12.0` passes, so the tag will match the three packages.
- `uv lock --check` passes. Backend, frontend, and desktop test suites pass.

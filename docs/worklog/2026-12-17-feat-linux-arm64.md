---
title: "feat(desktop): build the Linux packages for 64-bit ARM too"
date: 2026-12-17
branch: feat/linux-arm64
request-source: Claude Code chat, 2026-12-17
---

## Request

The Linux packages of v0.11.0 did not work on Ubuntu in a virtual machine on an Apple Silicon
Mac: that machine is arm64, and the release had Linux packages for x64 only. The request: add
arm64 Linux builds, as SOS My Feed did, then open the PR, merge it, and release.

## Changes

- **Packages for the builder's processor** (`desktop/package.json`, `desktop/scripts/dist.mjs`):
  the Linux targets no longer fix `x64`. On Linux `dist.mjs` passes `--x64` or `--arm64` from
  `process.arch` to electron-builder, so a package is built for the processor whose uv was
  fetched next to it. Rejected: building both from one x64 machine, which would ship an x64 uv
  inside the arm64 package. The files are named `SOS-My-Interview-<version>-arm64.deb` and
  `SOS-My-Interview-<version>-arm64.AppImage`. The x64 names are unchanged.
- **uv for arm64 Linux** (`desktop/scripts/fetch-uv.mjs`): pins uv 0.13.9's
  `aarch64-unknown-linux-gnu` build and its SHA-256, checked against the release's `.sha256`
  file. Every compiled package in `backend/uv.lock` has an aarch64 Linux wheel, and none is
  source-only, so the first launch needs no compiler.
- **CI and release** (`.github/workflows/ci.yml`, `.github/workflows/release.yml`): the Linux
  jobs run as a matrix on `ubuntu-latest` (x64) and `ubuntu-24.04-arm` (arm64). CI keeps the
  packages as `linux-packages-x64` and `linux-packages-arm64`, and finds the unpacked build in
  `linux-unpacked` or `linux-arm64-unpacked`.
- **Sound library** (`desktop/package.json`): the deb asked for `libasound2 | libasound2t64`.
  On Ubuntu 24.04, `libasound2` is also provided by `liboss4-salsa-asound2`, an OSS emulation
  Electron cannot start with (`undefined symbol: snd_device_name_get_hint`); apt picks it when
  neither is installed. The deb now asks for `libasound2t64 | libasound2`; Debian 12 has no
  `libasound2t64` and falls back to `libasound2`. Found and fixed the same way in SOS My Feed.
- **Docs**: `README.md`, `README.ko.md`, the release notes (`.github/scripts/release-notes.sh`),
  and `docs/git-workflow/versioning.md` describe the arm64 files and how to tell which processor
  a machine has, and say to install the deb with `apt` in a terminal.

## Verification

- `cd desktop && npm test` (62 tests; new: the Linux targets without a fixed processor, the
  processor passed per machine, and the sound library order) and `npx tsc --noEmit` pass.
  Backend (`uv run pytest`) and frontend (`npm test`) suites pass.
- The arm64 CI job runs on GitHub's `ubuntu-24.04-arm` runner for this PR: the server started
  on the shipped arm64 uv, and both packages built.
- Not tried on a desktop by hand.

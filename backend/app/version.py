"""The app's version, and the latest one released on GitHub."""

import json
import re
import ssl
import tomllib
import urllib.request
from pathlib import Path

import certifi
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api")

REPOSITORY = "sosmyapp/sos-my-interview"
LATEST_RELEASE_API = f"https://api.github.com/repos/{REPOSITORY}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPOSITORY}/releases/latest"
# Links are accepted only to this project's releases.
_RELEASE_PAGE_PREFIX = f"https://github.com/{REPOSITORY}/releases/"
_TIMEOUT = 5
_LIMIT = 1_000_000

# The backend, frontend and desktop app always carry the same version; the backend's is read here.
# The project is not installed as a package, so it is read from pyproject.toml, which ships with it.
VERSION: str = tomllib.loads((Path(__file__).parent.parent / "pyproject.toml").read_text(encoding="utf-8"))[
    "project"
]["version"]


class AppVersion(BaseModel):
    version: str


class LatestVersion(BaseModel):
    version: str
    # The release page, where its changes are listed and the installers can be downloaded.
    url: str
    newer: bool


def _parse(version: str) -> tuple[int, ...] | None:
    return tuple(map(int, version.split("."))) if re.fullmatch(r"\d+\.\d+\.\d+", version) else None


def is_newer(candidate: str, current: str) -> bool:
    """Whether `candidate` is a later x.y.z version than `current`."""
    a, b = _parse(candidate), _parse(current)
    return a is not None and b is not None and a > b


def _latest_release() -> object:
    # certifi's CA bundle: some Python installs ship without root certificates.
    tls = ssl.create_default_context(cafile=certifi.where())
    # GitHub's API refuses requests without a User-Agent.
    request = urllib.request.Request(
        LATEST_RELEASE_API,
        headers={"User-Agent": f"SOS-My-Interview/{VERSION}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(request, timeout=_TIMEOUT, context=tls) as reply:
        return json.loads(reply.read(_LIMIT))


@router.get("/version", response_model=AppVersion)
def app_version() -> AppVersion:
    return AppVersion(version=VERSION)


@router.get("/version/latest", response_model=LatestVersion)
def latest_version() -> LatestVersion:
    """The latest published release. The reply comes from the network, so every field is checked."""
    unreachable = HTTPException(status_code=502, detail="Could not reach GitHub to look for a new version.")
    try:
        release = _latest_release()
    # A ValueError also covers text that is not JSON or not UTF-8.
    except (OSError, ValueError) as e:
        raise unreachable from e
    if not isinstance(release, dict) or release.get("draft") is not False or release.get("prerelease") is not False:
        raise unreachable
    tag = release.get("tag_name")
    latest = tag[1:] if isinstance(tag, str) and tag.startswith("v") else ""
    if not _parse(latest):
        raise unreachable
    page = release.get("html_url")
    url = page if isinstance(page, str) and page.startswith(_RELEASE_PAGE_PREFIX) else RELEASES_PAGE
    return LatestVersion(version=latest, url=url, newer=is_newer(latest, VERSION))

"""The app's own version, and the latest one released on GitHub."""

import io
import json
import tomllib
import urllib.error
from pathlib import Path

import pytest

from app import version

LATEST = "https://api.github.com/repos/sosmyapp/sos-my-interview/releases/latest"
PAGE = "https://github.com/sosmyapp/sos-my-interview/releases/tag/v99.0.0"
PROJECT_VERSION = tomllib.loads((Path(__file__).parent.parent / "pyproject.toml").read_text())["project"]["version"]


def release(tag="v99.0.0", **changes):
    return {"tag_name": tag, "html_url": PAGE, "draft": False, "prerelease": False, **changes}


@pytest.fixture
def github(monkeypatch):
    """GitHub's reply for the latest release; None when it cannot be reached."""
    state = {"reply": None, "asked": []}

    def urlopen(request, **kwargs):
        state["asked"].append(request.full_url)
        if state["reply"] is None:
            raise urllib.error.URLError("unreachable")
        return io.BytesIO(json.dumps(state["reply"]).encode())

    monkeypatch.setattr(version.urllib.request, "urlopen", urlopen)

    def serve(reply):
        state["reply"] = reply

    serve.asked = state["asked"]
    return serve


def test_the_version_is_the_one_in_pyproject(client):
    reply = client.get("/api/version")
    assert reply.status_code == 200
    assert reply.json() == {"version": PROJECT_VERSION}


def test_a_later_release_is_offered_with_its_page(client, github):
    github(release())
    reply = client.get("/api/version/latest")
    assert reply.status_code == 200
    assert reply.json() == {"version": "99.0.0", "url": PAGE, "newer": True}
    assert github.asked == [LATEST]


def test_the_current_release_is_not_newer(client, github):
    github(release(f"v{PROJECT_VERSION}"))
    assert client.get("/api/version/latest").json()["newer"] is False


@pytest.mark.parametrize("current, candidate, newer", [("0.9.1", "0.10.0", True), ("0.10.0", "0.9.9", False), ("1.0.0", "1.0.0", False)])
def test_versions_are_compared_by_number(current, candidate, newer):
    assert version.is_newer(candidate, current) is newer


def test_a_page_outside_the_project_is_replaced_by_its_releases(client, github):
    github(release(html_url="https://example.com/"))
    assert client.get("/api/version/latest").json()["url"] == version.RELEASES_PAGE


@pytest.mark.parametrize("reply", [release(draft=True), release(prerelease=True), release("latest"), [], {"tag_name": 1}])
def test_a_reply_that_names_no_release_is_an_error(client, github, reply):
    github(reply)
    assert client.get("/api/version/latest").status_code == 502


def test_github_out_of_reach_is_an_error(client, github):
    reply = client.get("/api/version/latest")
    assert reply.status_code == 502
    assert reply.json()["detail"] == "Could not reach GitHub to look for a new version."

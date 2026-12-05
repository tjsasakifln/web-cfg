import hashlib
import io
import json
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

import pytest

from scripts.cad.suite import release_download
from scripts.freecad import install as freecad


ASSET = "https://github.com/Virtastic/freecad-web/releases/download/v1.0.9/FreeCAD.js"
API = "https://api.github.com/repos/Virtastic/freecad-web/releases"
CONTENTS = b"pinned engine bytes"
SHA256 = hashlib.sha256(CONTENTS).hexdigest()


def mock_release(monkeypatch, *, status=618, contents=CONTENTS, digest=f"sha256:{SHA256}"):
    calls = []

    def fake_urlopen(request, *, timeout):
        calls.append(request)
        if request == ASSET:
            raise HTTPError("https://release-assets.githubusercontent.com/expired", status,
                            "jwt:expired" if status == 618 else "Bad Gateway", {}, None)
        if request.full_url == f"{API}/tags/v1.0.9":
            assert request.get_header("Accept") == "application/vnd.github+json"
            return io.BytesIO(json.dumps({"assets": [
                {"id": 51, "name": "FreeCAD.js", "digest": digest},
            ]}).encode())
        assert request.get_header("Accept") == "application/octet-stream"
        return io.BytesIO(contents)

    monkeypatch.setattr(release_download, "urlopen", fake_urlopen)
    return calls


def test_expired_redirect_fetches_fresh_canonical_asset(monkeypatch, tmp_path):
    calls = mock_release(monkeypatch)
    first = tmp_path / "first"
    second = tmp_path / "second"
    release_download.download_release(ASSET, first, SHA256)
    release_download.download_release(ASSET, second, SHA256)
    assert first.read_bytes() == second.read_bytes() == CONTENTS

    identifiers = []
    for request in (calls[2], calls[5]):
        assert request.get_header("Cache-control") == "no-cache"
        parsed = urlsplit(request.full_url)
        assert (parsed.scheme, parsed.netloc, parsed.path) == (
            "https", "api.github.com", "/repos/Virtastic/freecad-web/releases/assets/51",
        )
        identifiers.append(parse_qs(parsed.query)["confenge_download"][0])
    assert identifiers[0] != identifiers[1]


def test_gateway_error_keeps_existing_fallback(monkeypatch, tmp_path):
    calls = mock_release(monkeypatch, status=502)
    release_download.download_release(ASSET, tmp_path / "result", SHA256)
    assert calls[2].full_url == f"{API}/assets/51"


@pytest.mark.parametrize("status", [403, 404])
def test_permission_and_missing_errors_do_not_retry(monkeypatch, tmp_path, status):
    calls = mock_release(monkeypatch, status=status)
    with pytest.raises(HTTPError) as caught:
        release_download.download_release(ASSET, tmp_path / "result", SHA256)
    assert caught.value.code == status
    assert calls == [ASSET]


def test_expired_redirect_does_not_fallback_outside_github(monkeypatch, tmp_path):
    outside = ASSET.replace("github.com", "example.invalid")
    calls = []

    def fake_urlopen(request, *, timeout):
        calls.append(request)
        raise HTTPError(outside, 618, "jwt:expired", {}, None)

    monkeypatch.setattr(release_download, "urlopen", fake_urlopen)
    with pytest.raises(HTTPError, match="618"):
        release_download.download_release(outside, tmp_path / "result", SHA256)
    assert calls == [outside]


def test_mismatched_release_digest_never_downloads_bytes(monkeypatch, tmp_path):
    calls = mock_release(monkeypatch, digest="sha256:" + "0" * 64)
    with pytest.raises(ValueError, match="diverge"):
        release_download.download_release(ASSET, tmp_path / "result", SHA256)
    assert len(calls) == 2
    assert not (tmp_path / "result").exists()


def test_freecad_rejects_corrupt_download_even_with_valid_metadata(monkeypatch, tmp_path):
    mock_release(monkeypatch, contents=b"X" * len(CONTENTS))
    monkeypatch.setattr(freecad, "download_release", release_download.download_release)
    spec = {"url": ASSET, "size": len(CONTENTS), "sha256": SHA256}
    with pytest.raises(ValueError, match="SHA-256 diverge"):
        freecad.obtain(spec, tmp_path)
    assert list(tmp_path.iterdir()) == []

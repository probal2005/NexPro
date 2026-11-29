"""Phase 2 application and runtime contracts."""

from http.client import HTTPConnection
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit
from urllib.request import urlopen

import pytest

from nexpro.cli import main
from nexpro.host import _SessionStore, _session_create, _session_get
from test_phase_two import cli_source, compile_source, request, serving


EXAMPLES = Path(__file__).resolve().parents[1] / "examples/server-apps"
ADMIN = {"email": "admin@example.test", "password": "Test admins only 123"}


def post(base, path, payload, cookie=None):
    headers = {"Content-Type": "application/json"}
    if cookie is not None:
        headers["Cookie"] = cookie
    status, reply, body = request(base, path, json.dumps(payload).encode(), headers=headers)
    return status, reply, json.loads(body)


def test_sessions_expire(monkeypatch):
    import time

    ticks = [10]
    monkeypatch.setattr(time, "monotonic", lambda: ticks[0])
    store = _SessionStore(2)
    issued = _session_create(store, {"role": "member"})
    assert _session_get(store, issued["token"])["data"] == {"role": "member"}
    ticks[0] = 12
    assert _session_get(store, issued["token"]) is None


def test_admin_signup_authorization_and_csrf_in_both_modes(tmp_path):
    source = EXAMPLES / "admin.pa"
    assert main(["check", "--types", str(source)]) == 0
    compiled = compile_source(source, tmp_path / "admin.py")
    for index, command in enumerate((cli_source(source), compiled)):
        data = tmp_path / f"admin-{index}"
        data.mkdir()
        (data / "admin-password.txt").write_text(ADMIN["password"], encoding="utf-8")
        with serving(command, data) as base:
            member = {"email": "member@example.test", "password": "A test member password"}
            assert request(base, "/")[0] == 200
            assert request(base, "/admin")[0] == 401
            assert post(base, "/signup", member)[0] == 201
            assert post(base, "/signup", member)[0] == 409
            assert post(base, "/login", {**ADMIN, "password": "Incorrect password 999"})[0] == 401
            status, headers, _ = post(base, "/login", member)
            assert status == 200
            member_cookie = headers["Set-Cookie"].split(";", 1)[0]
            assert request(base, "/admin", headers={"Cookie": member_cookie})[0] == 403
            status, headers, body = post(base, "/login", ADMIN, member_cookie)
            assert status == 200
            cookie = headers["Set-Cookie"]
            assert "HttpOnly" in cookie and "SameSite=Strict" in cookie
            token = cookie.split(";", 1)[0]
            assert token != member_cookie and request(base, "/admin", headers={"Cookie": token})[0] == 200
            assert post(base, "/logout", {"csrf": "invalid"}, token)[0] == 403
            assert post(base, "/logout", {"csrf": body["csrf"]}, token)[0] == 200
            assert request(base, "/admin", headers={"Cookie": token})[0] == 401


def test_multipart_upload_and_download(tmp_path):
    header = {"Content-Type": "multipart/form-data; boundary=nx-demo"}
    body = (b'--nx-demo\r\nContent-Disposition: form-data; name="document"; filename="sample.bin"\r\n'
            b'Content-Type: application/octet-stream\r\n\r\nabc\x00\xff\r\n--nx-demo--\r\n')
    upload = EXAMPLES / "upload.pa"
    compiled = compile_source(upload, tmp_path / "upload.py")
    for index, command in enumerate((cli_source(upload), compiled)):
        root = tmp_path / f"uploads-{index}"
        root.mkdir()
        with serving(command, root) as base:
            assert request(base, "/", method="GET")[0] == 200
            assert request(base, "/upload", body[:-12], headers=header)[0] == 400
            wrong_type = body.replace(b"application/octet-stream", b"image/png")
            assert request(base, "/upload", wrong_type, headers=header)[0] == 415
            assert request(base, "/upload", body, headers=header)[0] == 201
            assert request(base, "/upload", body, headers=header)[0] == 409
            target = urlsplit(base)
            oversized = HTTPConnection(target.hostname, target.port, timeout=5)
            try:
                oversized.request("POST", "/upload", headers={**header, "Content-Length": "1048577"})
                with oversized.getresponse() as response:
                    assert response.status == 413
            finally:
                oversized.close()
        assert (root / "received.bin").read_bytes() == b"abc\x00\xff"
        assert len(list(root.iterdir())) == 1

    (tmp_path / "handout.pdf").write_bytes(b"%PDF-1.4\n")
    with serving(cli_source(EXAMPLES / "pdf-download.pa"), tmp_path) as base:
        with urlopen(base + "/handout", timeout=5) as response:
            assert response.headers["Content-Disposition"] == 'attachment; filename="handout.pdf"'
        args = [sys.executable, "-m", "nexpro.cli", "run", str(EXAMPLES / "download.pa"),
                "--allow-network", "--io-root", str(tmp_path)]
        failed = subprocess.run([*args, "--", base + "/missing", "missing.pdf"], capture_output=True, timeout=10)
        assert failed.returncode == 1 and not (tmp_path / "missing.pdf").exists()
        result = subprocess.run([*args, "--", base + "/handout", "copy.pdf"], capture_output=True, timeout=10)
        assert result.returncode == 0, result.stderr
        assert (tmp_path / "copy.pdf").read_bytes() == b"%PDF-1.4\n"


def test_survey_json_and_http_methods(tmp_path):
    with serving(cli_source(EXAMPLES / "survey.pa"), tmp_path) as base:
        assert post(base, "/survey", {"email": "bad", "source": "relative"})[0] == 422
        status, _, body = post(base, "/survey", {"area": "Demo", "source": "https://example.test/data"})
        assert status == 200 and body["values"]["area"] == "Demo"
        for method in ("PUT", "PATCH"):
            assert json.loads(request(base, "/survey/Demo", method=method)[2])["method"] == method


@pytest.mark.skipif(importlib.util.find_spec("PIL") is None, reason="Vision extra is optional")
def test_resize_image_aspect_ratio_in_both_modes(tmp_path):
    from PIL import Image

    Image.new("RGB", (640, 320), "green").save(tmp_path / "source.png")
    source = EXAMPLES / "resize.pa"
    compiled = tmp_path / "resize.py"
    assert main(["compile", str(source), "-o", str(compiled)]) == 0
    for index, command in enumerate((cli_source(source), [sys.executable, str(compiled)])):
        output = f"resized-{index}.png"
        args = [*command, "--allow-python", "--io-root", str(tmp_path), "--", "source.png", output]
        result = subprocess.run(args, capture_output=True, text=True, timeout=10)
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout) == {"width": 320, "height": 160}
        with Image.open(tmp_path / output) as image:
            assert image.size == (320, 160)


def test_project_fixtures_and_stubs(monkeypatch):
    monkeypatch.chdir(EXAMPLES)
    assert main(["test"]) == 0


def test_foundations_report_and_html_extraction_parity(tmp_path):
    fixtures = {
        "basics": (None, '"total": 8'),
        "report": ('[{"name":"<Demo>","total":8}]\n', "&lt;Demo&gt;"),
        "extract-links": ('<IMG SRC=demo.png><script>"<img src=ignored>"</script>\n', '["demo.png"]'),
    }
    for name, (sample, needle) in fixtures.items():
        source = EXAMPLES / f"{name}.pa"
        output = []
        for command in (cli_source(source), compile_source(source, tmp_path / f"{name}.py")):
            checked = subprocess.run(command, input=sample, capture_output=True, text=True, timeout=10)
            assert checked.returncode == 0, checked.stderr
            output.append(checked.stdout)
        assert output[0] == output[1] and needle in output[0]

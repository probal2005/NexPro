"""Exercise the Phase 2 facilities through both public execution paths."""

import json
import queue
import re
import subprocess
import sys
import threading
from contextlib import contextmanager
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import pytest

from nexpro.cli import main
from nexpro.host import HOST_MODULES

ROOT = Path(__file__).resolve().parents[1]


def compile_source(source, output):
    assert main(["compile", str(source), "-o", str(output)]) == 0
    return [sys.executable, "-I", "-S", str(output)]


def cli_source(source):
    return [sys.executable, "-m", "nexpro.cli", "run", str(source)]


def run(command, *args):
    return subprocess.run([*command, *args], capture_output=True, text=True, check=True)


def test_file_permissions_sqlite_transactions_and_template(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text("""
import "std/path" as path
import "std/file" as file
import "std/sqlite" as sql
import "std/template" as template
import "std/json" as json
try
    path.list()
    say "granted"
catch (error)
    say error["code"]
end
try
    path.mkdir("exports")
    out = file.open(path.join("exports", "report.txt"), "w")
    file.write(out, "first\\n\\nlast\\n")
    file.close(out)
    input_file = file.open("exports/report.txt")
    say json.stringify([file.read_line(input_file), file.read_line(input_file),
                        file.read_line(input_file), file.read_line(input_file)])
    file.close(input_file)
catch (error)
    say error["code"]
end
try
    file.open("../outside.txt", "w")
catch (error)
    say error["code"]
end
try
    db = sql.connect()
    sql.execute(db, "CREATE TABLE items(name TEXT)")
    sql.begin(db)
    sql.execute(db, "INSERT INTO items VALUES (?)", ["reverted"])
    sql.rollback(db)
    sql.begin(db)
    sql.execute(db, "INSERT INTO items VALUES (:name)", {"name": "Ada"})
    sql.commit(db)
    say json.stringify(sql.execute(db, "SELECT name FROM items"))
    try
        sql.execute(db, "ATTACH DATABASE ':memory:' AS other")
    catch (error)
        say error["code"]
    end
    sql.close(db)
catch (error)
    say error["code"]
end
say template.render(template.compile("<p>{{ item.name }}</p>"), {"item": {"name": "<Ada>"}})
""", encoding="utf-8")
    root = tmp_path / "data"
    root.mkdir()
    for command in (cli_source(source), compile_source(source, tmp_path / "compiled.py")):
        denied = run(command)
        assert denied.stdout.splitlines() == ["permission_denied"] * 4 + ["<p>&lt;Ada&gt;</p>"]
        granted = run(command, "--io-root", str(root))
        assert granted.stdout.splitlines() == [
            "granted", '["first", "", "last", null]', "permission_denied",
            '[{"name": "Ada"}]', "database_error", "<p>&lt;Ada&gt;</p>",
        ]
    assert not (tmp_path / "outside.txt").exists()


def project(path, title, entry, dependencies=""):
    path.mkdir()
    (path / "nexpro.toml").write_text(
        f'[project]\nname = "{title}"\nversion = "1.0.0"\nentry = "main.pa"\n{dependencies}',
        encoding="utf-8",
    )
    (path / "main.pa").write_text(entry, encoding="utf-8")


def test_registry_snapshots_transitive_dependencies_and_detects_lock_drift(tmp_path, monkeypatch, capsys):
    base = tmp_path / "base"
    rules = tmp_path / "rules"
    app = tmp_path / "app"
    registry = tmp_path / "registry"
    project(base, "base", "export amount\nfunction amount()\n    return 3\nend\n")
    project(
        rules, "rules", 'import "pkg/base" as base\nexport price\nfunction price()\n    return base.amount()\nend\n',
        '[dependencies]\nbase = {path = "../base", version = "1.0.0"}\n',
    )
    project(app, "app", 'import "pkg/rules" as rules\nsay rules.price()\n')
    monkeypatch.chdir(rules)
    assert main(["package", "publish", str(registry)]) == 0
    assert main(["package", "publish", str(registry)]) == 1
    monkeypatch.chdir(app)
    assert main(["package", "install", str(registry), "rules", "1.0.0"]) == 0
    capsys.readouterr()
    manifest = app / "nexpro.toml"
    with manifest.open("a", encoding="utf-8") as stream:
        stream.write('[dependencies]\nrules = {path = ".nexpro/packages/rules/1.0.0/root", version = "1.0.0"}\n')
    assert main(["lock"]) == 0
    assert main(["run"]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "3"
    installed = app / ".nexpro/packages/rules/1.0.0/dependencies/1/main.pa"
    installed.write_text("export amount\nfunction amount()\n    return 5\nend\n", encoding="utf-8")
    assert main(["run"]) == 1
    assert "Dependency lock is stale" in capsys.readouterr().err
    assert main(["lock"]) == 0
    assert main(["run"]) == 0
    assert capsys.readouterr().out.splitlines()[-1] == "5"


@contextmanager
def serving(command, root):
    process = subprocess.Popen([*command, "--io-root", str(root), "--allow-network"],
                               text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    lines = queue.Queue()
    reader = threading.Thread(target=lambda: lines.put(process.stdout.readline()), daemon=True)
    reader.start()
    try:
        try:
            message = lines.get(timeout=20).strip()
        except queue.Empty:
            process.terminate()
            _, errors = process.communicate(timeout=10)
            raise AssertionError(f"NexPro server did not announce its loopback port. {errors}") from None
        assert message.startswith("NexPro HTTP listening on "), message or process.stderr.read()
        yield message.rsplit(" ", 1)[-1]
    finally:
        process.terminate()
        process.communicate(timeout=10)
        reader.join(timeout=1)


def request(base, path, payload=None, method=None, headers=None):
    request = Request(base + path, payload, headers or {}, method=method)
    try:
        response = urlopen(request, timeout=5)
    except HTTPError as error:
        response = error
    with response:
        body = response.read().decode("utf-8")
        return response.status, response.headers, body


def test_stock_api_persists_across_interpreter_and_standalone_restart(tmp_path):
    source = tmp_path / "stock.pa"
    example = ROOT / "examples" / "stock-api" / "main.pa"
    source.write_text(example.read_text(encoding="utf-8").replace("http.serve(app, 8000)", "http.serve(app, 0)"),
                      encoding="utf-8")
    command = compile_source(source, tmp_path / "stock.py")
    data = tmp_path / "data"
    data.mkdir()
    with serving(cli_source(source), data) as base:
        status, headers, body = request(base, "/")
        assert status == 200 and headers.get_content_type() == "text/html" and "Save stock" in body
        headers = {"Content-Type": "application/json"}
        status, _, body = request(base, "/api/stock", b'{"sku":"A","quantity":3}', headers=headers)
        assert status == 200 and json.loads(body) == {"sku": "A", "quantity": 3}
        assert request(base, "/api/stock", b'{"sku":"A","quantity":-1}', headers=headers)[0] == 400
        assert request(base, "/api/stock", b'{"sku":', headers=headers)[0] == 400
        assert request(base, "/api/stock", method="DELETE")[0] == 405
        assert request(base, "/api/stock", b'{}', headers={**headers, "Origin": "https://example.invalid"})[0] == 403
        payload = urlencode({"sku": "<b>demo</b>", "quantity": "2"}).encode()
        status, _, body = request(base, "/stock", payload, headers={"Content-Type": "application/x-www-form-urlencoded"})
        assert status == 200 and "&lt;b&gt;demo&lt;/b&gt;" in body and "<b>demo</b>" not in body
    with serving(command, data) as base:
        status, _, body = request(base, "/api/stock/A")
        assert status == 200 and json.loads(body) == {"sku": "A", "quantity": 3}
        assert request(base, "/api/stock/missing")[0] == 404


@pytest.mark.parametrize("source", sorted((ROOT / "projects").glob("*/server.pa")),
                         ids=lambda path: path.parent.name)
def test_project_json_api(source, tmp_path):
    readme = source.with_name("README.md").read_text(encoding="utf-8")
    sample, expected = [
        json.loads(block) for block in re.findall(r"```json\n(.*?)\n```", readme, re.S)
    ]
    payload = source.with_name("sample.json").read_bytes()
    assert json.loads(payload) == sample
    compiled = compile_source(source, tmp_path / "server.py")
    headers = {"Content-Type": "application/json"}
    for command in (cli_source(source), compiled):
        with serving(command, tmp_path) as base:
            status, response_headers, body = request(base, "/health")
            assert status == 200
            assert response_headers.get_content_type() == "application/json"
            assert json.loads(body) == {"service": source.parent.name, "status": "ready"}
            status, _, body = request(base, "/api/evaluate", payload, headers=headers)
            assert status == 200
            assert json.loads(body) == expected
            status, _, body = request(base, "/api/evaluate", b"[]", headers=headers)
            assert status == 422
            assert json.loads(body) == {"error": "invalid_input", "message": "Provide a JSON object."}
            assert request(base, "/api/evaluate", b"{", headers=headers)[0] == 400
            assert request(base, "/api/evaluate")[0] == 405


def test_network_adapters_require_a_grant():
    for module, arguments in (
        ("std/mysql", ({"user": "test"},)), ("std/mongo", ("mongodb://localhost",)),
        ("std/http", (HOST_MODULES["std/http"]["app"](), 0)),
    ):
        operation = "serve" if module == "std/http" else "connect"
        try:
            HOST_MODULES[module][operation](*arguments)
        except ValueError as error:
            assert error.code == "permission_denied"
        else:
            raise AssertionError(f"{module} unexpectedly obtained host access")

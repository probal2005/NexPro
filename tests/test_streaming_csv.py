"""Check incremental CSV semantics through the browser and both local runtimes."""

import json
import runpy
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
PLAYGROUND = runpy.run_path(str(ROOT / "web/playground.py"))["run_playground"]
CSV = '\ufeffname,quantity\r\n"Multi\r\nline",2\r\nBad,-1\r\nExtra,3,x\r\n"unfinished'
BODY = """
import "std/json" as json
for event in events
    say json.stringify(event)
end
"""
EXPECTED_KINDS = ["accepted", "rejected", "rejected", "record_error"]


def run(command, *args):
    return subprocess.run([*command, *args], capture_output=True, encoding="utf-8", check=True)


def commands(tmp_path, source):
    path = tmp_path / "main.pa"
    standalone = tmp_path / "standalone.py"
    path.write_text(source, encoding="utf-8")
    cli = [sys.executable, "-m", "nexpro.cli"]
    run(cli, "compile", str(path), "-o", str(standalone))
    return ([*cli, "run", str(path)], [sys.executable, "-I", "-S", str(standalone)])


def test_csv_streams_match_browser_and_local_modes(tmp_path):
    text_program = f'''import "std/csv" as csv
events = csv.validate_rows({json.dumps(CSV.removeprefix(chr(0xfeff)).replace(chr(13), ''), ensure_ascii=False)}, {{"quantity": "nonnegative_integer"}})
''' + BODY
    browser = json.loads(PLAYGROUND(text_program, "run"))
    assert browser["ok"], browser
    expected = [json.loads(line) for line in browser["output"].splitlines()]
    assert [event["kind"] for event in expected] == EXPECTED_KINDS
    assert [event["line"] for event in expected] == [2, 4, 5, 6]
    assert expected[0]["row"] == {"name": "Multi\nline", "quantity": 2}
    for command in commands(tmp_path, text_program):
        assert [json.loads(line) for line in run(command).stdout.splitlines()] == expected

    (tmp_path / "data.csv").write_bytes(CSV.encode("utf-8"))
    file_program = '''import "std/csv_file" as csv
events = csv.validate_rows("data.csv", {"quantity": "nonnegative_integer"})
''' + BODY
    expected[0]["row"]["name"] = "Multi\r\nline"
    for command in commands(tmp_path, file_program):
        assert [json.loads(line) for line in run(command, "--io-root", str(tmp_path)).stdout.splitlines()] == expected
        with pytest.raises(subprocess.CalledProcessError, match="non-zero exit status") as denied:
            run(command)
        assert "File access requires --io-root" in denied.value.stderr


def test_csv_file_can_close_before_the_next_record(tmp_path):
    (tmp_path / "data.csv").write_text('name,quantity\nGood,1\n"unfinished', encoding="utf-8")
    source = '''import "std/csv_file" as csv
import "std/iter" as iter
events = csv.validate_rows("data.csv", {"quantity": "integer"})
assert iter.next(events)["value"]["kind"] == "accepted"
iter.close(events)
assert iter.next(events)["done"]
'''
    for command in commands(tmp_path, source):
        run(command, "--io-root", str(tmp_path))


def test_playground_reports_static_type_errors():
    result = json.loads(PLAYGROUND('let quantity: integer = "four"', "check"))
    assert not result["ok"]
    assert result["diagnostics"][0]["line"] == 1
    assert "expects integer, got string" in result["diagnostics"][0]["message"]

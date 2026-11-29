import json
from pathlib import Path
import shutil
import subprocess
import sys

from nexpro.cli import main


def write(root, source):
    path = root / "main.pa"
    path.write_text(source, encoding="utf-8")
    return path


def run_both(tmp_path, source):
    compiled = tmp_path / "main.py"
    assert main(["compile", str(source), "-o", str(compiled)]) == 0
    return [subprocess.run(args, text=True, capture_output=True, timeout=10) for args in
            ([sys.executable, "-m", "nexpro.cli", "run", str(source)],
             [sys.executable, "-I", "-S", str(compiled)])]


def test_class_resolution_parity_and_assignment_source_map(tmp_path):
    source = write(tmp_path, '''class Kind
    static function label()
        return "class label"
    end
end
Kind = "value"
say Kind.label()
const count: integer = 1
count = 3
''')
    for result in run_both(tmp_path, source):
        assert result.stdout == "class label\n"
        assert result.returncode == 1
        assert "constant" in result.stderr.lower()
        assert "main.pa:9" in result.stderr


def test_checker_reports_standard_calls_and_constant_bindings(tmp_path, capsys):
    source = write(tmp_path, '''import "std/html" as html
import "std/array" as arrays
function validate()
    const count: integer = 0
    for count in [1]
        say count
    end
    say html.missing_operation("hello")
    say len(arrays.new([1], item_type="integer"))
    let values: list[integer] = [1]
    append(values, "wrong")
end
''')
    assert main(["check", "--types", "--json", str(source)]) == 1
    diagnostics = json.loads(capsys.readouterr().out)["diagnostics"]
    assert [item["line"] for item in diagnostics] == [5, 8, 9, 11]
    assert all(item["column"] > 1 for item in diagnostics)
    assert "only positional" in diagnostics[2]["message"]


def test_parameter_reassignment_and_collection_aliases(tmp_path):
    source = write(tmp_path, '''import "std/list" as lists
function replace(value: integer)
    value = "wrong"
end
record Inventory(values: list[integer])
let items: list[list[integer]] = [[1]]
alias = items[0]
let quantities: dictionary[string, integer] = {"A": 2}
data = Inventory([3])
saved = data.values
try
    replace(1)
catch (error)
    say error["code"]
end
try
    append(alias, "wrong")
catch (error)
    say error["code"]
end
try
    quantities[5] = 8
catch (error)
    say error["code"]
end
try
    lists.insert(saved, 0, "wrong")
catch (error)
    say error["code"]
end
append(alias, 4)
say items[0][1]
say len(quantities)
say saved[0]
''')
    for result in run_both(tmp_path, source):
        assert result.returncode == 0, result.stderr
        assert result.stdout == "variable_type\nvariable_type\nvariable_type\nrecord_field_type\n4\n1\n3\n"


def test_dependency_locks_preserve_legacy_and_normalize_future_checkouts(tmp_path, monkeypatch):
    example = Path(__file__).resolve().parents[1] / "examples/application-runtime"
    app = tmp_path / "app"
    shutil.copytree(example, app)
    dependency = app / "packages/face-records/main.pa"
    dependency.write_bytes(dependency.read_bytes().replace(b"\n", b"\r\n"))
    assert main(["check", str(app / "faces.pa")]) == 0
    monkeypatch.chdir(app)
    assert main(["lock"]) == 0
    lock = app / "nexpro.lock"
    assert json.loads(lock.read_text())["format"] == 2
    dependency.write_bytes(dependency.read_bytes().replace(b"\r\n", b"\n"))
    assert main(["check", str(app / "faces.pa")]) == 0
    with dependency.open("ab") as stream:
        stream.write(b"\n# A real edit\n")
    assert main(["check", str(app / "faces.pa")]) == 1

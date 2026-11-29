import json
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

import pytest


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def run(*args, cwd, input_text=None):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, input=input_text)


@pytest.mark.parametrize(
    ("example", "expected"),
    [
        ("hello", "Hello NexPro!\n"),
        ("variables", "Probal\nKolkata\n"),
        ("math", "30\n10\n200\n2.0\n150\n"),
        ("precedence", "110\n150\n"),
        ("addition", "30\n35\n"),
        ("multiplication", "42\n21.0\n"),
        ("comments", "Comments are ignored\nDone\n"),
        ("math2", "30\n40\n"),
        ("parser1", "Probal\n25\n"),
        ("parser2", "Probal\n20\n"),
        ("strings", "Nex\nPro\n"),
        ("functions", "14\n"),
        ("scope", "17\n10\n100\n"),
        ("temperature", "-40.0\n32.0\n98.6\n"),
        ("greeting", "Hello, NexPro!\n"),
        ("grades", "A\nKeep practicing\ntrue\n"),
        ("multiplication_table", "".join(f"{n * 5}\n" for n in range(1, 11))),
        ("sum_1_to_10", "55\n"),
        (
            "student_report",
            "Ada\nTotal\n255\nAverage\n85.0\nHighest\n100\nLowest\n70\n"
            "Class\nUnassigned\nFields\n['name', 'scores']\n",
        ),
        ("ranked_scores", "[100, 85, 70, 65]\n[100, 85, 70]\n[65, 85, 70, 100]\nNex\n[3, 2, 1]\n"),
        ("namespaces", "25\nreport score\nmath\nreport\n"),
        ("scorecard", "Ada\npassed\n85.0\n"),
        ("score_filter", "85.0\n"),
        ("lists", "6\nNex\no\n30\n"),
        ("imports", "49\n20.0\n"),
    ],
)
def test_examples(example, expected, tmp_path):
    source = EXAMPLES / f"{example}.pa"
    output = tmp_path / "program.py"

    interpreted = run("nexpro", "run", source, cwd=tmp_path)
    compiled = run("nexpro", "compile", source, "-o", output, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    executed = run(sys.executable, "-I", "-S", output, cwd=tmp_path)

    for result in (interpreted, executed):
        assert result.returncode == 0, result.stderr
        assert result.stdout == expected
        assert not result.stderr


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("say (2 + 3", "Expected ')'"),
        ("say @", "Unknown character"),
        ("say ²", "Unknown character"),
        ("function f(x, x) return x end", "Duplicate parameter 'x'"),
        ("function f(x) return x", "Expected 'end'"),
        ("return 1", "Unknown statement"),
        ("break", "only be used inside a loop"),
        ("continue", "only be used inside a loop"),
        ('say {"name" "Ada"}', "Expected ':' after dictionary key"),
        ('say {"name": "Ada"', "Expected '}' after dictionary entries"),
        ("if true say 1", "Expected 'end' after if block"),
        ("while false", "Expected 'end' after while block"),
        ("if true return 1 end", "Unknown statement"),
        ("say [1, 2", "Expected ']' after list elements"),
        ("say [1][0", "Expected ']' after index"),
    ],
)
def test_invalid_source_preserves_output(source, message, tmp_path):
    program = tmp_path / "program.pa"
    program.write_text(source, encoding="utf-8")
    output = program.with_suffix(".py")
    output.write_text("existing output", encoding="utf-8")
    for command in ("run", "compile"):
        result = run("nexpro", command, program, cwd=tmp_path)
        assert result.returncode == 1
        assert message in result.stderr
        assert str(program) in result.stderr
        assert "Line   : 1" in result.stderr
        assert "Column :" in result.stderr
    assert output.read_text(encoding="utf-8") == "existing output"


@pytest.mark.parametrize(("expression", "message"), [
    ("unknown", "Undefined variable 'unknown'"),
    ("1 / 0", "division by zero"),
    ("missing()", "Undefined function 'missing'"),
    ("twice(1, 2)", "expects 1 argument(s), got 2"),
])
def test_runtime_errors(expression, message, tmp_path):
    source = tmp_path / "broken.pa"
    source.write_text(f"function twice(x) return x * 2 end\nsay {expression}", encoding="utf-8")
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr

    interpreted = run("nexpro", "run", source, cwd=tmp_path)
    executed = run(sys.executable, source.with_suffix(".py"), cwd=tmp_path)
    for result in (interpreted, executed):
        assert result.returncode == 1
        assert message in result.stderr
        assert "Traceback" not in result.stderr


def test_literals_default_output_and_version(tmp_path):
    source = tmp_path / "literals.pa"
    source.write_text(
        'class = "quoted \\"text\\""\nsay class\nsay 0.5 + 1\n',
        encoding="utf-8",
    )
    result = run("nexpro", "compile", source, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    result = run(sys.executable, source.with_suffix(".py"), cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout == 'quoted "text"\n1.5\n'
    result = run("nexpro", "version", cwd=tmp_path)
    assert result.stdout == f"NexPro {version('nexpro')}\n"
    assert version("nexpro") == "10.2.0"


def test_compile_cannot_overwrite_source(tmp_path):
    source = tmp_path / "program.pa"
    source.write_text("say 42", encoding="utf-8")
    result = run("nexpro", "compile", source, "-o", source, cwd=tmp_path)
    assert result.returncode == 1
    assert "must differ" in result.stderr
    assert source.read_text(encoding="utf-8") == "say 42"


def test_long_expression(tmp_path):
    source = tmp_path / "long.pa"
    source.write_text("say " + " + ".join(["1"] * 250), encoding="utf-8")
    result = run("nexpro", "compile", source, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    result = run(sys.executable, source.with_suffix(".py"), cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert result.stdout == "250\n"


def test_nested_control_flow_and_booleans(tmp_path):
    source = tmp_path / "control.pa"
    source.write_text(
        """
function find()
    index = 0
    while index < 5
        index = index + 1
        if index == 3
            return index
        end
    end
    return 0
end

if false
else
    say find()
end
while false
    say "unreachable"
end
say false
say 2 + 3 * 4 == 14
say 2 != 3
say 3 > 2
say 2 >= 2
say 3 <= 2
""",
        encoding="utf-8",
    )
    compilation = run("nexpro", "compile", source, cwd=tmp_path)
    assert compilation.returncode == 0, compilation.stderr
    for result in (
        run("nexpro", "run", source, cwd=tmp_path),
        run(sys.executable, source.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == 0, result.stderr
        assert result.stdout == "3\nfalse\ntrue\ntrue\ntrue\ntrue\nfalse\n"


@pytest.mark.parametrize(("example", "input_text", "expected"), [
    ("json_report", '{"name":"Zoë","scores":[70,85,100]}\n', '9.0\n{"name": "Zoë", "average": 85.0}\n'),
    ("clean_names", "  Ada, GRACE, Linus  \n", "ada | grace | linus\n"),
    ("scores", "70\n85\n100\n", "Average\n85.0\nHighest\n100.0\n"),
    ("score_series", "70\n85\n100\n\n", "Average\n85.0\nHighest\n100.0\n"),
    ("score_series", "\n", "No scores\n"),
    ("input", "Ada\n2000\n", "Hello, Ada!\n30\n"),
])
def test_examples_with_input(example, input_text, expected, tmp_path):
    source = EXAMPLES / f"{example}.pa"
    output = tmp_path / "program.py"
    compiled = run("nexpro", "compile", source, "-o", output, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", source, cwd=tmp_path, input_text=input_text),
        run(sys.executable, "-I", "-S", output, cwd=tmp_path, input_text=input_text),
    ):
        assert result.returncode == 0, result.stderr
        assert result.stdout == expected
        assert not result.stderr


@pytest.mark.parametrize(("source_text", "input_text", "code", "expected"), [
    ('say len([]) say "NexPro"[0] say input("Value: ")', '\n', 0, '0\nN\nValue: \n'),
    ('say [1][2]', '', 1, 'list index out of range'),
    ('say 1[0]', '', 1, 'object is not subscriptable'),
    ('say int(input())', 'abc\n', 1, 'invalid literal'),
    ('say input()', '', 1, 'EOF when reading a line'),
])
def test_data_and_input_boundaries(source_text, input_text, code, expected, tmp_path):
    source = tmp_path / "data.pa"
    source.write_text(source_text, encoding="utf-8")
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", source, cwd=tmp_path, input_text=input_text),
        run(sys.executable, "-I", "-S", source.with_suffix(".py"), cwd=tmp_path, input_text=input_text),
    ):
        assert result.returncode == code, result.stderr
        if code == 0:
            assert result.stdout == expected
        else:
            assert expected in result.stderr
            assert "Traceback" not in result.stderr


def test_check_does_not_execute_modules(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text('import "module.pa"\nsay input()\n', encoding="utf-8")
    (tmp_path / "module.pa").write_text("say missing()\n", encoding="utf-8")
    result = run("nexpro", "check", source, cwd=tmp_path, input_text="")
    assert result.returncode == 0, result.stderr
    assert result.stdout == "Syntax OK\n"
    assert not result.stderr


def test_nested_modules_are_included_once_and_compiled_inline(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text(
        'import "math/outer.pa"\nimport "./math/inner.pa"\nsay answer()\n',
        encoding="utf-8",
    )
    modules = tmp_path / "math"
    modules.mkdir()
    (modules / "outer.pa").write_text('import "inner.pa"\n', encoding="utf-8")
    (modules / "inner.pa").write_text(
        'say "loaded"\nfunction answer() return 42 end\n', encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    assert run("nexpro", "run", source, cwd=tmp_path).stdout == "loaded\n42\n"
    (modules / "inner.pa").unlink()
    (modules / "outer.pa").unlink()
    standalone = run(sys.executable, "-I", "-S", source.with_suffix(".py"), cwd=tmp_path)
    assert standalone.returncode == 0, standalone.stderr
    assert standalone.stdout == "loaded\n42\n"


@pytest.mark.parametrize(("entry_text", "module_text", "location", "message", "excerpt"), [
    ('import "missing.pa"', '', 'main.pa', "Cannot read module 'missing.pa'", 'import "missing.pa"\n       ^'),
    ('import "../outside.pa"', '', 'main.pa', "inside the entry directory", 'import "../outside.pa"\n       ^'),
    ('import "module.pa"', 'import "main.pa"', 'module.pa', "Circular import", 'import "main.pa"\n       ^'),
    ('import "module.pa"', 'say @', 'module.pa', "Unknown character", 'say @\n    ^'),
    ('import "module.pa"', 'say (3', 'module.pa', "Expected ')'", 'say (3\n      ^'),
])
def test_import_diagnostics(entry_text, module_text, location, message, excerpt, tmp_path):
    source = tmp_path / "main.pa"
    source.write_text(entry_text, encoding="utf-8")
    (tmp_path / "module.pa").write_text(module_text, encoding="utf-8")
    for command in ("check", "run", "compile"):
        result = run("nexpro", command, source, cwd=tmp_path)
        assert result.returncode == 1
        assert not result.stdout
        assert str(tmp_path / location) in result.stderr
        assert message in result.stderr
        assert excerpt in result.stderr
    assert not source.with_suffix(".py").exists()


def test_compile_cannot_overwrite_an_import(tmp_path):
    source = tmp_path / "main.pa"
    module = tmp_path / "module.pa"
    source.write_text('import "module.pa"', encoding="utf-8")
    module.write_text("say 7", encoding="utf-8")
    result = run("nexpro", "compile", source, "-o", module, cwd=tmp_path)
    assert result.returncode == 1
    assert "Output path must differ" in result.stderr
    assert module.read_text(encoding="utf-8") == "say 7"


def test_nested_break_and_loop_scope(tmp_path):
    source = tmp_path / "loops.pa"
    source.write_text("""
for = 7
break = 8
in = 9
values = []
for letter in "ab"
    for item in [1, 2]
        append(values, letter)
        break
    end
end
for untouched in []
    say untouched
end
say values
say for + break + in
""", encoding="utf-8")
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", source, cwd=tmp_path),
        run(sys.executable, "-I", "-S", source.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == 0, result.stderr
        assert result.stdout == "['a', 'b']\n24\n"


def test_runtime_stack_points_to_imported_source(tmp_path):
    entry = tmp_path / "main.pa"
    module = tmp_path / "math.pa"
    entry.write_text('import "math.pa"\nsay outer()\n', encoding="utf-8")
    module.write_text(
        "function inner()\n    return 1 / 0\nend\n"
        "function outer()\n    return inner()\nend\n",
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", entry, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", entry, cwd=tmp_path),
        run(sys.executable, "-I", "-S", entry.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == 1
        assert result.stderr.splitlines() == [
            "NexPro Runtime Error: division by zero",
            f"  at inner ({module}:2)",
            f"  at outer ({module}:5)",
            f"  at <program> ({entry}:2)",
        ]


def test_short_circuit_precedence_and_continue(tmp_path):
    source = tmp_path / "logic.pa"
    source.write_text("""
say false and missing()
say true or missing()
say not 1 == 1 or false and missing()
say not [] and (true or missing())
continue = 7
say continue
i = 0
while i < 3
    i = i + 1
    if i != 2
        continue
    end
    say i
end
""", encoding="utf-8")
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", source, cwd=tmp_path),
        run(sys.executable, "-I", "-S", source.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == 0, result.stderr
        assert result.stdout == "false\ntrue\nfalse\ntrue\n7\n2\n"


@pytest.mark.parametrize(("source_text", "expected", "code"), [
    (
        'data = {"x": [3], "y": 2, "y": 5}\n'
        'data["x"][0] = 7\n'
        'for key in data say key end\n'
        'say data["x"][0] + data["y"]\n'
        'say len({})',
        'x\ny\n12\n0\n',
        0,
    ),
    ('say {}["missing"]', "'missing'", 1),
    ('say {[]: 1, "unused": missing()}', "unhashable type: 'list'", 1),
    ('text = "x"\ntext[0] = "y"', "does not support item assignment", 1),
])
def test_dictionary_and_item_assignment(source_text, expected, code, tmp_path):
    source = tmp_path / "dict.pa"
    source.write_text(source_text, encoding="utf-8")
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", source, cwd=tmp_path),
        run(sys.executable, "-I", "-S", source.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == code, result.stderr
        if code == 0:
            assert result.stdout == expected
        else:
            assert expected in result.stderr
            assert "Traceback" not in result.stderr


@pytest.mark.parametrize(("code", "expected", "status"), [
    ('say sum([]) say sum([1, -2, 0.5])', '0\n-0.5\n', 0),
    ('say keys({}) say keys({"z": 1, "a": 2})', "[]\n['z', 'a']\n", 0),
    ('say get({"x": 0}, "x", 9) say get({}, "x", 9)', '0\n9\n', 0),
    ('function sum(items) return 9 end say sum([])', '9\n', 0),
    ('say min([])', 'min() requires at least one item', 1),
    ('say max([])', 'max() requires at least one item', 1),
    ('say sum([true])', 'sum() expects a list of numbers', 1),
    ('say min(["2", 3])', 'min() expects a list of numbers', 1),
    ('say max("text")', 'max() expects a list of numbers', 1),
    ('say keys([])', 'keys() expects a dictionary', 1),
    ('say get([], "x", 0)', 'get() expects a dictionary', 1),
    ('say get({}, [], 0)', "unhashable type: 'list'", 1),
    ('say get({}, "x")', 'missing 1 required positional argument', 1),
])
def test_data_builtins(code, expected, status, tmp_path):
    source = tmp_path / "data.pa"
    source.write_text(code, encoding="utf-8")
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", source, cwd=tmp_path),
        run(sys.executable, "-I", "-S", source.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == status, result.stderr
        if status == 0:
            assert result.stdout == expected
            assert not result.stderr
        else:
            assert expected in result.stderr
            assert f"({source}:1)" in result.stderr
            assert "Traceback" not in result.stderr


@pytest.mark.parametrize(("code", "expected", "status"), [
    ('say trim("  NexPro　") say lower("ÉCOLE") say upper("straße")', 'NexPro\nécole\nSTRASSE\n', 0),
    ('say split("", ",") say split(",x,,", ",")', "['']\n['', 'x', '', '']\n", 0),
    ('say join([], ",") say join(["Zo", "ë"], "")', '\nZoë\n', 0),
    ('say split("x", "")', 'non-empty separator', 1),
    ('say split("x", 1)', 'expects a text separator', 1),
    ('say join([1], ",")', 'expects a list of text values', 1),
    ('say join(["x"], 0)', 'expects a text separator', 1),
    ('say trim(1)', 'trim() expects text', 1),
])
def test_text_builtins(code, expected, status, tmp_path):
    source = tmp_path / "text.pa"
    source.write_text(code, encoding="utf-8")
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", source, cwd=tmp_path),
        run(sys.executable, "-I", "-S", source.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == status, result.stderr
        if status == 0:
            assert result.stdout == expected
        else:
            assert expected in result.stderr


def test_check_json_reports_import_diagnostic(tmp_path):
    entry = tmp_path / "main.pa"
    entry.write_text('import "math helpers.pa"\nsay 7\n', encoding="utf-8")
    module = tmp_path / "math helpers.pa"
    module.write_text("say @\n", encoding="utf-8")
    invalid = run("nexpro", "check", "--json", entry, cwd=tmp_path)
    assert invalid.returncode == 1
    assert not invalid.stderr
    assert json.loads(invalid.stdout) == {
        "ok": False,
        "diagnostics": [{
            "message": "Unknown character '@'",
            "filename": str(module),
            "line": 1,
            "column": 5,
        }],
    }
    module.write_text('say "would be printed only when run"\n', encoding="utf-8")
    valid = run("nexpro", "check", "--json", entry, cwd=tmp_path)
    assert valid.returncode == 0
    assert not valid.stderr
    assert json.loads(valid.stdout) == {"ok": True, "diagnostics": []}


def test_run_trace_includes_imported_calls_without_changing_stdout(tmp_path):
    entry = tmp_path / "main.pa"
    entry.write_text('import "math.pa"\nsay twice(3)\n', encoding="utf-8")
    module = tmp_path / "math.pa"
    module.write_text("function twice(n)\n    return n * 2\nend\n", encoding="utf-8")
    result = run("nexpro", "run", "--trace", entry, cwd=tmp_path)
    assert result.returncode == 0
    assert result.stdout == "6\n"
    assert result.stderr.splitlines() == [
        f"[trace] {module}:1 in <program>",
        f"[trace] {entry}:2 in <program>",
        f"[trace] {module}:2 in twice",
    ]
    plain = run("nexpro", "run", entry, cwd=tmp_path)
    assert plain.stdout == result.stdout
    assert not plain.stderr


def test_module_cache_initializes_aliases_once_without_global_leaks(tmp_path):
    module = tmp_path / "module.pa"
    module.write_text('say "loaded"\nvalue = 9\nfunction get_value() return value end\n', encoding="utf-8")
    entry = tmp_path / "main.pa"
    entry.write_text('value = 3\nimport "module.pa" as first\nimport "./module.pa" as second\nsay value\nsay second.get_value()\n', encoding="utf-8")
    compiled = run("nexpro", "compile", entry, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", entry, cwd=tmp_path),
        run(sys.executable, "-I", "-S", entry.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == 0, result.stderr
        assert result.stdout == "loaded\n3\n9\n"


@pytest.mark.parametrize(("code", "message"), [
    ("say range(1, 3, 0)", "must not be zero"),
    ("say [1, 2][::0]", "slice step cannot be zero"),
    ('import "std/math" as math\nsay math.sqrt(-1)', "math domain error"),
    ('import "std/json" as json\nsay json.parse("NaN")', "Invalid JSON constant"),
])
def test_new_language_errors_match_backends(code, message, tmp_path):
    entry = tmp_path / "main.pa"
    entry.write_text(code, encoding="utf-8")
    compiled = run("nexpro", "compile", entry, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", entry, cwd=tmp_path),
        run(sys.executable, "-I", "-S", entry.with_suffix(".py"), cwd=tmp_path),
    ):
        assert result.returncode == 1
        assert message in result.stderr
        assert str(entry) in result.stderr


def test_project_upgrade_flow(tmp_path):
    project = tmp_path / "report"
    created = run("nexpro", "init", project, cwd=tmp_path)
    assert created.returncode == 0, created.stderr
    source = project / "main.pa"
    source.write_text(
        'import "std/json" as json\nimport "math.pa" as math\nsay math.total(json.parse(input())["scores"])\n',
        encoding="utf-8",
    )
    (project / "math.pa").write_text("function total(scores) return sum(scores) end\n", encoding="utf-8")
    tests = project / "tests"
    tests.mkdir()
    sample = tests / "test_report.pa"
    sample.write_text('import "../math.pa" as math\nassert math.total([1, 2]) == 4\n', encoding="utf-8")
    failure = run("nexpro", "test", cwd=tests)
    assert failure.returncode == 1
    assert "Assertion failed" in failure.stderr
    assert f"{sample.resolve()}:2" in failure.stderr
    sample.write_text('import "../math.pa" as math\nassert math.total([1, 2]) == 3\n', encoding="utf-8")
    passed = run("nexpro", "test", cwd=project)
    assert passed.returncode == 0, passed.stderr
    assert "1 passed, 0 failed" in passed.stdout
    check = run("nexpro", "check", "--json", cwd=project)
    assert json.loads(check.stdout) == {"ok": True, "diagnostics": []}
    compiled = run("nexpro", "compile", cwd=project)
    assert compiled.returncode == 0, compiled.stderr
    for result in (
        run("nexpro", "run", cwd=project, input_text='{"scores":[1,2]}\n'),
        run(sys.executable, "-I", "-S", source.with_suffix(".py"), cwd=project, input_text='{"scores":[1,2]}\n'),
    ):
        assert result.returncode == 0, result.stderr
        assert result.stdout == "3\n"
    existing = run("nexpro", "init", project, cwd=tmp_path)
    assert existing.returncode == 1
    assert 'import "std/json"' in source.read_text(encoding="utf-8")


@pytest.mark.parametrize(("bill", "people", "expected"), [
    ("10.00", "3", {"total_cents": 1000, "base_cents": 333, "base_people": 2,
                    "extra_cents": 334, "extra_people": 1}),
    ("2.5", "2", {"total_cents": 250, "base_cents": 125, "base_people": 2,
                 "extra_cents": 126, "extra_people": 0}),
    ("0.01", "4", {"total_cents": 1, "base_cents": 0, "base_people": 3,
                  "extra_cents": 1, "extra_people": 1}),
    ("1.234", "3", {"error": "Enter a non-negative bill with at most two decimal places."}),
    ("10", "0", {"error": "Enter a whole number of people from 1 to 1,000."}),
])
def test_bill_splitter_example(bill, people, expected, tmp_path):
    source = EXAMPLES.parent / "projects" / "bill-splitter" / "main.pa"
    stdin = json.dumps({"bill": bill, "people": people}) + "\n"
    compiled = tmp_path / "bill.py"
    result = run("nexpro", "compile", source, "-o", compiled, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", compiled)):
        result = run(*args, cwd=tmp_path, input_text=stdin)
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout) == expected


def test_project_packages_named_cases_and_standalone_compilation(tmp_path):
    repo = Path(__file__).resolve().parents[1]
    examples = repo / "examples" / "project-workflow"
    tool = examples / "invoice-tool"
    check = examples / "invoice-check"
    result = run("nexpro", "deps", cwd=tool)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)[""]["rules"]["path"].endswith("/invoice.pa")
    for directory in (tool, check):
        result = run("nexpro", "test", cwd=directory)
        assert result.returncode == 0, result.stderr
        assert "PASS " in result.stdout
    bundle = run("nexpro", "bundle", cwd=tool)
    assert bundle.returncode == 0, bundle.stderr
    payload = json.loads(bundle.stdout)
    assert payload["project"]["entry"] == "main.pa"
    assert len(payload["project"]["cases"]) == 2
    assert any(name.endswith("/invoice.pa") for name in payload["modules"])
    path = tmp_path / "invoice.py"
    result = run("nexpro", "compile", "-o", str(path), cwd=tool)
    assert result.returncode == 0, result.stderr
    case = payload["project"]["cases"][0]
    compiled = subprocess.run([sys.executable, "-I", "-S", str(path)], input=case["input"], capture_output=True, text=True)
    assert compiled.returncode == 0 and compiled.stdout == case["expected"]


def test_deps_reports_missing_and_circular_packages(tmp_path):
    app = tmp_path / "app"
    rules = tmp_path / "rules"
    app.mkdir()
    (app / "nexpro.toml").write_text('[project]\nentry = "main.pa"\n[dependencies]\nrules = "../rules"\n')
    missing = run("nexpro", "deps", cwd=app)
    assert missing.returncode == 1
    assert "Missing local package 'rules'" in missing.stderr
    rules.mkdir()
    (rules / "nexpro.toml").write_text('[project]\nentry = "main.pa"\n[dependencies]\napp = "../app"\n')
    (rules / "main.pa").write_text('say 1\n')
    cycle = run("nexpro", "deps", cwd=app)
    assert cycle.returncode == 1
    assert "Circular package dependency" in cycle.stderr


def test_named_cases_show_failures_and_continue(tmp_path):
    (tmp_path / "main.pa").write_text("say input()\n")
    (tmp_path / "nexpro.toml").write_text(
        '[project]\nentry = "main.pa"\n[cases.wrong]\ninput = "A"\nstdout = "B\\n"\n'
        '[cases.right]\ninput = "C"\nstdout = "C\\n"\n'
    )
    result = run("nexpro", "test", cwd=tmp_path)
    assert result.returncode == 1
    assert "FAIL wrong" in result.stderr and "Expected:" in result.stderr
    assert "PASS right" in result.stdout
    assert "1 passed, 1 failed" in result.stdout


def test_check_project_reports_independent_source_errors(tmp_path):
    (tmp_path / "nexpro.toml").write_text('[project]\nentry = "main.pa"\n', encoding="utf-8")
    (tmp_path / "main.pa").write_text('import "missing.pa" as missing\n', encoding="utf-8")
    tests = tmp_path / "tests"
    tests.mkdir()
    (tests / "test_export.pa").write_text("export missing\n", encoding="utf-8")
    result = run("nexpro", "check", "--project", "--json", cwd=tmp_path)
    assert result.returncode == 1 and not result.stderr
    problems = json.loads(result.stdout)["diagnostics"]
    assert [(Path(item["filename"]).name, item["line"]) for item in problems] == [
        ("main.pa", 1), ("test_export.pa", 1),
    ]
    assert all(item["hint"] for item in problems)


def test_named_runtime_failure_preserves_output_and_cross_module_stack(tmp_path):
    (tmp_path / "nexpro.toml").write_text(
        '[project]\nentry = "main.pa"\n[cases.problem]\nstdout = "ready\\n42\\n"\n',
        encoding="utf-8",
    )
    (tmp_path / "main.pa").write_text(
        'import "logic.pa" as logic\nsay "ready"\nsay logic.answer()\n', encoding="utf-8",
    )
    (tmp_path / "logic.pa").write_text(
        'export answer\nfunction answer()\n    return 1 / 0\nend\n', encoding="utf-8",
    )
    result = run("nexpro", "test", cwd=tmp_path)
    assert result.returncode == 1
    assert "Expected: 'ready\\n42\\n'" in result.stderr
    assert "Actual:   'ready\\n'" in result.stderr
    assert "NexPro Runtime Error: division by zero" in result.stderr
    assert "at answer" in result.stderr and "logic.pa:3" in result.stderr
    assert "at <program>" in result.stderr and "main.pa:3" in result.stderr
    assert "Recent statements" in result.stderr


def test_csv_validate_recovers_rows_with_physical_line_numbers(tmp_path):
    source = tmp_path / "validate.pa"
    source.write_text(
        'import "std/csv" as csv\nimport "std/json" as json\n'
        'say json.stringify(csv.validate(json.parse(input()), {"sku": "text", "quantity": "nonnegative_integer"}))\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    stdin = json.dumps('sku,quantity\n"A\n1",2\nB,-1\nC\nD,4\n') + "\n"
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        result = run(*args, cwd=tmp_path, input_text=stdin)
        assert result.returncode == 0, result.stderr
        report = json.loads(result.stdout)
        assert report["complete"] is True
        assert report["rows"] == [{"sku": "A\n1", "quantity": 2}, {"sku": "D", "quantity": 4}]
        assert (report["accepted"], report["rejected"]) == (2, 2)
        assert [(issue["line"], issue["column"]) for issue in report["issues"]] == [(4, "quantity"), (5, None)]


def test_local_package_versions_are_checked_on_every_dependency_edge(tmp_path):
    app = tmp_path / "app"
    package = tmp_path / "rules"
    app.mkdir()
    package.mkdir()
    (app / "main.pa").write_text('import "pkg/rules" as rules\nsay rules.value()\n', encoding="utf-8")
    (package / "main.pa").write_text("function value()\n    return 7\nend\n", encoding="utf-8")
    (package / "nexpro.toml").write_text('[project]\nentry = "main.pa"\nversion = "1.10.0"\n', encoding="utf-8")
    manifest = app / "nexpro.toml"
    base = '[project]\nentry = "main.pa"\n[dependencies]\nrules = {path = "../rules", version = ">=1.2.0,<2.0.0"}\n'
    manifest.write_text(base, encoding="utf-8")

    resolved = run("nexpro", "deps", cwd=app)
    assert resolved.returncode == 0, resolved.stderr
    rule = json.loads(resolved.stdout)[""]["rules"]
    assert rule == {"path": (package / "main.pa").as_posix(), "version": "1.10.0", "requires": ">=1.2.0,<2.0.0"}
    paths = run("nexpro", "deps", "--paths", cwd=app)
    assert paths.returncode == 0 and json.loads(paths.stdout)[""]["rules"] == rule["path"]

    manifest.write_text(base + 'different = {path = "../rules", version = "2.0.0"}\n', encoding="utf-8")
    conflict = run("nexpro", "check", "--project", "--json", cwd=app)
    assert conflict.returncode == 1 and not conflict.stderr
    problem = json.loads(conflict.stdout)["diagnostics"][0]
    assert Path(problem["filename"]) == manifest
    assert "different" in problem["message"] and "requires 2.0.0; found 1.10.0" in problem["message"]

    (package / "nexpro.toml").write_text('[project]\nentry = "main.pa"\n', encoding="utf-8")
    conflict = run("nexpro", "bundle", cwd=app)
    assert conflict.returncode == 1 and "unversioned package" in conflict.stderr


def test_csv_collection_callbacks_in_both_execution_modes(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text(
        'import "rules.pa" as rules\nimport "std/list" as lists\nimport "std/dict" as dict\n'
        'import "std/csv" as csv\nimport "std/json" as json\n'
        'function apply(operation, row)\n    return operation(row)\nend\n'
        'rows = csv.validate("sku,quantity\\nA,2\\nB,-1\\nC,0\\nD,4\\n",'
        ' {"sku": "text", "quantity": "nonnegative_integer"})["rows"]\n'
        'kept = lists.filter(rows, rules.in_stock)\n'
        'say json.stringify(lists.map(kept, rules.sku))\n'
        'say json.stringify(lists.find(rows, rules.in_stock))\n'
        'say json.stringify(apply(rules.sku, rows[0]))\n'
        'say json.stringify(dict.values({"a": 1, "b": 2}))\n'
        'say json.stringify(dict.items({"a": 1, "b": 2}))\n',
        encoding="utf-8",
    )
    (tmp_path / "rules.pa").write_text(
        'export in_stock, sku\nfunction in_stock(row)\n    return row["quantity"] > 0\nend\n'
        'function sku(row)\n    return row["sku"]\nend\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        assert [json.loads(line) for line in outcome.stdout.splitlines()] == [
            ["A", "D"], {"sku": "A", "quantity": 2}, "A", [1, 2], [["a", 1], ["b", 2]],
        ]


def test_coalesce_is_lazy_and_only_treats_direct_missing_dict_keys_as_null(tmp_path):
    source = tmp_path / "defaults.pa"
    source.write_text(
        'import "std/json" as json\n'
        'settings = {"zero": 0, "off": false, "empty": "", "unset": null}\n'
        'say json.stringify([settings["zero"] ?? (1 / 0), settings["off"] ?? true, '
        'settings["empty"] ?? "fallback", settings["missing"] ?? settings["unset"] ?? 7])\n'
        'try\n    say [][0] ?? 9\ncatch (error)\n    say error["code"]\nend\n'
        'try\n    say settings["missing"]["nested"] ?? 9\ncatch (error)\n    say error["code"]\nend\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        data, *errors = outcome.stdout.splitlines()
        assert json.loads(data) == [0, False, "", 7]
        assert errors == ["invalid_index", "missing_key"]


def test_typed_function_boundaries_in_both_execution_modes(tmp_path):
    source = tmp_path / "typed.pa"
    (tmp_path / "items.pa").write_text(
        'export Item\nrecord Item(quantity: integer)\n', encoding="utf-8",
    )
    source.write_text(
        'import "items.pa" as items\n'
        'function total(item: items.Item, unit_price: integer = 3) -> integer\n'
        '    return item.quantity * unit_price\nend\n'
        'function broken() -> integer\n    try\n        return false\n'
        '    catch (error)\n        return 42\n    end\nend\n'
        'function implicit() -> null\nend\n'
        'say total(items.Item(2))\nsay total(unit_price = 4, item = items.Item(3))\n'
        'assert implicit() == null\n'
        'try\n    say total(items.Item(2), true)\n'
        'catch (error)\n    say error["code"]\n    say error["details"]["parameter"]\nend\n'
        'record Item(quantity: integer)\n'
        'try\n    say total(Item(2))\ncatch (error)\n    say error["code"]\nend\n'
        'try\n    broken()\ncatch (error)\n    say error["code"]\nend\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        assert outcome.stdout.splitlines() == [
            "6", "12", "function_parameter_type", "unit_price", "function_parameter_type", "function_return_type",
        ]


def test_list_aggregation_order_and_empty_inputs_in_both_execution_modes(tmp_path):
    source = tmp_path / "aggregate.pa"
    source.write_text(
        'import "std/list" as lists\nimport "std/dict" as dict\nimport "std/json" as json\n'
        'function group(row: list) -> string\n    return row[0]\nend\n'
        'function quantity(row: list) -> integer\n    return row[1]\nend\n'
        'function add(total: integer, row: list) -> integer\n    return total + row[1]\nend\n'
        'rows = [["b", 4], ["a", 2], ["c", 4], ["b", 1]]\n'
        'say json.stringify(dict.items(lists.group_by(rows, group)))\n'
        'say json.stringify(lists.sort_by(rows, quantity))\n'
        'say json.stringify(lists.sort_by(rows, quantity, true))\n'
        'say json.stringify(rows)\n'
        'say lists.reduce(rows, add, 10)\n'
        'say json.stringify([lists.group_by([], group), lists.sort_by([], quantity), '
        'lists.reduce([], add, 3), lists.find([], group)])\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        assert [json.loads(line) for line in outcome.stdout.splitlines()] == [
            [["b", [["b", 4], ["b", 1]]], ["a", [["a", 2]]], ["c", [["c", 4]]]],
            [["b", 1], ["a", 2], ["b", 4], ["c", 4]],
            [["b", 4], ["c", 4], ["a", 2], ["b", 1]],
            [["b", 4], ["a", 2], ["c", 4], ["b", 1]],
            21,
            [{}, [], 3, None],
        ]


def test_nullable_fields_and_function_defaults_in_both_execution_modes(tmp_path):
    source = tmp_path / "main.pa"
    (tmp_path / "invoice.pa").write_text(
        (EXAMPLES / "project-workflow/invoice-rules/invoice.pa").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    source.write_text(
        'import "invoice.pa" as rules\nimport "std/record" as records\n'
        'record Order(invoice: rules.Invoice? = null)\n'
        'function optional(discount: integer? = 5) -> integer?\n    return discount\nend\n'
        'say rules.calculate("A", 100).amount_cents\n'
        'say rules.calculate("A", 100, 0).amount_cents\n'
        'say rules.calculate("A", 100, null).amount_cents\n'
        'say rules.calculate("A", 100, 10).amount_cents\n'
        'say optional()\nsay optional(null)\nsay optional(0)\n'
        'order = Order()\nsay order.invoice\n'
        'order = records.from_dict("Order", {"invoice": {"number": "A", "amount_cents": 30}})\n'
        'say order.invoice.amount_cents\norder.invoice = null\nsay order.invoice\n'
        'try\n    rules.calculate("A", 100, "10")\n'
        'catch (error)\n    say error["details"]["expected"]\nend\n'
        'try\n    order.invoice = "bad"\n'
        'catch (error)\n    say error["code"]\nend\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        assert outcome.stdout.splitlines() == [
            "100", "100", "100", "90", "5", "null", "0",
            "null", "30", "null", "integer?", "record_field_type",
        ]


def test_safe_number_parsing_in_both_execution_modes(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text(
        'import "std/text" as text\nimport "std/csv" as csv\nimport "std/json" as json\n'
        'row = csv.parse("discount,price\\nbad,0\\n")[0]\n'
        'say json.stringify([text.parse_int(row["discount"]) ?? 5, text.parse_int(row["price"]) ?? 7, '
        'text.parse_int("  +12  "), text.parse_int("0x10"), text.parse_int("1_000"), text.parse_int("3.5"), '
        'text.parse_float(" -.5e2 "), text.parse_float("2."), text.parse_float("NaN"), '
        'text.parse_float("1e999"), text.parse_float("1e"), text.parse_float("")])\n'
        'try\n    say text.parse_int(3)\ncatch (error)\n    say error["code"]\nend\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        data, error = outcome.stdout.splitlines()
        assert json.loads(data) == [5, 0, 12, None, None, None, -50.0, 2.0, None, None, None, None]
        assert error == "invalid_type"


def test_anonymous_function_callbacks_and_closures_in_both_execution_modes(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text(
        'import "std/list" as lists\nimport "std/text" as text\nimport "std/json" as json\n'
        'function threshold(minimum: integer?)\n'
        '    cutoff = minimum ?? 2\n'
        '    select = |row| (text.parse_int(row["qty"]) ?? 0) >= cutoff\n'
        '    cutoff = cutoff + 1\n    return select\nend\n'
        'rows = [{"qty": "5"}, {"qty": "bad"}, {"qty": "3"}, {"qty": "2"}]\n'
        'kept = lists.filter(rows, threshold(null))\n'
        'ordered = lists.sort_by(kept, |row| text.parse_int(row["qty"]))\n'
        'say json.stringify(lists.map(ordered, |row| row["qty"]))\n'
        'say lists.reduce(ordered, |total, row| total + text.parse_int(row["qty"]), 0)\n'
        'factory = |x| |y| x + y\nplus_two = factory(2)\nsay plus_two(y = 5)\n'
        'zero = || 0\nsay zero()\n'
        'try\n    plus_two()\ncatch (error)\n    say error["message"]\nend\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        data, total, closure, zero, error = outcome.stdout.splitlines()
        assert json.loads(data) == ["3", "5"]
        assert (total, closure, zero) == ("8", "7", "0")
        assert error == "Function '<lambda>' expects 1 argument(s), got 0"

    source.write_text("select = |row, row| row\n", encoding="utf-8")
    checked = run("nexpro", "check", source, cwd=tmp_path)
    assert checked.returncode == 1
    assert "Duplicate parameter 'row'" in checked.stderr


def test_typed_collections_report_failing_elements_in_both_execution_modes(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text(
        'record Invoice(amount: integer)\n'
        'record Ledger(counts: dictionary[string, list[integer?]]? = null)\n'
        'function total(invoices: list[Invoice]) -> integer\n'
        '    result = 0\n    for invoice in invoices\n'
        '        result = result + invoice.amount\n    end\n    return result\nend\n'
        'function broken() -> list[integer]\n    return [false]\nend\n'
        'say total([])\nsay total([Invoice(4), Invoice(3)])\n'
        'ledger = Ledger()\nledger.counts = {"A": [1, null]}\n'
        'try\n    say total([Invoice(4), 3])\n'
        'catch (error)\n    say error["details"]["path"]\nend\n'
        'try\n    ledger.counts = {"A": [1, "bad"]}\n'
        'catch (error)\n    say error["details"]["path"]\nend\n'
        'try\n    ledger.counts = {2: []}\n'
        'catch (error)\n    say error["details"]["path"]\nend\n'
        'try\n    broken()\ncatch (error)\n    say error["details"]["path"]\nend\n'
        'say ledger.counts["A"][0]\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        assert outcome.stdout.splitlines() == [
            "0", "7", "invoices[1]", "counts['A'][1]", "counts[2].key", "return[0]", "1",
        ]


def test_optional_access_short_circuits_only_the_guarded_step(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text(
        'record Customer(name: string)\nrecord Invoice(customer: Customer? = null)\n'
        'say Invoice().customer?.name ?? "guest"\n'
        'say Invoice(Customer("Ada")).customer?.name\n'
        'say null?[1 / 0] ?? "skipped"\nsay {"A": 0}?["A"] ?? 4\n'
        'say {}?["unknown"]\nsay [2]?[9]\nsay [2]?[-1]\n'
        'try\n    say {}?[1 / 0]\ncatch (error)\n    say error["code"]\nend\n'
        'try\n    say Invoice().customer?.name.field\n'
        'catch (error)\n    say error["code"]\nend\n'
        'try\n    say [2]?["wrong"]\ncatch (error)\n    say error["code"]\nend\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        assert outcome.stdout.splitlines() == [
            "guest", "Ada", "skipped", "0", "null", "null", "2",
            "division_by_zero", "invalid_type", "invalid_type",
        ]
    source.write_text("invoice.customer?.name = 1\n", encoding="utf-8")
    checked = run("nexpro", "check", source, cwd=tmp_path)
    assert checked.returncode == 1
    assert "Optional access cannot be an assignment target" in checked.stderr


def test_list_comprehensions_filter_and_keep_scopes_separate(tmp_path):
    source = tmp_path / "main.pa"
    source.write_text(
        'import "std/json" as json\nimport "std/list" as lists\n'
        'record Stock(sku: string, quantity: integer)\n'
        'function shortages(rows: list[Stock], minimum: integer) -> list[string]\n'
        '    return [row.sku for row in rows if row.quantity < minimum]\nend\n'
        'row = "outer"\n'
        'say json.stringify(shortages([Stock("A", 1), Stock("B", 9), Stock("C", 2)], 3))\n'
        'say json.stringify([[x + y for y in [1, 2]] for x in [10, 20]])\n'
        'say json.stringify([1 / x for x in [0] if x != 0])\n'
        'callbacks = [|| x for x in [2, 3]]\n'
        'say json.stringify(lists.map(callbacks, |callback| callback()))\n'
        'try\n    say [1 / row for row in [0]]\n'
        'catch (error)\n    say error["code"]\nend\nsay row\n'
        'say json.stringify([key for key in {"A": 1, "B": 2}])\n',
        encoding="utf-8",
    )
    compiled = run("nexpro", "compile", source, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    for args in (("nexpro", "run", source), (sys.executable, "-I", "-S", source.with_suffix(".py"))):
        outcome = run(*args, cwd=tmp_path)
        assert outcome.returncode == 0, outcome.stderr
        short, nested, filtered, callbacks, error, outer, keys = outcome.stdout.splitlines()
        assert [json.loads(line) for line in (short, nested, filtered, callbacks, keys)] == [
            ["A", "C"], [[11, 12], [21, 22]], [], [2, 3], ["A", "B"],
        ]
        assert (error, outer) == ("division_by_zero", "outer")


def test_supplier_reconciliation_in_both_execution_modes(tmp_path):
    example = EXAMPLES / "supplier-reconciliation"
    output = tmp_path / "supplier.py"
    compiled = run("nexpro", "compile", example / "main.pa", "-o", output, cwd=tmp_path)
    assert compiled.returncode == 0, compiled.stderr
    payload = (example / "sample.json").read_text(encoding="utf-8")
    for args in (("nexpro", "run", example / "main.pa"), (sys.executable, "-I", "-S", output)):
        result = run(*args, cwd=tmp_path, input_text=payload)
        assert result.returncode == 0, result.stderr
        assert json.loads(result.stdout) == {
            "accepted": ["I1", "C1", "I2"],
            "rejected": [
                "Line 6: Expected a nonnegative integer.",
                "E2: Expected finite decimal text.",
                "D1: Duplicate supplier ID.",
                "D1: Duplicate supplier ID.",
            ],
            "unmatched": ["Z"],
            "overdue": ["I1: 4 days overdue, stock 12", "I2: 1 days overdue, stock 0"],
            "exact_total": "2.75",
        }

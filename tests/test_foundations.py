import os
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import pytest

from nexpro.cli import main
from nexpro.standard import _add_duration, _calendar_add, _duration, _local_datetime, _zoned_datetime


EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "language-foundations"


def parity(tmp_path, source, expected, args=(), stdin=""):
    compiled = tmp_path / "compiled.py"
    assert main(["check", "--types", str(source)]) == 0
    assert main(["compile", str(source), "-o", str(compiled)]) == 0
    for command in ([sys.executable, "-m", "nexpro.cli", "run", str(source)],
                    [sys.executable, "-I", "-S", str(compiled)]):
        result = subprocess.run([*command, "--", *args], check=True, capture_output=True,
                                text=True, encoding="utf-8", input=stdin,
                                env={**os.environ, "PYTHONUTF8": "1"})
        assert result.stdout == expected


@pytest.mark.parametrize(("name", "expected", "args", "stdin"), [
    ("guess", "Higher\nCorrect\n", ("9",), "8\n9\n"),
    ("board", "XXX\nOO.\n...\n", (), ""),
    ("bank", "102.00\n", (), ""),
    ("employees", "Fari, Nila\n", (), ""),
])
def test_foundation_examples(tmp_path, name, expected, args, stdin):
    parity(tmp_path, EXAMPLES / (name + ".pa"), expected, args, stdin)


def test_runtime_contracts(tmp_path):
    program = tmp_path / "contracts.pa"
    program.write_text('''import "std/array" as arrays
import "std/text" as text
import "std/regex" as regex
import "std/error" as errors
import "std/time" as clock
import "std/date" as dates
import "std/optional" as optional
import "std/stream" as streams

function dynamic_value()
    return "wrong"
end

grid = arrays.new([1, 2], "integer")
read_only = arrays.read_only(grid)
try
    grid[0] = dynamic_value()
catch (error)
    say error["code"]
end
try
    read_only[0] = 3
catch (error)
    say error["code"]
end
say grid[0]
builder = text.builder("বাংলা")
text.append(builder, "🙂")
say text.build(builder)
say regex.search("([a-z]+)([0-9]+)", "id42")["groups"][1]
say regex.replace("[0-9]+", "#", "id42")
try
    try
        throw "bad_source", "source"
    catch (cause)
        errors.raise_from("report", "Report failed", cause)
    end
catch (error)
    say error["details"]["cause"]["code"]
end
say clock.format(clock.add_period(dates.parse("2024-01-31"), 1))
utc = clock.zone(clock.local_datetime("2024-02-29T11:30"), "UTC")
say clock.format(clock.add_duration(utc, clock.duration(1800)))
say optional.map(3, |value| value * 2)
say optional.or_else(null, 8)
say len(streams.collect(streams.take(streams.map([1, 2], |value| value / (2 - value)), 1)))
''', encoding="utf-8")
    parity(tmp_path, program, "array_element_type\nread_only_array\n1\nবাংলা🙂\n42\nid#\n"
           "bad_source\n2024-02-29\n2024-02-29T12:00:00+00:00\n6\n8\n1\n")


def test_daylight_saving_distinguishes_period_and_duration():
    try:
        zone = ZoneInfo("America/New_York").key
    except ZoneInfoNotFoundError:
        pytest.skip("IANA time-zone database is unavailable")
    before = _zoned_datetime(_local_datetime("2024-03-09T12:00"), zone)
    assert _calendar_add(before, 0, 1).hour == 12
    assert _add_duration(before, _duration(86400)).hour == 13
    with pytest.raises(ValueError, match="skipped"):
        _zoned_datetime(_local_datetime("2024-03-10T02:30"), zone)
    with pytest.raises(ValueError, match="repeated"):
        _zoned_datetime(_local_datetime("2024-11-03T01:30"), zone)


def test_constants_and_static_collection_diagnostics(tmp_path, capsys):
    program = tmp_path / "constants.pa"
    program.write_text('''import "std/array" as arrays
const rates: array = arrays.new([2], "integer")
rates[0] = 3
say rates[0]
''', encoding="utf-8")
    parity(tmp_path, program, "3\n")
    with program.open("a", encoding="utf-8") as stream:
        stream.write('rates[0] = "bad"\nrates = arrays.new([])\n')
    assert main(["check", "--types", "--json", str(program)]) == 1
    output = capsys.readouterr().out
    assert "expects integer, got string" in output
    assert "cannot be reassigned" in output

    program.write_text('''const amount: integer = 1
try
    amount = 2
catch (error)
    say error["code"]
end
say amount
''', encoding="utf-8")
    compiled = tmp_path / "compiled.py"
    assert main(["compile", str(program), "-o", str(compiled)]) == 0
    for command in ([sys.executable, "-m", "nexpro.cli", "run", str(program)],
                    [sys.executable, "-I", "-S", str(compiled)]):
        result = subprocess.run(command, check=True, text=True, capture_output=True)
        assert result.stdout == "constant_assignment\n1\n"

"""Regression coverage for typed bindings, inference, and module visibility."""

import json
import subprocess
import sys

from nexpro.cli import main


def source(tmp_path, text, name="main.pa"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def both_modes(tmp_path, path, expected):
    compiled = tmp_path / "generated.py"
    assert main(["compile", str(path), "-o", str(compiled)]) == 0
    for command in ([sys.executable, "-m", "nexpro.cli", "run", str(path)],
                    [sys.executable, "-I", "-S", str(compiled)]):
        result = subprocess.run(command, text=True, capture_output=True, check=True)
        assert result.stdout == expected


def test_checker_catches_three_planned_errors_without_running(tmp_path, capsys):
    path = source(tmp_path, """record Customer(name: string)
function total(amount: decimal) -> decimal
    return amount
end
function label(customer: Customer?) -> string
    return customer.name
end
let quantity: integer = 3
quantity = "bad"
say total("12")
say "never executed"
""")
    assert main(["check", str(path)]) == 0
    assert capsys.readouterr().out == "Syntax OK\n"
    assert main(["check", "--types", "--json", str(path)]) == 1
    output = json.loads(capsys.readouterr().out)
    assert not output["ok"]
    diagnostics = output["diagnostics"]
    assert [item["line"] for item in diagnostics] == [6, 9, 10]
    assert all(item["filename"] == str(path) for item in diagnostics)
    assert "Nullable value" in diagnostics[0]["message"]
    assert "expects integer, got string" in diagnostics[1]["message"]
    assert "expects decimal, got string" in diagnostics[2]["message"]


def test_guards_generic_returns_and_scoped_runtime_assignments(tmp_path, capsys):
    path = source(tmp_path, """import "std/decimal" as money
record Customer(name: string)
function label(customer: Customer?) -> string
    if customer == null
        return "guest"
    end
    return customer.name
end
function first[T](items: list[T]) -> T?
    let result: T? = items?[0]
    return result
end
function decimal_text(amount: decimal?) -> string
    if amount != null
        return money.format(amount)
    end
    return "none"
end
let quantity: integer = 3
say label(null)
say label(Customer("Ada"))
say first([1, 2])
say first(["A"])
say first([])
say decimal_text(money.parse("2.00"))
say decimal_text(null)
""")
    assert main(["check", "--types", str(path)]) == 0
    capsys.readouterr()
    both_modes(tmp_path, path, "guest\nAda\n1\nA\nnull\n2.00\nnone\n")
    with path.open("a", encoding="utf-8") as stream:
        stream.write('''try
    quantity = "bad"
catch (error)
    say error["code"]
end
try
    first([1, "mixed"])
catch (error)
    say error["details"]["path"]
end
say quantity
''')
    both_modes(tmp_path, path, "guest\nAda\n1\nA\nnull\n2.00\nnone\nvariable_type\nitems[1]\n3\n")


def test_typed_interface_signatures_and_nullable_equivalence(tmp_path, capsys):
    path = source(tmp_path, """interface Pricing
    method total(units: integer) -> integer?
end
class Fixed implements Pricing
    function total(self, units: integer) -> integer | null
        return units * 3
    end
end
function report(pricing: Pricing)
    say pricing.total(4)
end
report(Fixed())
""")
    assert main(["check", "--types", str(path)]) == 0
    both_modes(tmp_path, path, "12\n")
    path.write_text(path.read_text().replace("-> integer | null", "-> string").replace("return units * 3", 'return "wrong"'),
                    encoding="utf-8")
    capsys.readouterr()
    assert main(["check", "--types", str(path)]) == 1
    assert "does not match interface 'Pricing'" in capsys.readouterr().err
    compiled = tmp_path / "bad.py"
    assert main(["compile", str(path), "-o", str(compiled)]) == 0
    for command in ([sys.executable, "-m", "nexpro.cli", "run", str(path)],
                    [sys.executable, "-I", "-S", str(compiled)]):
        result = subprocess.run(command, text=True, capture_output=True)
        assert result.returncode == 1 and "does not match interface 'Pricing'" in result.stderr


def test_package_exports_preserve_nominal_types_and_enum_exhaustiveness(tmp_path, capsys):
    package = tmp_path / "terms"
    package.mkdir()
    (package / "nexpro.toml").write_text('[project]\nentry = "main.pa"\nversion = "1.0.0"\n', encoding="utf-8")
    source(package, """export Status, find
enum Status
    variant Open
    variant Paid
end
function find(id: integer) -> Status
    if id > 0
        return Status.Open
    end
    return Status.Paid
end
""")
    app = tmp_path / "app"
    app.mkdir()
    (app / "nexpro.toml").write_text(
        '[project]\nentry = "main.pa"\n[dependencies]\nterms = {path = "../terms", version = "1.0.0"}\n',
        encoding="utf-8",
    )
    path = source(app, """import "pkg/terms" as terms
function render(state: terms.Status?) -> string
    match state
        case value terms.Status.Open
            return "open"
        case value terms.Status.Paid
            return "paid"
        case value null
            return "unknown"
    end
end
say render(terms.find(2))
""")
    assert main(["check", "--types", str(path)]) == 0
    both_modes(tmp_path, path, "open\n")
    text = path.read_text().replace('        case value terms.Status.Paid\n            return "paid"\n', "")
    path.write_text(text.replace("terms.find(2)", 'terms.find("2")'), encoding="utf-8")
    capsys.readouterr()
    assert main(["check", "--types", str(path)]) == 1
    messages = capsys.readouterr().err
    assert "Non-exhaustive enum match; missing Status.Paid" in messages
    assert "Argument 'id' of 'find' expects integer, got string" in messages

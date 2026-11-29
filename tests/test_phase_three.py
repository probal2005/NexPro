"""Interoperability coverage through interpreter and standalone Python."""

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

from nexpro.cli import main


ROOT = Path(__file__).resolve().parents[1]
ENV = {**os.environ, "MPLBACKEND": "Agg", "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
       "TF_NUM_INTEROP_THREADS": "1", "TF_NUM_INTRAOP_THREADS": "1", "TF_CPP_MIN_LOG_LEVEL": "2"}


def runtimes(tmp_path, source, expected, flags=("--allow-python",)):
    original = tmp_path / "sample.pa"
    output = tmp_path / "compiled.py"
    original.write_text(source, encoding="utf-8")
    assert main(["compile", str(original), "-o", str(output)]) == 0
    assert "from nexpro." not in output.read_text(encoding="utf-8")
    commands = ([sys.executable, "-m", "nexpro.cli", "run", str(original)], [sys.executable, str(output)])
    for command in commands:
        result = subprocess.run([*command, *flags], capture_output=True, text=True, env=ENV, timeout=120)
        assert result.returncode == 0, result.stderr
        assert result.stdout == expected


def require(*modules):
    for name in modules:
        if importlib.util.find_spec(name) is None:
            pytest.skip(f"Optional adapter dependency {name} is unavailable")


def test_analytics_are_opt_in(tmp_path):
    runtimes(tmp_path, """
import "std/numpy" as np
try
    np.array([1])
catch (error)
    say error["code"]
end
""", "permission_denied\n", flags=())


def test_numeric_array_keeps_shape_and_rejects_integer_overflow(tmp_path):
    require("numpy")
    runtimes(tmp_path, """
import "std/numpy" as np
a = np.array([[1, 2], [3, 4]], "int64")
say np.shape(a)
say np.dtype(a)
say np.values(np.matmul(a, a))
try
    np.add(np.array([9223372036854775807], "int64"), np.array([1], "int64"))
catch (error)
    say error["code"]
end
try
    np.array([[1], [2, 3]])
catch (error)
    say error["code"]
end
""", "[2, 2]\nint64\n[[7, 10], [15, 22]]\nnumeric_overflow\ninvalid_shape\n")


def test_dataframe_preserves_int_decimal_date_null_and_order(tmp_path):
    require("pandas")
    runtimes(tmp_path, """
import "std/pandas" as pd
import "std/decimal" as money
import "std/date" as date
table = pd.from_rows([
    {"key": 9007199254740993, "value": money.parse("0.10"), "date": date.parse("2026-03-01")},
    {"key": null, "value": null},
    {"key": 9007199254740993, "value": money.parse("0.20")}
])
source = pd.rows(table)
say source[0]["key"]
say type_of(source[0]["date"])
groups = pd.rows(pd.group_sum(table, "key", "value"))
say groups[0]["key"]
say money.format(groups[0]["value"])
say groups[1]["key"]
say groups[1]["value"]
cells = pd.rows(pd.fill_null(pd.from_csv("id,amount\\n001,\\n002,NA\\n"), "amount", "unknown"))
say cells[0]["id"]
say cells[0]["amount"]
say cells[1]["amount"]
try
    pd.from_csv("x\\n1,2\\n")
catch (error)
    say error["code"]
end
""", "9007199254740993\ndate\n9007199254740993\n0.30\nnull\nnull\n001\nunknown\nNA\ninvalid_csv\n")


def test_science_reference_pipeline_and_chart_adapters(tmp_path):
    require("numpy", "pandas", "matplotlib", "seaborn", "statsmodels", "sklearn")
    source = (ROOT / "examples/demand-forecast/main.pa").read_text(encoding="utf-8")
    source = 'import "std/seaborn" as sns\n' + source + '\nsns.bar(["A", "B"], [1, 2], "comparison.png")\n'
    runtimes(tmp_path, source,
             '{"weekly_trend": 2.0, "holdout_mean_absolute_error": 0.0, "next_two_weeks": [22.0, 24.0], "chart": "demand.png"}\n',
             ("--allow-python", "--io-root", str(tmp_path)))
    for name in ("demand.png", "comparison.png"):
        assert (tmp_path / name).read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


@pytest.mark.parametrize("backend, import_name", [("sklearn", "sklearn"), ("xgboost", "xgboost"), ("lightgbm", "lightgbm")])
def test_classifiers_preserve_nonconsecutive_labels(tmp_path, backend, import_name):
    require(import_name)
    runtimes(tmp_path, f'''
import "std/{backend}" as ml
features = [[value] for value in range(20)]
labels = []
for value in range(20)
    if value < 10
        append(labels, 11)
    else
        append(labels, 42)
    end
end
model = ml.fit(features, labels, "classification", 7)
say ml.predict(model, [[1], [18]])
say ml.score(model, [[1], [18]], [11, 42])["accuracy"]
try
    ml.predict(model, [[1, 2]])
catch (error)
    say error["code"]
end
''', "[11, 42]\n1.0\ninvalid_shape\n")


@pytest.mark.parametrize("backend", ["tensorflow", "torch"])
def test_cpu_dense_regression(tmp_path, backend):
    require(backend)
    runtimes(tmp_path, f'''
import "std/{backend}" as ml
features = [[value] for value in range(8)]
targets = [2 * value + 1 for value in range(8)]
model = ml.fit(features, targets, 160, 7)
report = ml.score(model, [[2], [5]], [5, 11])
say report["mean_absolute_error"] < 0.4
say len(ml.predict(model, [[2], [5]]))
''', "true\n2\n")

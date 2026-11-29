# Scientific Python interoperability

NexPro 8.0 exposes selected scientific operations through standard modules.
The CLI interpreter and generated Python load the same installed adapter
packages on first use. Programs operate on NexPro values and adapter handles.

## Install and enable adapters

Use a local Python environment that supports the backend wheels for your
operating system and CPU. Python 3.11 or 3.12 is a practical starting point
for the full set of adapters. From a checkout:

```sh
python -m pip install '.[science,ml]'
```

From a downloaded release wheel:

```sh
python -m pip install './nexpro-11.0.1-py3-none-any.whl[science,ml]'
```

| Extra | Installs | NexPro modules |
| --- | --- | --- |
| `science` | NumPy, pandas, Matplotlib, Seaborn, Statsmodels | `std/numpy`, `std/pandas`, `std/matplotlib`, `std/seaborn`, `std/statsmodels` |
| `ml` | NumPy and scikit-learn | `std/sklearn` |
| `boost` | NumPy, scikit-learn, XGBoost, LightGBM | `std/xgboost`, `std/lightgbm` |
| `tensorflow` | TensorFlow with its bundled Keras API | `std/tensorflow` |
| `torch` | NumPy and PyTorch | `std/torch` |

For a CPU-only PyTorch environment on Linux, install a compatible CPU wheel
from the [official PyTorch CPU index](https://download.pytorch.org/whl/cpu)
before installing the NexPro torch extra. Some platforms require a separate
OpenMP runtime for tree-based adapters. If a library cannot load, NexPro
reports `adapter_unavailable`.

Run `nexpro run --allow-python program.pa` or
`python generated.py --allow-python` to enable the adapters. Chart output
also needs `--io-root DIRECTORY`, which grants writing within that directory.
The public Playground can check and compile adapter source. Running an
adapter there returns `permission_denied`. Generated Python loads optional
packages from its own interpreter environment.

## NumPy arrays

`array(values, dtype)` accepts rectangular lists or tuples with up to four
dimensions and one million values. The default dtype is `float64`.
`int64` stores signed 64-bit integers and `bool` stores booleans. Float
input must be finite, and integer inputs must fit the exact conversion range.

Use `shape(array)`, `dtype(array)`, and `values(array)` to inspect or convert
an array back to a list. `add(left, right)` requires matching shapes.
`matmul(left, right)` multiplies compatible two-dimensional matrices.
Both operations require matching non-boolean dtypes and reject overflow.
`mean(array)` returns a floating-point scalar.

## pandas tables

`from_rows(rows)` accepts dictionaries or records with non-empty text column
names. Cells support text, booleans, integers, finite floats, decimals,
calendar dates, and null. The dataframe uses object storage to preserve
exact values. `from_csv(text)` retains text cells, maps empty cells to null,
and rejects duplicate headers or mismatched row widths. Convert CSV
text to numeric values before aggregating.

- `rows(frame)` returns a list of row dictionaries.
- `to_csv(frame)` returns text. Use `std/file` to save it.
- `fill_null(frame, column, value)` returns a copy with missing values replaced.
- `group_sum(frame, key, field)` returns groups in first-seen order, skipping
  null value cells and returning null for an all-null group's sum. Decimal
  sums use NexPro decimal arithmetic. A null grouping key is retained.

## Charts and statistical reports

`std/matplotlib.bar(labels, values, path, title)` and `line(...)`
write PNG charts. `std/seaborn.bar(...)` adds a styled bar chart with
unique labels. Paths are relative to the I/O root. Titles are optional.

`std/statsmodels.ols(features, targets)` fits an intercept and returns a
dictionary with coefficients, R-squared, and p-values. Provide a
full-rank feature matrix with more rows than coefficients. Undefined
statistics become null.

## Model workflow

Scikit-learn, XGBoost, and LightGBM use
`fit(features, targets, task, seed)`. The default task is regression.
Classification labels must be integers and are restored on prediction.
The scikit-learn adapter uses linear regression or logistic regression.
Boost adapters use CPU trees with bounded model settings.

Call `predict(model, features)` for predictions or
`score(model, features, targets)` for accuracy or mean absolute error.
Feature data is a non-empty numeric matrix with one target per row.
Use the same feature column order for training and prediction. Use holdout
data to assess predictive performance.

The optional TensorFlow/Keras and PyTorch adapters use
`fit(features, targets, epochs, seed)` for small CPU dense regression models.
They accept up to 2,000 training rows and 500 epochs. They scale input and
target data internally. Their handles share the prediction and scoring
interface. Use numerical tolerances for comparing predictions across
backends and versions. Keep the training data, seed, and dependency versions
when reproducing an analysis. Model handles live in the current process. Python libraries manage their own configuration and caches.

See the [Demand Forecast example](../examples/demand-forecast/README.md)
and [Learn NexPro](../learn%20nexpro/README.md#scientific-python-interoperability).

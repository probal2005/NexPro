# 67. Charts and ordinary least squares

[← Previous lesson](66-pandas-dataframes.md) · [Course index](README.md) · [Next lesson →](68-machine-learning.md)

## Definition and syntax

Matplotlib writes line and bar PNGs. Seaborn adds a styled bar chart. Statsmodels provides ordinary least squares, which fits coefficients to minimize squared errors.

## Use and limits

Run with the science extra, `--allow-python`, and `--io-root data` for chart output. Ordinary least squares requires a full-rank feature matrix with more observations than coefficients.

[Install the required adapter](../docs/python-interop.md#install-and-enable-adapters).

## Runnable example

[Open the example .pa file](examples/67-charts-and-statistics.pa).

```nexpro
import "std/matplotlib" as charts
import "std/statsmodels" as stats
import "std/math" as math
fit = stats.ols([[1], [2], [3], [4]], [10, 12, 14, 16])
say math.round(fit["coefficients"][0], 2)
say charts.line(["Week 1", "Week 2", "Week 3", "Week 4"], [10, 12, 14, 16], "trend.png", "Weekly demand")
```

**Expected output**

```text
2.0
trend.png
```

## Exercise

Change the target values to 3, 6, 9, and 12.

<details>
<summary>Show the answer</summary>

The fitted coefficient becomes 3.0. Update the chart values separately to plot the new data.

</details>

[← Previous lesson](66-pandas-dataframes.md) · [Course index](README.md) · [Next lesson →](68-machine-learning.md)

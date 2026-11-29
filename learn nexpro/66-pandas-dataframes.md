# 66. Dataframes and missing data

[← Previous lesson](65-numpy-arrays.md) · [Course index](README.md) · [Next lesson →](67-charts-and-statistics.md)

## Definition and syntax

Use `std/pandas.from_rows` or `from_csv` to construct a dataframe. `fill_null` returns a copy with missing cells replaced. `group_sum` groups rows by a key and sums the non-null values.

## Use and limits

Run with the science extra and `--allow-python`. CSV cells stay as text and empty cells become null. Convert numeric columns before aggregating.

[Install the required adapter](../docs/python-interop.md#install-and-enable-adapters).

## Runnable example

[Open the example .pa file](examples/66-pandas-dataframes.pa).

```nexpro
import "std/pandas" as pd
table = pd.from_rows([
    {"region": "North", "units": 3},
    {"region": "North", "units": 5},
    {"region": "South", "units": null}
])
filled = pd.fill_null(table, "units", 0)
say pd.rows(pd.group_sum(filled, "region", "units"))
```

**Expected output**

```text
[{'region': 'North', 'units': 8}, {'region': 'South', 'units': 0}]
```

## Exercise

Group the original table instead of the filled table.

<details>
<summary>Show the answer</summary>

The southern group's aggregate becomes null because it has no numeric values.

</details>

[← Previous lesson](65-numpy-arrays.md) · [Course index](README.md) · [Next lesson →](67-charts-and-statistics.md)

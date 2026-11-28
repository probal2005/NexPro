# 50. Table joins and duplicate keys

[← Previous lesson](49-unions-matching-aliases.md) · [Course index](README.md) · [Next lesson →](51-supplier-reconciliation.md)

## Definition and syntax

The `std/table.join` function returns `matches`, `left_only`, and `right_only` for two collections sharing a key. Use `duplicates` to find repeated keys.

## Advantages and limits

Review unmatched and duplicate rows before calculating totals. Repeated keys can produce multiple matches. The key column is required on each row.

## Runnable example

[Open the example .pa source](examples/50-table-joins.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
import "std/table" as table
orders = [{"sku": "A"}, {"sku": "Z"}]
catalog = [{"sku": "A", "price": 5}, {"sku": "A", "price": 6}, {"sku": "B", "price": 9}]
report = table.join(orders, catalog, "sku")
say table.duplicates(catalog, "sku")
say len(report["matches"])
say [row["sku"] for row in report["left_only"]]
```

**Expected output**

```text
['A']
2
['Z']
```

## Exercise

Remove the second catalog row for A.

<details>
<summary>Show the answer</summary>

The duplicate list becomes `[]`, the match count becomes `1`, and Z stays unmatched.

</details>

[See the feature in a complete project](../projects/milestone-payment/).

[← Previous lesson](49-unions-matching-aliases.md) · [Course index](README.md) · [Next lesson →](51-supplier-reconciliation.md)

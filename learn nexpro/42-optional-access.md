# 42. Optional access and safe numeric parsing

[← Previous lesson](41-function-types.md) · [Course index](README.md) · [Next lesson →](43-typed-collections.md)

## Definition and syntax

Use `customer?.name` or `stock?[sku]` for optional access and `value ?? fallback` to handle a missing value. The `std/text` module includes `parse_int` and `parse_float`.

## Advantages and limits

Zero stays zero when coalescing. Invalid numeric text returns `null`. Non-text input to parsing, invalid receiver types, and errors evaluating a present receiver's index still raise errors.

## Runnable example

[Open the example .pa source](examples/42-optional-access.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
import "std/text" as text
row = {"quantity": "0", "rate": "bad"}
say text.parse_int(row["quantity"]) ?? 5
say text.parse_float(row["rate"]) ?? 1.5
say row?["sku"] ?? "Unassigned"
```

**Expected output**

```text
0
1.5
Unassigned
```

## Exercise

Add a SKU of A-12 to the row.

<details>
<summary>Show the answer</summary>

The last line becomes `A-12`.

</details>

[See the feature in a complete project](../projects/meter-billing/).

[← Previous lesson](41-function-types.md) · [Course index](README.md) · [Next lesson →](43-typed-collections.md)

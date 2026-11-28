# 46. Exact decimal arithmetic and rounding

[← Previous lesson](45-destructuring-interpolation.md) · [Course index](README.md) · [Next lesson →](47-dates.md)

## Definition and syntax

A decimal represents base-ten amounts. Import `std/decimal` and use `parse` with signed decimal text, `round` to choose a rounding rule, and `format` for plain text.

## Advantages and limits

Decimals preserve amounts such as 0.10 and 0.20. The arithmetic context holds 34 significant digits and inexact operations raise errors. Use formatted decimal text when writing JSON.

## Runnable example

[Open the example .pa source](examples/46-decimals.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
import "std/decimal" as money
say money.format(money.parse("0.10") + money.parse("0.20"))
amount = money.parse("1.225")
say money.format(money.round(amount, 2))
say money.format(money.round(amount, 2, "half_up"))
```

**Expected output**

```text
0.30
1.22
1.23
```

## Exercise

Change the first amount to 0.15.

<details>
<summary>Show the answer</summary>

The sum becomes `0.35`.

</details>

[See the feature in a complete project](../projects/sales-tax-settlement/).

[← Previous lesson](45-destructuring-interpolation.md) · [Course index](README.md) · [Next lesson →](47-dates.md)

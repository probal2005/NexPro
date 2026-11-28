# 45. Destructuring and string interpolation

[← Previous lesson](44-comprehensions.md) · [Course index](README.md) · [Next lesson →](46-decimals.md)

## Definition and syntax

Destructuring binds names from a list. Use `[sku, quantity] = pair` or `for [sku, quantity] in pairs`. Interpolated strings begin with `f` and evaluate expressions in braces.

## Advantages and limits

Both features make pair-based reports easier to read. A destructured list must have the same length as its pattern. Use double braces to write literal braces. Try `std/list` helpers `zip`, `enumerate`, and `flat_map` for pairing, numbering, and flattening.

## Runnable example

[Open the example .pa source](examples/45-destructuring-interpolation.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
import "std/list" as lists
[sku, quantity] = ["A-12", 4]
say f"{sku}: {quantity} units"
for [index, item] in lists.enumerate(["apples", "rice"])
    say f"{{{index + 1}}} {item}"
end
```

**Expected output**

```text
A-12: 4 units
{1} apples
{2} rice
```

## Exercise

Use the expression `index` instead of `index + 1`.

<details>
<summary>Show the answer</summary>

The labels become `{0}` and `{1}`.

</details>

[See the feature in a complete project](../projects/purchase-price-audit/).

[← Previous lesson](44-comprehensions.md) · [Course index](README.md) · [Next lesson →](46-decimals.md)

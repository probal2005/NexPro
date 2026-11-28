# 44. List and dictionary comprehensions

[← Previous lesson](43-typed-collections.md) · [Course index](README.md) · [Next lesson →](45-destructuring-interpolation.md)

## Definition and syntax

A comprehension builds a collection from an iterable. Write `[item for item in items if condition]` or `{key: value for item in items}`.

## Advantages and limits

Comprehensions make selection and indexing concise. The loop binding stays local. For a repeated dictionary key, the last value wins.

## Runnable example

[Open the example .pa source](examples/44-comprehensions.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
rows = [["A", 3], ["B", 0], ["A", 4]]
say [sku for [sku, quantity] in rows if quantity == 0]
say {sku: quantity for [sku, quantity] in rows}
say {sku: quantity for [sku, quantity] in rows if quantity > 0}
```

**Expected output**

```text
['B']
{'A': 4, 'B': 0}
{'A': 4}
```

## Exercise

Change the final filter to keep zero quantities.

<details>
<summary>Show the answer</summary>

The last line becomes `{'B': 0}`.

</details>

[See the feature in a complete project](../projects/inventory-reconciliation/).

[← Previous lesson](43-typed-collections.md) · [Course index](README.md) · [Next lesson →](45-destructuring-interpolation.md)

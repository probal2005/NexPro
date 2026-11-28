# 40. Callbacks and anonymous functions

[← Previous lesson](39-diagnostics-and-csv.md) · [Course index](README.md) · [Next lesson →](41-function-types.md)

## Definition and syntax

A callback is a function passed as a value. Pass a declared function by name or write `|item| expression`. Use callbacks to filter, transform, sort, or accumulate rows.

## Advantages and limits

Callbacks keep the rule next to the operation. An anonymous function has one expression body. It reads captured variables when called.

## Runnable example

[Open the example .pa source](examples/40-callbacks.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
import "std/list" as lists
limit = 2
kept = lists.filter([1, 2, 3, 4], |n| n > limit)
say lists.map(kept, |n| n * 2)
say lists.reduce(kept, |total, n| total + n, 0)
```

**Expected output**

```text
[6, 8]
7
```

## Exercise

Change the limit to 3.

<details>
<summary>Show the answer</summary>

The output becomes `[8]` and `4`.

</details>

[See the feature in a complete project](../projects/shipment-rate-shopping/).

[← Previous lesson](39-diagnostics-and-csv.md) · [Course index](README.md) · [Next lesson →](41-function-types.md)

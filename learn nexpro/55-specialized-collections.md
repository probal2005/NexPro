# 55. Tuples, sets, counters, heaps, and deques

[← Previous lesson](54-nested-functions-decorators.md) · [Course index](README.md) · [Next lesson →](56-generators.md)

## Definition and syntax

Tuples are fixed sequences written as `(a, b)` or `(a,)`. Use `std/set` for unique values and `std/collections` for counts, a minimum heap, a deque, and default lookup.

## Use and limits

Sets iterate in insertion order. Their elements must be valid dictionary keys. Heaps return the smallest mutually comparable value. Dictionary lookup with a default leaves the input dictionary unchanged.

## Runnable example

[Open the .pa example](examples/55-specialized-collections.pa). Run it with `nexpro run` or paste it into the Playground.

```nexpro
import "std/set" as sets
import "std/collections" as collections
import "std/json" as json

[left, right] = ("A", "B")
say json.stringify(collections.count([left, right, left]))
say len(sets.new([left, right, left]))
heap = collections.heap([6, 2, 9])
say collections.pop(heap)
queue = collections.deque([1, 2])
say collections.pop_left(queue)
```

**Expected output**

```text
{"A": 2, "B": 1}
2
2
1
```

## Exercise

Push 0 into the heap before popping.

<details>
<summary>Show the answer</summary>

The heap returns `0`.

</details>

[Supplier reconciliation project](../examples/supplier-reconciliation/)

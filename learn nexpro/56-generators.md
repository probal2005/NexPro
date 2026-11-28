# 56. Iterators and generators

[← Previous lesson](55-specialized-collections.md) · [Course index](README.md) · [Next lesson →](57-classes.md)

## Definition and syntax

Use `generator function` and `yield` to produce one value at a time. Consume an iterator with `for` or `std/iter.next`.

## Use and limits

Calling a generator creates an iterator and delays the body until iteration begins. Each step returns a value or a done flag. Exhausted iterators stay exhausted. Close an iterator explicitly when leaving it early and cleanup is required.

## Runnable example

[Open the .pa example](examples/56-generators.pa). Run it with `nexpro run` or paste it into the Playground.

```nexpro
import "std/iter" as iterators
import "std/json" as json

generator function rows()
    yield 4
    yield null
end

stream = rows()
say json.stringify(iterators.next(stream))
say json.stringify(iterators.next(stream))
say json.stringify(iterators.next(stream))
```

**Expected output**

```text
{"done": false, "value": 4}
{"done": false, "value": null}
{"done": true, "value": null}
```

## Exercise

Add another value between 4 and null.

<details>
<summary>Show the answer</summary>

The next call returns that value before it reaches null or exhaustion.

</details>

[Supplier reconciliation project](../examples/supplier-reconciliation/)

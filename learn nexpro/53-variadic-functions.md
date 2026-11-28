# 53. Variable argument lists

[← Previous lesson](52-scope-recursion.md) · [Course index](README.md) · [Next lesson →](54-nested-functions-decorators.md)

## Definition and syntax

A named function can end its parameter list with `*args`, `**kwargs`, or both. Positional extras arrive as a list and named extras as a dictionary. At a call, unpack lists or tuples with `*` and text-keyed dictionaries with `**`.

## Use and limits

Argument packing makes forwarding practical. An argument cannot be supplied twice. Put regular parameters before rest parameters.

## Runnable example

[Open the .pa example](examples/53-variadic-functions.pa). Run it with `nexpro run` or paste it into the Playground.

```nexpro
function total(first, *extras, **options)
    return first + sum(extras) + (options?["bonus"] ?? 0)
end

say total(*(2, 3, 4), **{"bonus": 5})
say total(4)
```

**Expected output**

```text
14
4
```

## Exercise

Omit the bonus in the first call.

<details>
<summary>Show the answer</summary>

The first line becomes `9`.

</details>

[Supplier reconciliation project](../examples/supplier-reconciliation/)

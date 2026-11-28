# 54. Nested functions and decorators

[← Previous lesson](53-variadic-functions.md) · [Course index](README.md) · [Next lesson →](55-specialized-collections.md)

## Definition and syntax

Declare a named function inside another function to capture its local scope. Write `function f(...) decorated by wrapper` to replace a function with the callable returned by a decorator.

## Use and limits

A wrapper can forward packed arguments and transform a result. A decorator must return a NexPro function. Multiple decorators are applied from right to left.

## Runnable example

[Open the .pa example](examples/54-nested-functions-decorators.pa). Run it with `nexpro run` or paste it into the Playground.

```nexpro
function add_one(original)
    function wrapped(*args, **kwargs)
        return original(*args, **kwargs) + 1
    end
    return wrapped
end

function twice(n) decorated by add_one
    return n * 2
end

say twice(3)
say twice(n = 4)
```

**Expected output**

```text
7
9
```

## Exercise

Change the decorator's addition to 2.

<details>
<summary>Show the answer</summary>

The results become `8` and `10`.

</details>

[Supplier reconciliation project](../examples/supplier-reconciliation/)

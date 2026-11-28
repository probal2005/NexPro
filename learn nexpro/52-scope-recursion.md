# 52. Scope, pass, and recursion

[← Previous lesson](51-supplier-reconciliation.md) · [Course index](README.md) · [Next lesson →](53-variadic-functions.md)

## Definition and syntax

Use `global name = expression` to update the current module's variable. Ordinary assignments inside a function create or update a local. `pass` explicitly leaves a block empty.

## Use and limits

Recursion solves a smaller version of the same problem. Include a base case. Deep recursion can exceed the runtime limit.

## Runnable example

[Open the .pa example](examples/52-scope-recursion.pa). Run it with `nexpro run` or paste it into the Playground.

```nexpro
visits = 0
function triangular(n)
    global visits = visits + 1
    if n == 0
        return 0
    end
    return n + triangular(n - 1)
end

if true
    pass
end
say triangular(3)
say visits
```

**Expected output**

```text
6
4
```

## Exercise

Change the initial call to 4.

<details>
<summary>Show the answer</summary>

The sum is `10` and the visit count is `5`.

</details>

[Supplier reconciliation project](../examples/supplier-reconciliation/)

# 59. Typed exceptions, rethrow, and cleanup

[← Previous lesson](58-inheritance.md) · [Course index](README.md) · [Next lesson →](60-files-and-paths.md)

## Definition and syntax

Declare a named error with `exception BadRow` and raise it with `throw BadRow("message")`. Typed handlers match declared names, built-in selectors, or exact error codes.

## Use and limits

Handlers run in order. Place a catch-all last. `rethrow` inside a handler propagates the active error. `finally` runs on normal exit, failures, and returns.

## Runnable example

[Open the .pa example](examples/59-typed-exceptions.pa). Run it with `nexpro run` or paste it into the Playground.

```nexpro
exception BadRow

try
    try
        throw BadRow("missing SKU")
    catch (error: BadRow)
        say error["message"]
        rethrow
    finally
        say "inner cleanup"
    end
catch (error)
    say error["code"]
finally
    say "outer cleanup"
end
```

**Expected output**

```text
missing SKU
inner cleanup
BadRow
outer cleanup
```

## Exercise

Change the first handler to ZeroDivisionError.

<details>
<summary>Show the answer</summary>

The handler is skipped. The first printed line is `inner cleanup`.

</details>

[Supplier reconciliation project](../examples/supplier-reconciliation/)

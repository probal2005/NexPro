# 71. Null and pattern narrowing

Narrowing determines which possible type remains on a path through the code.
A nullable annotation such as `string?` allows a string or `null`.

```text
function label(name: string?) -> string
    if name == null
        return "Guest"
    end
    return name
end
say label(null)
say label("Mina")
```

The output is `Guest` followed by `Mina`. The early return leaves `string`
on the remaining path. In a `match`, use `case is Type as name` to bind a
value known to have the matched type. Use narrowing when a missing value
needs its own handling. Every possible path still needs a valid result.

**Practice.** Write a function that returns zero for a missing quantity and
doubles a present quantity.

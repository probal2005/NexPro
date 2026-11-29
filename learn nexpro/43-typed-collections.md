# 43. Typed lists and dictionaries

[← Previous lesson](42-optional-access.md) · [Course index](README.md) · [Next lesson →](44-comprehensions.md)

## Definition and syntax

Use `list[Invoice]` or `dictionary[string, integer]` to declare the expected contents. Nest collection types to describe deeper data.

## Advantages and limits

Mismatch paths locate a bad item. The runtime checks collection contents at annotated boundaries and validates later writes while the annotation is active. A failed write leaves the original contents unchanged, including when the collection is edited through another name.

## Runnable example

[Open the example .pa source](examples/43-typed-collections.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
function count_stock(rows: dictionary[string, list[integer]]) -> integer
    return len(rows["A"])
end

say count_stock({"A": [2, 3]})
try
    say count_stock({"A": [2, "three"]})
catch (error)
    say error["details"]["path"]
end
```

**Expected output**

```text
2
rows['A'][1]
```

## Exercise

Replace three with the integer 3.

<details>
<summary>Show the answer</summary>

The second call now prints `2`.

</details>

[See the feature in a complete project](../projects/lot-picking/).

[← Previous lesson](42-optional-access.md) · [Course index](README.md) · [Next lesson →](44-comprehensions.md)

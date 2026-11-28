# 48. Convert nested dictionaries into records

[← Previous lesson](47-dates.md) · [Course index](README.md) · [Next lesson →](49-unions-matching-aliases.md)

## Definition and syntax

Use `std/record.from_dict` to construct records from dictionaries, including named records inside annotated lists and dictionary values.

## Advantages and limits

Conversion at the input boundary makes later field access clearer. Primitive inputs still need the correct types. For a union of named records, construct the intended type explicitly.

## Runnable example

[Open the example .pa source](examples/48-nested-conversion.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
import "std/record" as records
record Line(sku: string, quantity: integer)
record Batch(items: list[Line])
batch = records.from_dict("Batch", {"items": [{"sku": "A", "quantity": 3}]})
say batch.items[0].sku
try
    records.from_dict("Batch", {"items": [{"sku": "B", "quantity": "bad"}]})
catch (error)
    say error["details"]["path"]
end
```

**Expected output**

```text
A
items[0].quantity
```

## Exercise

Add a second valid item to the first batch.

<details>
<summary>Show the answer</summary>

The first SKU stays `A` and `len(batch.items)` becomes `2`.

</details>

[See the feature in a complete project](../projects/receivables-aging/).

[← Previous lesson](47-dates.md) · [Course index](README.md) · [Next lesson →](49-unions-matching-aliases.md)

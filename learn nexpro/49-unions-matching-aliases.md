# 49. Unions, pattern matching, and type aliases

[← Previous lesson](48-nested-conversion.md) · [Course index](README.md) · [Next lesson →](50-table-joins.md)

## Definition and syntax

A union accepts alternative types. Use `type Event = Charge | Refund` to name it, `case is Charge as charge` to match the type, and `case value` to match a value.

## Advantages and limits

Use this for events that enter the same workflow and follow different rules. Cases run in order and aliases are local to the source file.

## Runnable example

[Open the example .pa source](examples/49-unions-matching-aliases.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
record Charge(amount: integer)
record Refund(amount: integer)
type Event = Charge | Refund

function signed(event: Event) -> integer
    match event
        case is Charge as charge
            return charge.amount
        case is Refund as refund
            return -refund.amount
    end
end

say signed(Charge(20)) + signed(Refund(5))
```

**Expected output**

```text
15
```

## Exercise

Change the refund to 8.

<details>
<summary>Show the answer</summary>

The net amount becomes `12`.

</details>

[See the feature in a complete project](../projects/refund-ledger/).

[← Previous lesson](48-nested-conversion.md) · [Course index](README.md) · [Next lesson →](50-table-joins.md)

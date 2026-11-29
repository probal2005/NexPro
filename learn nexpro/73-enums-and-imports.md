# 73. Exhaustive enums and imported types

An enum defines named values for a fixed set of states. Put this in `orders.pa`.

```text
export Status
enum Status
    variant Pending
    variant Shipped
end
```

Save this in `main.pa` beside it.

```text
import "orders.pa" as orders

function label(status: orders.Status) -> string
    match status
        case value orders.Status.Pending
            return "Pending"
        case value orders.Status.Shipped
            return "Shipped"
    end
end
say label(orders.Status.Shipped)
```

Run `nexpro check --types main.pa`, then `nexpro run main.pa`. The program
prints `Shipped`. The checker follows the public enum through the module
alias. Each variant is a named value with no extra fields. Use this pattern
for fixed choices such as an order's status.

**Practice.** Add a `Cancelled` variant. Check the missing-case diagnostic,
then restore exhaustiveness by handling the new variant explicitly.

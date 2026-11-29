# Types and static checking

Use `nexpro check --types file.pa` to check known types before running a
program. The command loads the entry file and its imports without executing
statements. Use `--project` to include the project entry and native test
files or `--json` for diagnostics with file, line, and column. A check
without `--types` validates syntax and imports.

## Typed bindings and null narrowing

```text
let total: decimal = decimal("0.00")

function quantity(value: integer?) -> integer
    if value == null
        return 0
    end
    return value
end
```

A `let` declaration belongs to the current function or module scope. Its
initializer and later assignments must fit the declared type at runtime.
Parameters also preserve their annotations after entry. Return and record
field values are checked at their boundaries. While a list or dictionary is
held by an annotated binding, parameter, or record field, collection writes
validate its declared element and key types, including writes through an
alias and to nested containers. Failed writes leave the collection unchanged.
A constant protects its binding. Collection items remain editable when the
new values satisfy their types.

`T?` means `T | null`. Compare a variable to `null` before member access, use
`?.` for optional access, or supply a fallback with `??`. The checker can
refine a variable after a guard or inside a `case is Type as name` branch.
Unannotated values can remain unknown to the checker. Runtime checks still
apply when those values cross typed boundaries.

## Typed interfaces and generic functions

```text
interface Priced
    method price(units: integer) -> decimal
end

function first[T](items: list[T]) -> T
    return items[0]
end
```

A typed implementation matches the interface's parameter names and types and
its return type. Name-only interface methods remain supported. A generic
function uses one inferred type per type parameter per call. For example,
`first([1, 2])` uses `integer` and `first(["A", "B"])` uses `string`.
Known elements of a `list[T]` must agree on `T`. Type arguments are inferred
from values and annotations. Empty collections may leave a parameter
unresolved, and indexing an empty list still raises a runtime error.

## Tagged enums and imports

```text
enum Status
    variant Open
    variant Closed
end

function label(status: Status) -> string
    match status
        case value Status.Open
            return "open"
        case value Status.Closed
            return "closed"
    end
end
```

Each variant is a named value of its enum and carries no payload. For a
statically known enum, cover every variant or supply an `else` branch. A
nullable enum also needs a `null` case or fallback. The checker uses exported
signatures from aliased imports and local packages, including qualified
annotations such as `orders.Status`. Names from separate modules retain
their own type identities.

See the [grammar](grammar.md), the [Learn NexPro lessons](../learn%20nexpro/README.md),
and the [Supplier Reconciliation example](../examples/supplier-reconciliation/README.md).

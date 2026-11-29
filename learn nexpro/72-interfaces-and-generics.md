# 72. Typed interfaces and generic functions

An interface describes a method contract shared by different classes.
A generic function describes a type relationship shared by different calls.

```text
interface Priced
    method price(units: integer) -> integer
end
class Meter implements Priced
    function price(self, units: integer) -> integer
        return units * 2
    end
end

function first[T](items: list[T]) -> T
    return items[0]
end

let meter: Meter = Meter()
say meter.price(3)
say first(["north", "south"])
```

The output is `6` followed by `north`. Typed interface methods require matching
parameter names and types and return types. The checker infers `T` from
each call to `first`. Mixed element types can violate the inferred contract,
and `first` assumes a nonempty list.

**Practice.** Implement `Priced` on a second class and call `first` with a
list of integers.

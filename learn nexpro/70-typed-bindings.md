# 70. Typed bindings and static checking

A typed binding gives a name a type for its lifetime in a module or function.
Use it for values where a mixed type would cause a calculation error.

```text
let stock: integer = 8
stock = stock - 2
say stock
```

The output is `6`. Add `stock = "six"` to see the checker flag that
assignment when you run `nexpro check --types file.pa`. The extra check is
opt-in and can be applied one program at a time. An invalid assignment also
fails at runtime. Collection types are checked at typed boundaries, so a
separate operation that mutates a list in place does not check the binding.

**Practice.** Declare a `decimal` price and calculate a subtotal. Insert an
assignment of the wrong type and check the diagnostic's line number.

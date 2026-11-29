# 97. Language basics and numeric operators

NexPro uses explicit conversions and typed bindings. `let` allows reassignment that satisfies its annotation. `const` fixes the binding. Statements run in source order, and functions introduce local scope.

Run the Basics Lab. `int("6")` converts text to an integer, the default argument contributes two, and a bitwise XOR combines the operand bits. Use `type_of` to inspect the resulting value and `--trace` to see source locations.

**Quiz.** What happens if a later assignment changes an integer binding to text? Why does `total(6)` return eight? Change a bitwise operation and predict the result.

[Basics Lab](../examples/server-apps/basics.pa)

# 74. Language foundations

The CLI runs and checks NexPro source. The interpreter executes it directly,
and the compiler emits standalone Python. In a command, `--` separates
NexPro options from program arguments.

```sh
nexpro check --types examples/language-foundations/guess.pa
nexpro run examples/language-foundations/guess.pa -- 9
```

Enter `8` and then `9`. The program replies `Higher` and `Correct`.
Run the same file with the IntelliJ IDEA configuration in the
[foundations reference](../docs/foundations.md).

Study the [banking example](../examples/language-foundations/bank.pa) for
static and instance methods, private fields, a typed interface and superclass
dispatch. Study the [board](../examples/language-foundations/board.pa) for
fixed array lengths, element checks and separate rows. Try assigning a string
to an integer array, then try writing to an array produced by `read_only`.

The [employee pipeline](../examples/language-foundations/employees.pa) uses
lazy map and filter operations. Intermediate stages compute results only as
the next stage consumes them. Build a second query that filters by department
and sorts in reverse order.

Use the [foundations reference](../docs/foundations.md) to try a Unicode text
builder, match capture groups, chained exceptions, an elapsed duration across
a clock change, and a calendar period across the same change. Use the
[memory workload](../examples/language-foundations/memory.pa) to compare
peak traced allocations for two collection sizes.

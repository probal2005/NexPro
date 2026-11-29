# NexPro language foundations

NexPro 8.8 adds CLI arguments, constant bindings, static methods, fixed arrays, text builders,
regular expressions, lazy streams, chained errors, and date-time operations.

| Feature | API and behavior |
| --- | --- |
| Program arguments | `std/system.args()` returns a fresh list of strings after `--`. Use `nexpro run main.pa -- first second` or `python main.py -- first second`. The public Playground supplies input through its input panel. |
| Static methods | Write `static function name(...)` inside a class. Call public members as `Class.name(...)`. Static methods omit `self` and cannot implement an instance interface method or serve as constructors. |
| Method references | `std/object.method(instance, name)` binds a public instance method. `super_method(self, name)` binds a superclass implementation from inside an instance method. Call the returned value like a function. `same(a, b)` tests identity. |
| Constant bindings | `const items: array = ...` fixes the binding, while the array remains mutable. Use a read-only snapshot when element positions must stay fixed. |
| Fixed arrays | `std/array.new(values, item_type)` copies a list or tuple into a fixed-size array. Omit the type for mixed values. `matrix(rows, columns, fill, item_type)` creates independent rows. Pass arrays as values to `new` for jagged rows. `read_only` creates a shallow snapshot with fixed element positions. `to_list` copies the elements into a list. Indexed writes enforce the element type. |
| Text and regex | `std/text.builder`, `append`, and `build` assemble Unicode text. `std/regex.search` returns a match or null. `find_all` returns all matches, and `replace` applies replacements. Each match includes text, start, exclusive end, positional groups, and named groups. Patterns use Python regex syntax and offsets count Unicode code points. |
| Lazy streams | `std/stream.from`, `map`, `filter`, `take`, and `collect` compose a single-use iterator with existing NexPro functions and lambdas. `std/collections.sort_with(values, compare)` accepts a comparator returning negative, zero, or positive. `std/optional` provides `present`, `map`, and `or_else` for nullable values. |
| Chained errors | `std/error.raise_from(code, message, cause)` raises a new error from a structured catch record. A later catch can read the earlier record in `error["details"]["cause"]`. Use `finally` to release resources. |
| Date and time | `std/date.parse` handles local dates. `std/time.local_time` and `local_datetime` parse ISO local values. `zone(value, name, fold)` uses IANA time zones. UTC works without tzdata. Install the `timezones` extra when your OS lacks time-zone data. A skipped local time raises an error. For a repeated local time, use fold 0 for the earlier occurrence or 1 for the later one. |
| Duration and calendar periods | `std/time.add_duration(value, duration(seconds))` adds elapsed time. `add_period(value, months, days)` uses calendar arithmetic and clamps the day to the last day of the destination month before adding days. `format(value)` outputs ISO text by default and accepts a Python `strftime` pattern. |

## Run from IntelliJ IDEA

Install NexPro in a project virtual environment. Open the repository in
IntelliJ IDEA and set the Python interpreter to that virtual environment if
the Python plugin is available. Create a Python run configuration with
module name `nexpro.cli`, the repository as the working directory, and
parameters `run examples/language-foundations/guess.pa -- 9`. Enter guesses in
the run console. The IDE terminal offers the same workflow using the CLI
when no Python plugin is available.

Use `--trace` before `--` to see executed source statements on stderr.
For source breakpoints, use the NexPro VS Code extension with a `nexpro`
launch configuration and the program path.

## Execution and profiling

The wheel ships the CLI, interpreter, and compiler. The compiler emits
standalone Python. The underlying Python runtime manages frames, heap
objects, references, and garbage collection. On CPython, reference counting
is supplemented by a cyclic garbage collector. Holding an object in a
long-lived collection or closure can keep it reachable indefinitely.

Run `python -m scripts.profile_nexpro --samples 5 -- 20000` from the
repository root with NexPro installed. The benchmark exercises a collection
and recursion and reports median wall time and peak traced Python allocation
bytes in separate runs. Peak traced allocations measure Python allocations,
while operating-system RSS measures process memory.

The 8.8 release uses the existing single-variant enum and function-generic
syntax. Fixed arrays enforce their selected element types independently of
the existing typed list and dictionary boundary checks.

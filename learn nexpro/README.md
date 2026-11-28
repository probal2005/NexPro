# Learn NexPro

A complete course for NexPro 5.4, from your first `.pa` program to a shareable
CSV inventory tool. Each of the 38 lessons includes definitions, syntax, use
cases, advantages, limitations, a runnable example, expected output, and an
exercise with an answer.

Open the [NexPro Playground](https://nexpro-playground.vercel.app/) to follow along
in your browser, or use the [CLI installation guide](../docs/HELP.md) to run
the examples locally.

| Language component | Count | What is included |
|---|---:|---|
| Literal value types | 7 | Integer, float, string, boolean, list, dictionary, null |
| Distinct expression operators | 16 | 7 arithmetic symbols, 6 comparisons, and 3 logical operators. Unary signs reuse + and -. |
| Statement forms | 12 | Assignment, say, if, while, for, break, continue, assert, return, try/catch, throw, standalone call |
| Top-level constructs | 4 | Function definition, import, export, and record declaration |
| Built-in functions | 27 | 5 general, 5 string, 7 list, 2 dictionary, and 8 form and CSV functions |
| Standard modules | 3 | Math, JSON, and CSV provide 7 functions in total |

## Foundations

1. [Your first .pa program](01-first-program.md)
2. [Variables and assignment](02-variables.md)
3. [Data types and literals](03-data-types.md)
4. [Input, output, and conversion](04-input-output.md)

## Operators and control flow

5. [Integers, floats, and arithmetic](05-arithmetic.md)
6. [Comparison operators](06-comparisons.md)
7. [Booleans and logical operators](07-logic.md)
8. [Conditionals with if, else, and end](08-conditionals.md)
9. [Loops, break, and continue](09-loops.md)

## Collections and functions

10. [Strings, indexing, slicing, and text functions](10-strings.md)
11. [Lists, indexing, and slicing](11-lists.md)
12. [Dictionaries and nested records](12-dictionaries.md)
13. [Functions, parameters, and scope](13-functions.md)

## Modules and the standard library

14. [Imports and module namespaces](14-imports.md)
15. [std/math — absolute value, rounding, and square roots](15-math.md)
16. [std/json — reading and writing JSON](16-json.md)
17. [std/csv — reading and writing tables](17-csv.md)

## Browser tools and projects

18. [Forms and input controls](18-forms.md)
19. [Validation, assertions, and runtime errors](19-validation.md)
20. [CSV uploads and named downloads](20-csv-tools.md)
21. [Playground actions and sharing](21-sharing.md)
22. [CLI, tests, and debugging](22-cli-debug-test.md)
23. [Capstone — inventory reorder tool](23-capstone.md)

## Advanced language features

24. [Text, list, and dictionary modules](24-collection-modules.md)
25. [Null, defaults, and elif](25-optional-values.md)
26. [Recovering from runtime errors](26-error-recovery.md)
27. [Queues, linked lists, and statistics](27-queues-and-statistics.md)
28. [Structured errors and custom codes](28-structured-errors.md)
29. [Named arguments](29-named-arguments.md)

## Records and validated data

30. [Structured records](30-records.md)
31. [Typed record fields](31-typed-records.md)
32. [Record dot access](32-record-dot-access.md)
33. [CSV and dictionary conversion](33-record-conversion.md)
34. [Record validation rules](34-record-validation.md)
35. [Atomic record updates](35-atomic-record-updates.md)
36. [Nested records and error paths](36-nested-records.md)

37. [Capstone — publish a validated invoice tool](37-invoice-workflow.md)

38. [Reuse, test, and share an invoice project](38-invoice-project.md)

39. [Check, debug, and validate a two-CSV project](39-diagnostics-and-csv.md)

## References

- [Language reference](../docs/language.md) and [grammar](../docs/grammar.md)
- [Example projects](../projects/README.md) and [live demos](https://nexpro-playground.vercel.app/#live-projects)

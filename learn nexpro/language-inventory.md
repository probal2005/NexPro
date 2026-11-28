# NexPro 6.0 language inventory

Use this alongside the [formal grammar](../docs/grammar.md) and the [language reference](../docs/language.md).

## Values and syntax

- Seven literal types: integer, float, string, boolean, list, dictionary, and null. Other values include decimal, date, record, function, queue, and linked list.
- Operators cover seven arithmetic forms, six comparisons, three logical forms, and null coalescing. Unary signs reuse the arithmetic symbols. Member, index, and optional access are postfix expressions.
- Statements cover assignment, destructuring, output, branching, loops and loop control, matching, assertions, return, try/catch, throw, and standalone calls.
- Top-level declarations cover functions, records, type aliases, imports, and exports.

See [types and literals](03-data-types.md), [arithmetic](05-arithmetic.md), [comparisons](06-comparisons.md), [logic](07-logic.md), and [optional access](42-optional-access.md).

## Built-in functions

These 27 functions are available without importing a module.

| Group | Functions |
| --- | --- |
| General | `input`, `len`, `int`, `float`, `type_of` |
| Text | `split`, `join`, `trim`, `lower`, `upper` |
| Lists and numbers | `append`, `range`, `sorted`, `reverse`, `sum`, `min`, `max` |
| Dictionaries | `keys`, `get` |
| Forms and results | `number_field`, `text_field`, `select_field`, `checkbox_field`, `field_check`, `csv_field`, `result`, `download_csv` |

## Standard modules

NexPro 6.0 ships 13 standard modules with 57 exported functions. Import a module with an alias.

| Module | Exports |
| --- | --- |
| `std/csv` | `parse`, `stringify`, `validate` |
| `std/date` | `parse`, `add_days`, `days_between` |
| `std/decimal` | `parse`, `round`, `format` |
| `std/dict` | `has`, `remove`, `merge`, `values`, `items` |
| `std/json` | `parse`, `stringify` |
| `std/linked_list` | `new`, `append`, `insert`, `remove`, `to_list` |
| `std/list` | `insert`, `pop`, `remove`, `unique`, `map`, `filter`, `find`, `group_by`, `sort_by`, `reduce`, `zip`, `enumerate`, `flat_map` |
| `std/math` | `abs`, `round`, `sqrt` |
| `std/queue` | `new`, `enqueue`, `dequeue`, `peek`, `to_list` |
| `std/record` | `from_dict`, `to_dict`, `update` |
| `std/stats` | `mean`, `median`, `count_by` |
| `std/table` | `join`, `duplicates` |
| `std/text` | `replace`, `find`, `contains`, `starts_with`, `ends_with`, `parse_int`, `parse_float` |

[Course index](README.md)

# NexPro 13.0 language inventory

Use this alongside the [formal grammar](../docs/grammar.md) and the [language reference](../docs/language.md).

## Values and syntax

- Eight literal types: integer, float, string, boolean, list, tuple, dictionary, and null. Other values include decimal, date, record, function, class, object, enum variant, interface, exception, set, iterator, queue, linked list, heap, and deque.
- Operators cover seven arithmetic forms, six comparisons, three logical forms, and null coalescing. Unary signs reuse the arithmetic symbols. Member, index, and optional access are postfix expressions.
- Statements cover assignment, typed bindings, global assignment, destructuring, pass, output, branching, loops and loop control, matching, assertions, return, yield, try/catch/finally, throw, rethrow, and standalone calls.
- Top-level declarations cover functions, generators, records, classes, interfaces, enums, exceptions, type aliases, imports, and exports.

See [types and literals](03-data-types.md), [arithmetic](05-arithmetic.md), [comparisons](06-comparisons.md), [logic](07-logic.md), and [optional access](42-optional-access.md).

See [typed bindings](70-typed-bindings.md), [narrowing](71-type-narrowing.md), [interfaces and generics](72-interfaces-and-generics.md), and [enums and imports](73-enums-and-imports.md).

## Built-in functions

These 27 functions are available without importing a module.

| Group | Functions |
| --- | --- |
| General | `input`, `len`, `int`, `float`, `type_of` |
| Text | `split`, `join`, `trim`, `lower`, `upper` |
| Lists and numbers | `append`, `range`, `sorted`, `reverse`, `sum`, `min`, `max` |
| Dictionaries | `keys`, `get` |
| Forms and results | `number_field`, `text_field`, `select_field`, `checkbox_field`, `field_check`, `csv_field`, `result`, `download_csv` |

## Language foundations

NexPro 8.8 adds constants, static methods, typed fixed arrays, Unicode text builders, regular expressions, lazy streams, optional helpers, chained errors, CLI arguments, and date-time operations. See the [foundations API reference](../docs/foundations.md) for details and examples.

NexPro 10.2 adds buffered files, tasks, locks, HTTP clients, TCP sockets, NDBC and face detection. See the [application runtime reference](../docs/application-runtime.md) for the complete module APIs.

NexPro 11.0 adds structured HTML, forms, DOM actions, media and same-origin browser requests. See the [web platform reference](../docs/web-platform.md).

NexPro 11.6 adds [stylesheet generation through std/css](../docs/css.md), including nested rules, media queries, conditional rules, and animation keyframes.

NexPro 12.3 adds [file transfers, sessions, multipart requests, image resizing, and test doubles](../docs/server-apps.md).

NexPro 13.0 adds [task composition, event emitters, byte views, regional formatting, and public plugin introspection](../docs/advanced-runtime.md).

## Standard modules

The table lists the modules introduced by NexPro 8.0 and earlier. The [foundations API reference](../docs/foundations.md) lists the 8.8 additions. Import a module with an alias.

| Module | Exports |
| --- | --- |
| `std/collections` | `count`, `heap`, `push`, `pop`, `deque`, `append`, `append_left`, `pop_left`, `pop_right`, `get_default` |
| `std/csv` | `parse`, `stringify`, `validate` |
| `std/date` | `parse`, `add_days`, `days_between` |
| `std/decimal` | `parse`, `round`, `format` |
| `std/dict` | `has`, `remove`, `merge`, `values`, `items` |
| `std/file` | `open`, `read`, `read_line`, `write`, `close` |
| `std/http` | `app`, `route`, `dispatch`, `json`, `html`, `response_data`, `serve` |
| `std/iter` | `from`, `next`, `close` |
| `std/json` | `parse`, `stringify` |
| `std/lightgbm` | `fit`, `predict`, `score` |
| `std/linked_list` | `new`, `append`, `insert`, `remove`, `to_list` |
| `std/list` | `insert`, `pop`, `remove`, `unique`, `map`, `filter`, `find`, `group_by`, `sort_by`, `reduce`, `zip`, `enumerate`, `flat_map` |
| `std/math` | `abs`, `round`, `sqrt` |
| `std/matplotlib` | `bar`, `line` |
| `std/mongo` | `connect`, `find`, `insert`, `close` |
| `std/mysql` | `connect`, `execute`, `begin`, `commit`, `rollback`, `close` |
| `std/numpy` | `array`, `shape`, `dtype`, `values`, `add`, `matmul`, `mean` |
| `std/pandas` | `from_rows`, `from_csv`, `rows`, `to_csv`, `fill_null`, `group_sum` |
| `std/path` | `join`, `list`, `mkdir`, `exists` |
| `std/queue` | `new`, `enqueue`, `dequeue`, `peek`, `to_list` |
| `std/record` | `from_dict`, `to_dict`, `update` |
| `std/seaborn` | `bar` |
| `std/set` | `new`, `has`, `add`, `discard`, `union`, `intersection` |
| `std/sklearn` | `fit`, `predict`, `score` |
| `std/sqlite` | `connect`, `execute`, `begin`, `commit`, `rollback`, `close` |
| `std/stats` | `mean`, `median`, `count_by` |
| `std/statsmodels` | `ols` |
| `std/table` | `join`, `duplicates` |
| `std/template` | `compile`, `render` |
| `std/tensorflow` | `fit`, `predict`, `score` |
| `std/text` | `replace`, `find`, `contains`, `starts_with`, `ends_with`, `parse_int`, `parse_float` |
| `std/torch` | `fit`, `predict`, `score` |
| `std/xgboost` | `fit`, `predict`, `score` |

[Course index](README.md)

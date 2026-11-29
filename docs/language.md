# NexPro language reference

This reference and the [grammar](grammar.md) and the [type reference](types.md) and [foundations reference](foundations.md) describe the supported language. The CLI interpreter and compiler use the same parser. A program is
UTF-8 text, typically saved with a `.pa` extension.

For the HTML value type, forms, and browser actions, see the [web platform](web-platform.md).

The [CSS API](css.md) generates stylesheets from NexPro programs.

## Source text and values

- Names and keywords are case-sensitive. A name starts with a letter or
  underscore and continues with letters, digits, or underscores.
- Whitespace separates tokens. Indentation and line breaks are for readability.
  A `#` outside a string starts a comment through the end of the line.
- Integers and decimals start with a decimal digit. Use `0.5` for a fraction
  below one. Unary `-` and `+` supply a sign. `float()` accepts additional
  forms such as `"1e3"`.
- Strings use single or double quotes. Supported escapes include newline
  (`\n`), tab (`\t`), escaped quotes, and an escaped backslash. A backslash
  before another character leaves that character as text.
- Boolean literals are `true` and `false`. A list uses square brackets and
  comma-separated expressions, including `[]` for an empty list.
- Reserved words are `say`, `function`, `return`, `import`, `if`, `else`,
  `end`, `while`, `true`, `false`, `null`, `elif`, `try`, `catch`, and `throw`. `and`, `or`, and `not` are also keywords. `repeat` is reserved.

## Expressions

| From tightest to loosest | Syntax |
| --- | --- |
| Primary expressions | Literals, variable names, calls, and grouped expressions |
| Indexing | `value[index]` |
| Exponentiation | `**` |
| Unary signs | `+value`, `-value` |
| Multiplicative operators | `*`, `/`, `//`, `%` |
| Additive operators | `+`, `-` |
| Comparison | `==`, `!=`, `<`, `<=`, `>`, `>=` |
| Logical negation | `not` |
| Logical conjunction | `and` |
| Logical disjunction | `or` |

Arithmetic at the same precedence groups left to right. Parentheses override
precedence. A comparison expression has one comparison operator. Operands and
call arguments evaluate left to right. Arithmetic and comparisons follow
Python value semantics. Division with `/` produces a floating-point result. Floor division rounds
toward negative infinity, so `-7 // 3` is `-3`. The remainder has the sign
of the divisor, so `-7 % 3` is `2`. These operators take integers and floats.
Power groups right to left. `2 ** 3 ** 2` is `512`, `-2 ** 2` is `-4`, and
`2 ** -2` is `0.25`. Power requires real results. To bound computation,
an integer power is rejected when the exponent times the bit length of the
base exceeds 1,000,000 bits (for absolute bases greater than 1).

An index starts at zero. Negative indexes count from the end. An invalid
index raises a runtime error. Use `len(value)` for the length of a string or
list. Indexing reads an item or character. Assignment targets a variable or an item in a named list or dictionary.

## Statements and functions

- `name = expression` assigns a value. `say expression` prints a value and a
  newline. Directly printed booleans appear as `true` or `false`.
- `if condition … else … end` chooses a block. `else` is optional.
  `while condition … end` reevaluates its condition before each iteration.
  Zero, empty strings, lists and dictionaries, `false`, and a missing return value are false
  in a condition.
- Define functions at the top level using `function name(parameters) … end`.
  Execute the definition before calling the function. Function names and
  variable names are looked up separately. Calls provide all required arguments. A trailing parameter can specify a default.
- Each call has its own local scope. Parameters and assignments inside a
  function are local. A read uses the local value if present and otherwise
  looks for a global variable.
- `return expression` exits the enclosing function, even inside a nested
  conditional or loop. A function with no executed return yields the
  missing value, printed as `null`. A call may also be a standalone statement.

## Built-in functions

| Function | Behavior |
| --- | --- |
| `len(value)` | Count characters, list items, or dictionary entries. |
| `int(value)` | Convert text or a numeric value to an integer. |
| `float(value)` | Convert text or a numeric value to a floating-point number. |
| `input()`, `input(prompt)` | Optionally print a prompt and read one line as text. Running out of lines raises a runtime error. |

A user-defined function of the same name takes precedence after its definition.
The browser reads the **Program input** box. The CLI and compiled Python read
standard input.

## Modules

Use `import "relative/path.pa"` at the top level. Paths are relative to the
importing file and must resolve within the entry file's directory. An import
includes a normalized path once at the position of its first import. Modules
share the program's top-level scope. Circular imports are errors.

The browser playground accepts sibling modules through its file picker.
The CLI supports nested module paths. Compiled Python includes imported
definitions and statements in a standalone script.


## Lists and loops added in 1.1

`for name in value … end` evaluates the iterable once and visits each list
item or string character in order. Each item is assigned in the current scope.
An empty iterable leaves the loop variable untouched. `break` exits the nearest
`for` or `while` loop and can appear inside a nested conditional.

`append(list, value)` mutates the list and returns the missing value. Other
variables referring to the same list see the added item. A loop iterating
over a list can see items appended before that iteration ends.


## Runtime errors added in 1.2

If execution fails, the first frame points to the failing operation in a
`.pa` file. Each following frame points to the call that entered the previous
function. Imported file names are preserved when running or compiling the
entry file. Compiled scripts embed the locations so the original files
are unnecessary when running the generated Python.


## Logic and loop continuation added in 1.4

`and`, `or`, and `not` produce boolean values using the same truth rules
as conditions. `and` skips its right operand when the left is false. `or`
skips its right operand when the left is true.

`continue` skips the remainder of the current iteration of the nearest
`for` or `while` loop. Like `for`, `in`, and `break`, it can still be used
as a variable or function name outside its control-flow syntax.


## Dictionaries added in 1.5

A dictionary maps keys to values, for example `{"name": "Ada", "score": 85}`.
Use `{}` for an empty dictionary and `student["name"]` to read a key.
Keys must be hashable values such as strings or numbers. Missing keys raise a
runtime error. A repeated key keeps the last assigned value.

Use `student["score"] = 90` to add or replace an entry. Indexed assignment also
works on list items, including chained indexes such as `student["scores"][0]`.
A `for` loop over a dictionary visits its keys in insertion order.


## Data built-ins added in 1.6

| Function | Behavior |
| --- | --- |
| `sum(items)` | Add the numbers in a list from left to right. An empty list returns `0`. |
| `min(items)` | Return the smallest number in a non-empty list. |
| `max(items)` | Return the largest number in a non-empty list. |
| `keys(record)` | Return a new list of dictionary keys in insertion order. An empty dictionary returns `[]`. |
| `get(record, key, default)` | Return the value for a key, or the supplied default if the key is absent. |

The numeric functions take a list of integers or decimals. Strings and
booleans raise a runtime error. An empty list raises an error for `min()`
and `max()`. The dictionary functions require a dictionary. `get()` requires
all three arguments and a hashable key. It keeps an existing value even if
that value is `0`, `false`, or the empty string.


## Text built-ins added in 1.7

| Function | Behavior |
| --- | --- |
| `trim(text)` | Remove leading and trailing Unicode whitespace. |
| `lower(text)`, `upper(text)` | Apply Unicode lowercase or uppercase conversion. |
| `split(text, separator)` | Split on a non-empty text separator. Adjacent separators and separators at the ends preserve empty fields. Splitting an empty string returns `[""]`. |
| `join(items, separator)` | Join a list of strings with the given text separator. An empty list returns the empty string. An empty separator is valid. |

These functions require text arguments where documented. `join()` also checks
that every item in its list is text. See the [name cleanup example](../examples/clean_names.pa).


## Module aliases

`import "module.pa" as module` initializes the file once per run in its own
namespace. Use `module.call()` or `module.value` for its top-level definitions.
An unaliased import continues to include statements in the importing scope.
See the [namespace example](../examples/namespaces.pa).


## Ranges and slices

`range(stop)` or `range(start, stop, step)` produces a list of integers
with an exclusive stop. The default step is 1, negative steps count down,
and a zero step raises an error. `sorted(items)` and `reverse(items)` return
new lists.

Use `items[start:stop]` or `items[start:stop:step]` on lists and strings.
Omitted bounds and negative offsets follow Python slice semantics. A list
slice can also be assigned using a list value.


## Standard modules

Import `"std/math"` with an alias for `abs()`, `round()`, and `sqrt()`.
Import `"std/json"` with an alias for `parse(text)` and `stringify(value)`.
The JSON module preserves Unicode and rejects non-finite numeric values.
See the [JSON student report](../examples/json_report.pa).


## Text and collection modules

Import `"std/text"`, `"std/list"`, or `"std/dict"` with an alias.

| Module | Function | Behavior |
|---|---|---|
| Text | `replace(text, old, new)` | Replace all occurrences and return a new string. |
| Text | `find(text, fragment)` | Return the first zero-based index, or `-1` when absent. |
| Text | `contains(text, fragment)` | Test whether a fragment occurs in a string. |
| Text | `starts_with(text, prefix)` | Test whether a string begins with the prefix. |
| Text | `ends_with(text, suffix)` | Test whether a string ends with the suffix. |
| Text | `parse_int(text)` | Read signed decimal integer text, or return `null` for invalid text. |
| Text | `parse_float(text)` | Read signed decimal text with an optional exponent, or return `null` for invalid or non-finite results. |
| List | `insert(items, index, value)` | Insert into the original list. Negative positions count from the end. Positions outside the list clamp to the beginning or end. |
| List | `pop(items, index)` | Remove and return the indexed item. The index defaults to `-1`. An invalid index raises an error. |
| List | `remove(items, value)` | Remove the first equal item and return `true`. Return `false` when absent. |
| List | `unique(items)` | Return a new list with the first occurrence of each value, in order. Accepts nested lists and dictionaries. |
| List | `map(items, function)` | Return the result of calling the function once per item, in input order. |
| List | `filter(items, predicate)` | Return the items whose predicate result is true in a condition. |
| List | `find(items, predicate)` | Return the first matching item, or `null` when there is no match. |
| List | `group_by(items, function)` | Group items in a dictionary by their computed keys. Groups appear in first-seen key order and retain input order within each group. |
| List | `sort_by(items, function, descending)` | Return a newly sorted list using the computed keys. Equal keys keep their original order. Omit `descending` for ascending order. |
| List | `reduce(items, function, initial)` | Call the function with the accumulator and item, from left to right. Return `initial` for an empty list. |
| Dictionary | `values(record)` | Return the values in insertion order. |
| Dictionary | `items(record)` | Return two-element `[key, value]` lists in insertion order. |
| Dictionary | `has(record, key)` | Test whether the key exists, regardless of its value. |
| Dictionary | `remove(record, key, default)` | Remove and return the value, or return the fallback when absent. Without a fallback, a missing key produces the missing value. |
| Dictionary | `merge(left, right)` | Return a shallow copy with both sets of entries. Right-hand values win on shared keys. |

Number parsing trims surrounding whitespace. Pass text using decimal digits,
with an optional sign. Float parsing also accepts a decimal point and
scientific notation, such as `"-.5e2"`. Blank text, base prefixes, separators,
and non-finite results yield `null`. Passing a non-text value raises a type
error. Use `??` to supply a fallback when appropriate.

### Passing functions as values

Refer to a declared function by its name without parentheses. For an
imported function, use the module alias and exported name, such as
`rules.quantity`. You can pass these values to collection helpers, store them
in variables, or call a variable that contains one. Variable reads prefer
local and global values of the same name. Calls keep existing function and
built-in name resolution before looking for a function stored in a variable.

Collection helpers visit a snapshot of the input in its original order.
For empty input, `map`, `filter`, and `sort_by` return empty lists and
`group_by` returns an empty dictionary. Group keys must be valid dictionary
keys, and sorting keys must be mutually comparable.

```nexpro
import "std/list" as lists

function quantity(row: dictionary) -> integer
    return row["quantity"] ?? 0
end

function add_quantity(total: integer, row: dictionary) -> integer
    return total + quantity(row)
end

rows = [{"quantity": 4}, {}, {"quantity": 6}]
say lists.map(rows, quantity)
say lists.reduce(rows, add_quantity, 0)
```

This prints `[4, 0, 6]` and `10`.

### Anonymous functions

Write `|item| expression` for a one-parameter function or
`|total, item| expression` for a two-parameter function. Use `|| expression`
for zero parameters. The body is a single expression whose value is returned.
Anonymous functions can read variables from the scope where they were created,
including after that scope's function has returned. They read the current
bindings at call time. Each invocation binds its own parameters.

```nexpro
import "std/list" as lists
import "std/text" as text

minimum = 3
cells = ["5", "bad", "3", "2"]
kept = lists.filter(cells, |cell| (text.parse_int(cell) ?? 0) >= minimum)
ordered = lists.sort_by(kept, |cell| text.parse_int(cell))
say lists.map(ordered, |cell| text.parse_int(cell))
```

This prints `[3, 5]`.

## Optional values and arguments

`null` represents a missing value. It is false in a condition, prints as
`null`, and corresponds to JSON `null`. A function that reaches the end
without returning also yields `null`. Use `type_of(value)` to get `null`,
`boolean`, `integer`, `float`, `string`, `list`, `dictionary`, or
`function` as text for these values.

Required parameters come before defaulted parameters. Omitted defaults are
evaluated in parameter order on each call, so a default can use earlier
parameters. Passing `null` explicitly supplies a value.

The expression `value ?? fallback` uses the fallback only when the left
side is `null`. A direct lookup on the left, such as `row["discount"] ?? 0`,
also uses the fallback if the dictionary key is missing. A list index out of
range or an error while evaluating an inner lookup still raises an error.
Zero, false, and empty values are preserved. `??` binds less tightly than
`or` and chains evaluate from left to right.

`elif` adds a condition to an `if` block. Only the first matching branch
runs. An optional `else` handles the remaining cases. See
[the invoice example](../examples/invoice_total.pa).

### Optional field and index access

Use `customer?.name` to read a record field only when the receiver is
present. Use `stock?[sku]` to get a dictionary value, or `null` when the
receiver is `null` or the key is missing. Optional indexing also produces
`null` for an out-of-range list or string index. When the receiver is
`null`, the index expression is skipped. Each step is guarded separately,
as in `invoice?.customer?.name`. Invalid receiver types, wrong index types,
and errors raised while evaluating the index still raise errors. Optional
access is read-only.

## Typed functions

Function annotations are optional:

```nexpro
function total(quantity: integer, unit_price: integer = 3) -> integer
    return quantity * unit_price
end

say total(4)
```

NexPro checks annotated parameters after binding defaults and named
arguments, then checks the return value when the function exits. An implicit
return supplies `null`. Use the same type names as for record fields, including
a local record name or a qualified name such as `inventory.Item`. Named
record annotations require an instance of that specific record. Values are
checked without conversion. Structured errors use `function_parameter_type`
or `function_return_type` and report the expected and actual types.

### Nullable annotations

Add `?` after a record field, parameter, or return type to allow `null`
alongside values of the annotated type. Parameters and record fields still
need a value unless they have a default. A default applies when the value is
omitted. An explicit `null` is passed through to the function or record.

```nexpro
record Customer(name: string)
record Invoice(customer: Customer? = null)

function discount(value: integer? = 5) -> integer?
    return value
end

say discount()
say discount(null)
say discount(0)
```

This prints `5`, `null`, and `0`. A nullable named record still requires
an instance of the specific record when the value is present.

### Typed lists and dictionaries

Use `list[T]` or `dictionary[K, V]` on a record field, function parameter,
or return value. Types can be nested, for example
`dictionary[string, list[integer?]]`. Use `?` after the closing bracket to
make the collection itself nullable. An empty collection passes its
element checks.

NexPro checks contents when a record field is set or a function receives
or returns a value. A mismatch reports a path such as `invoices[1]` or
`stock['A']` in `error["details"]["path"]`. These annotations validate
the collection at that boundary. To check an in-place edit, pass or
assign the collection through an annotated boundary again. Named record
elements must already be instances of the declared record type.

## List comprehensions

Use `[expression for item in iterable]` to create a list or add
`if condition` after the iterable to filter it. The iterable is evaluated
once. NexPro evaluates the filter before the result expression for each
item and preserves iteration order. The loop name is local to the
comprehension, and a callback created inside it captures its own iteration's
binding.

```nexpro
record Stock(sku: string, quantity: integer)

function shortages(rows: list[Stock], minimum: integer) -> list[string]
    return [row.sku for row in rows if row.quantity < minimum]
end

rows = [Stock("A", 1), Stock("B", 9), Stock("C", 2)]
reorder = shortages(rows, 3)
say reorder
say reorder?[9] ?? "No item at that index"
```

This prints `['A', 'C']` and `No item at that index`.

## Recoverable errors

Use `try … catch message … end` to handle runtime errors in a block. The
handler runs only if the protected block fails. The error variable receives
the message as a string in the current scope, and the handler may use normal
control flow. A failure in the handler can be caught by an enclosing block.
Syntax and import failures are reported before execution and cannot be caught.

Use `throw "reason"` to signal a runtime error. An unhandled error includes
the original `.pa` source location and its call stack. See
[the recoverable CSV example](../examples/recover_csv.pa).

## Queues, linked lists, and statistics

Import each module with an alias. Both collection types support `len()`.
Their `to_list()` functions make shallow snapshots suitable for JSON or CSV.
`type_of()` reports `queue` or `linked_list` for these collection values.

| Module | Function | Behavior |
|---|---|---|
| `std/queue` | `new(items)` | Create a FIFO queue. The initial list is optional. |
| Queue | `enqueue(queue, value)` | Add a value to the back of the existing queue. |
| Queue | `dequeue(queue)` | Remove and return the first value. An empty queue raises an error. |
| Queue | `peek(queue)` | Read the first value without removing it. An empty queue raises an error. |
| Queue | `to_list(queue)` | Return values from front to back. |
| `std/linked_list` | `new(items)` | Create a singly linked list. The initial list is optional. |
| Linked list | `append(linked, value)` | Add to the tail in constant time. |
| Linked list | `insert(linked, index, value)` | Insert at a zero-based position, including the position just past the last item. |
| Linked list | `remove(linked, index)` | Remove and return the item at that position. An invalid or negative index raises an error. |
| Linked list | `to_list(linked)` | Traverse the chain and return the values in order. You can also iterate directly with `for`. |
| `std/stats` | `mean(items)` | Return the arithmetic mean of a non-empty list of finite numbers. |
| Statistics | `median(items)` | Return the middle value, or the mean of the middle pair. Rejects empty input and non-finite numbers. |
| Statistics | `count_by(items, key)` | Count hashable values into a dictionary. With an optional key, count by that field in each record. An empty input yields an empty dictionary. |

See the [dispatch summary example](../examples/dispatch_summary.pa).

## Structured errors

Use `catch (error) … end` for a dictionary with `code`, `message`, `file`,
`line`, and `function`. Location fields are `null` when unavailable.
Plain `catch message` still receives the message string. Codes include
`csv_missing_columns`, `invalid_integer`, and `division_by_zero`.
Use `throw "code", "message"` to signal a custom code. The one-argument
form uses the code `thrown`.

See [the inventory example](../examples/structured_inventory.pa) for errors
that stop an import and errors that affect only the current row.

## Named arguments

Call a NexPro-defined function with parameter names, such as
`invoice_total(1000, 2, discount = 10)`. Positional arguments come first.
Named arguments may appear in any order and can fill required or optional
parameters. Duplicate and unknown names are errors. Built-ins and standard
library functions take positional arguments. See
[the named invoice example](../examples/named_invoice.pa).

## Structured records

Declare a reusable shape at the top level with
`record Invoice(number, amount_cents, currency = "USD")`. Call the
record name as a constructor. Required fields must be supplied, and
defaults are evaluated per call in declaration order. Constructors accept
named arguments and can be exported by a module.

Read and update existing fields using dictionary indexing. A record retains
its declared fields. Adding or removing a field raises a runtime error.
`type_of()` returns `record`. JSON exports a record as an ordinary JSON
object. Decoding the object produces a dictionary. See
[the invoice record example](../examples/invoice_record.pa).

### Typed fields

Use an annotation such as `record Invoice(number: string, amount_cents: integer, paid: boolean = false)`
to check values at construction and indexed assignment. Unannotated fields
accept any value. Annotations match `type_of()` exactly. Supported names are
`null`, `boolean`, `integer`, `float`, `string`, `list`, `dictionary`,
`record`, `queue`, and `linked_list`. Annotations apply to the field's value
itself. They do not validate the contents of a collection or convert values.

A mismatch raises `record_field_type` and leaves the field's existing value
intact. In `catch (error)`, the `details` dictionary contains `record`,
`field`, `expected`, and `actual`. Invalid defaults are reported when used.
See [the typed invoice example](../examples/typed_invoice.pa).

### Dot access

Read or update a record field with `invoice.paid` or `invoice.paid = true`.
Use `invoice[key]` for computed field names. Dot access and indexing share
the same field value and type checks. Dot access can follow a nested field,
index, or call, such as `orders[0].invoice.paid`.

Imported aliases take precedence in names such as `models.invoice`. Use
them to read exports and call module functions. You can update a field of
an exported record, but assignment cannot replace the export itself.
See [the record fields example](../examples/record_fields.pa).

### Converting records and dictionaries

Import `"std/record" as records`. Call
`records.from_dict("Invoice", {"amount_cents": 1800, "number": "INV-001"})`
to call a visible record constructor with the dictionary entries as named
arguments. Use an alias-qualified name such as `"models.Invoice"` for an
imported constructor. Missing fields, unknown fields, defaults, and types
follow the same rules as a direct constructor call. CSV cells are strings.
Convert cells such as amounts to integers before constructing the record.

Use `records.to_dict(invoice)` for a new, ordinary dictionary containing the
fields in declaration order. Nested values are shared with the source record.
See [the CSV invoice import example](../examples/csv_invoice_records.pa).

### Record validation rules

Add one or more `where "rule_name", condition, "error message"` clauses after
a record declaration. The condition sees field names as local variables.
Rules are evaluated in declaration order at construction and before field
assignment. Rules can use expressions but cannot call functions.

A false condition raises `record_rule`. A structured catch receives the
message, and `details` contains the record and rule names. A failed
assignment preserves the previous value. Dictionary conversion also
applies the record's rules. See [the validated CSV example](../examples/validated_invoice.pa).

### Atomic record updates

`records.update(invoice, {"subtotal": 400, "discount": 100})` validates field
names and types, then checks the rules against the combined candidate.
The original record is updated in place and returned on success. On failure
all its fields retain their previous values. Use this operation when two
fields must change together to satisfy a rule.
See [the atomic invoice example](../examples/atomic_invoice.pa).

### Nested record types

A field may name a record constructor, such as `customer: Customer` or
`customer: models.Customer`. The constructor must be visible from the
record's declaration scope when the containing record is constructed.
Two definitions with the same name still represent different record types.

Assign or pass an instance of the declared type in ordinary code.
`records.from_dict()` also converts nested dictionaries for fields with
named record types. Each nested constructor applies its own defaults, type
checks, and rules. A structured error from nested conversion includes
`details["path"]`, such as `customer.email`. Rules are checked when the
record that defines them is constructed or updated. Mutating an inner record
runs its own rules. See [the nested invoice example](../examples/nested_invoice.pa).

## Explicit module exports

Write `export name, OtherName` at the top level to expose functions or
record constructors. Each name must be declared in that module. An explicit
export list keeps helpers and globals private to the module. Import that
module with an alias. Modules without an export list preserve the legacy
behavior of aliased and unaliased imports.

## Local packages

Use a top-level `[dependencies]` table in `nexpro.toml` to map dependency
names to directories relative to the manifest. Each dependency has its own
project manifest and an existing `.pa` entry. A sibling package path is
supported. Import an entry with an alias, for example
`import "pkg/rules" as rules`. A package resolves its own dependency names
and relative imports. Run `nexpro deps` to inspect resolved entry points and
diagnose missing dependencies or cycles.

Declare a package's release version in its own manifest:

```toml
[project]
entry = "invoice.pa"
version = "1.0.0"
```

The consumer can require that version or a bounded range:

```toml
[dependencies]
rules = { path = "../invoice-rules", version = ">=1.0.0,<2.0.0" }
```

Versions use three numeric components. Constraints support exact versions,
`=`, `==`, `<`, `<=`, `>`, and `>=`. Separate clauses with commas to require
all of them to match. A constrained dependency must declare a version. Each
constraint is checked against the package at its specified path before code
runs or a bundle is created. Existing dependencies written as a directory
string can use packages with or without versions.

## CSV validation

Import `"std/csv" as csv` and call `csv.validate(text, schema)`. The schema
maps required column names to `"text"`, `"integer"`, `"nonnegative_integer"`,
`"number"` (finite), or `"boolean"` (`true` or `false`, case-insensitive).
Empty or whitespace-only required cells are invalid. Extra columns remain
text. Numeric and boolean cells are converted to values in the returned rows.

```nexpro
import "std/csv" as csv

report = csv.validate("sku,quantity\nA,5\nB,-1\n",
                      {"sku": "text", "quantity": "nonnegative_integer"})
say report["accepted"]
say report["rejected"]
say report["issues"][0]["line"]
```

The report includes `rows`, `issues`, `accepted`, `rejected`, and `complete`.
Each issue contains the physical starting `line`, a `column` name or `null`
for a whole-row issue, and a `message`. The parser can continue after a row
with invalid values or the wrong number of cells. A bad header or invalid
CSV quoting sets `complete` to false. Check that flag before using the rows
to make decisions about the entire file.

For a browser tool that displays its own CSV report, use
`csv_field(label, null, "", false)` to pass the uploaded text through to
`csv.validate`. Ordinary CSV fields keep their automatic validation by
default. See the [Inventory Reconciliation project](../projects/inventory-reconciliation/).


## NexPro 6.0 data transformations

For step-by-step exercises, see the [Learn NexPro 6.0 lessons](../learn%20nexpro/README.md#data-processing-in-nexpro-60).

### Dictionary comprehensions and destructuring

`{row["sku"]: row["quantity"] for row in rows if row["quantity"] > 0}`
builds a dictionary in input order. When two keys compare equal, the last
value wins and the key keeps its first insertion position. Both list and
dictionary comprehensions support a destructured loop binding:

```nexpro
import "std/dict" as dict
stock = {"A": 3, "B": 0}
[sku, quantity] = ["C", 7]
low = {key: count for [key, count] in dict.items(stock) if count < 2}
say f"{sku}: {quantity}"
say low
```

A binding such as `[sku, quantity]` expects a list of exactly two values.
An arity or shape mismatch raises `invalid_binding` before assigning any
names. Use `list.zip(left, right)` for pairs up to the shorter list,
`list.enumerate(items)` for zero-based index and value pairs, and
`list.flat_map(items, function)` to concatenate the lists returned by a callback.

Interpolated strings use `f"SKU {sku}"`. Each field is a NexPro expression
evaluated once in order. Double braces write literal braces. The string
uses NexPro's text spellings for booleans and `null`.

### Decimals and dates

`std/decimal.parse(text)` reads up to 34 decimal digits from signed text.
Decimal arithmetic supports addition, subtraction, multiplication, division,
and comparison with integers or decimals. If an arithmetic result needs
more precision than the 34-digit context, it raises `decimal_inexact`.
`std/decimal.round(value, places, mode)` rounds explicitly with `half_even`
(the default) or `half_up`. `std/decimal.format(value)` returns plain decimal
text, which can be written as a JSON string to preserve its exact value.

`std/date.parse(text)` requires a valid calendar date in `YYYY-MM-DD` form.
`add_days(date, amount)` shifts by a signed integer number of days, and
`days_between(start, end)` returns the signed difference. Use `decimal`
and `date` as annotations on fields, parameters, or return values.

### Record conversion, unions, aliases, and matching

`records.from_dict` recursively converts named record values inside typed
lists and dictionary values. It creates new collections and reports failures
at paths such as `invoice.items[2].quantity`. For a union containing
multiple record types, create the intended record explicitly before
passing it through the union boundary.

```nexpro
type Document = Invoice | CreditNote
type Batch = list[Document]
```

A union accepts a value that satisfies any alternative. Parentheses group
a nullable union, as in `(Invoice | CreditNote)?`. Aliases are local to their
source file, can refer to later declarations in that file, and cannot be
cyclic.

Use `match document` with `case is Invoice as invoice` for type matching
or `case value "cancel"` for value matching. Branches run in source order,
and only the first match runs. `else` is optional. A type case can bind
the original value in the surrounding function or program scope.

### Table joins

Import `"std/table"` with an alias. `join(left, right, key, right_key)`
returns `matches`, `left_only`, and `right_only`. Matched entries are pairs
in left-row order, and multiple right matches follow right-row order. Omit
`right_key` to use the same key column on both sides. `duplicates(rows, key)`
returns repeated keys in first-seen order. A missing key raises
`missing_table_key` with the row index and column name.

See the [supplier reconciliation program](../examples/supplier-reconciliation/)
for a complete workflow.

## General-purpose programming in NexPro 6.8

### Scope and function calls

Use `pass` for an explicit no-op. Inside a function, `global name = value`
writes to the current module's global scope. Ordinary assignment still
writes to the local scope. Recursive functions should include a base case.

A function can end its parameters with `*args` and `**kwargs`. These names
receive extra positional values as a list and extra named values as a
dictionary. At a call, unpack a list or tuple with `*` and a text-keyed
dictionary with `**`. A duplicate named value raises an error.

A nested named function captures the enclosing scope and can be returned
or passed to another function. Add `decorated by wrapper` after the function
signature to apply a function that accepts the original and returns a
callable. Multiple decorators are applied from right to left.

### Collections and iteration

Tuple literals use `(left, right)`, `(only,)`, or `()`. Destructuring accepts
lists and tuples. Sets created with `std/set.new` keep unique hashable
values in insertion order. `std/collections` adds counting, a minimum
heap, a double-ended queue, and default-value lookup. Dictionaries
preserve insertion order.

Use `generator function rows()` and `yield value` for lazy production.
Iterate with `for` or use `std/iter.next` to get a dictionary with `done`
and `value`. Exhaustion sets `done` to true even though a yielded value
can also be `null`. A generator may omit its return annotation or use
`iterator`. Call `std/iter.close` when leaving a generator early and cleanup
is required. Generator cleanup blocks cannot yield.

### Classes and interfaces

Declare a class with `class Name ... end`. Methods are declared with
`function` and take `self` as their first required parameter. The constructor
method is named `init`. Calling the class creates an object and calls its
constructor if present. Reading a method from an object returns a bound
function. Use underscore-prefixed names for members accessible only
during methods of their declaring class on that instance.

Use `extends Base` for single inheritance. An `abstract name` entry requires
a method implementation before a class can be instantiated. An interface
uses `interface Name` and one or more `method name` declarations. Use
`implements Name` after the class name or base class to require those
public methods. A class may list multiple interfaces. Interface contracts
check method names at construction and accept implementations in type
annotations.

### Typed exception handling

Declare `exception BadRow` and use `throw BadRow("message")`. Use
`catch (error: BadRow)` for the declared code, a built-in selector such as
`ZeroDivisionError`, or a string such as `"missing_key"` for an exact code.
Handlers are tried in order. Put an untyped catch last. Use `rethrow`
inside a handler to propagate the active error. `finally` runs when
leaving the protected block, including by return or an error. Existing
structured and plain catches still work.

[Learn NexPro examples](../learn%20nexpro/README.md#general-purpose-programming-in-nexpro-68)

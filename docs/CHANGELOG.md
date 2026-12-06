# Changelog

All notable changes to NexPro will be documented here.

---

## Unreleased

- Added incremental CSV validation for text and for local UTF-8 files with an explicit I/O grant.
- Added an ASGI adapter for NexPro JSON APIs.
- Added checksummed package installation from HTTPS registries.
- Added a whitespace formatter with check, preview, and write modes.
- Enabled static type diagnostics in the Playground and VS Code.

## v13.0.0

- Added worker task groups, timers, concurrent HTTP and socket operations, and event emitters.
- Added shared byte views and exact regional formatting for en-US and bn-BD.
- Added public metadata and interface-constrained plugin dispatch.
- Added Group Chat, Regional Reports Dashboard, Plugin Documentation, and an archived COVID-19 Tracker.
- Added four English lessons and verified interpreter, compiled Python, and browser output.

## v12.3.0

- Added math and bit operations, text and JSON utilities, and an HTML image-link extractor.
- Added bounded downloads and attachments, URL form validation, sessions, CSRF verification, and multipart uploads.
- Added image resizing, structured logging, fixtures, and test doubles.
- Added server application examples and seven English course lessons.

## v11.6.0

- Added std/css for style rules, native nesting, media and support queries, and keyframes.
- Added fourteen generated pages and six English lessons on the cascade, responsive layout, styling and motion.
- Verified standalone compiler parity, computed browser styles, forms, counters and reduced motion.

## v11.0.1

- Aligned class method resolution and assignment diagnostics in both execution modes.
- Added static checks for standard library calls and constant rebinding in loops and other bindings.
- Enforced parameter annotations on reassignment and checked list and dictionary writes through aliases.
- Made dependency locks portable across LF and CRLF checkouts, retaining format 1 compatibility.
- Updated installation guidance and moved lexer-only snippets into test fixtures.

## v11.0.0

- Added structured HTML documents, metadata, asset names, table helpers, and escaped text and attributes.
- Added typed form validation, declarative DOM events, and same-origin browser API requests.
- Added audio and video builders, captions, sandboxed frames, and byte-range media responses.
- Added four NexPro web examples, eleven lessons, and browser parity coverage.

## v10.2.0

- Added buffered text and binary streams with managed handles.
- Added bounded worker pools, cooperative cancellation, channels, and scoped mutexes.
- Added HTTP requests, URL utilities, and framed TCP connections.
- Added NDBC for SQLite and MySQL with cursors, transactions, and bounded connection pools.
- Added an optional local vision adapter, typed example package, and five Learn NexPro lessons.

## v8.8.0

- Added CLI program arguments, constant bindings, public static methods, and superclass method references.
- Added typed fixed arrays, custom sorting, Unicode text builders, regular expressions, lazy streams, and optional helpers.
- Added chained errors, local and zoned date/time, elapsed durations, calendar periods, and a reproducible memory profile.
- Added IntelliJ setup instructions and runnable language foundations examples.

## v8.7.0

- Added typed local bindings and opt-in static checks with `nexpro check --types`.
- Added null and match narrowing, typed interface methods, and inferred generic function types.
- Added tagged enums and exhaustive match checks.
- Extended static checking to imported signatures from aliased modules and local packages.
- Updated Supplier Reconciliation and added four Learn NexPro lessons.

## v8.0.0

- Completed the 7.1–8.0 scientific Python roadmap with optional local adapters.
- Added numeric arrays, dataframes, PNG charts, and ordinary least-squares summaries.
- Added scikit-learn, XGBoost, and LightGBM training, scoring, and prediction.
- Added optional TensorFlow/Keras and PyTorch CPU dense regression.
- Added five Learn NexPro lessons and a reproducible demand forecast example.

## v7.0.1

- Start the loopback server without a hostname lookup.

## v7.0.0

- Completed the 6.9–7.0 roadmap in one language release.
- Added permissioned file and path operations, SQLite transactions, and optional MySQL and MongoDB adapters.
- Added dependency locking and immutable source artifacts for directory-backed registries.
- Added escaped HTML templates, HTTP route dispatch, and a loopback server.
- Added a SQLite-backed Stock API and five Learn NexPro lessons.

## v6.8.0

- Completed the 6.1–6.8 roadmap in one language release.
- Added explicit global assignment, pass, variadic arguments and unpacking, nested functions, and decorators.
- Added tuples, deterministic sets, counters, heaps, deques, default lookup, iterators, and generators.
- Added classes, methods, constructors, single inheritance, explicit interfaces, abstract methods, and private members.
- Added named exception constructors, ordered typed catches, rethrow, and finally.
- Added eight Learn NexPro lessons and updated Supplier Reconciliation to use a generator, a set, and a nested variadic helper.

## NexPro 6.0 repository updates

- Added ten advanced projects with editable live demos and documented samples.
- Updated Learn NexPro to 51 lessons with a language inventory and an advanced project lab.

## v6.0.0

- Added dictionary comprehensions, list destructuring, string interpolation, and collection helpers.
- Added exact decimal operations, explicit rounding, and ISO calendar dates.
- Added collection-aware record conversion, unions, matching, and type aliases.
- Added table joins, duplicate detection, and a supplier reconciliation example tested in both execution modes.

## v5.14.0

- Added list comprehensions with optional filters and scoped iteration variables.

## v5.13.0

- Added optional field and index access with short-circuit handling of null receivers.

## v5.12.0

- Added nested list and dictionary annotations with element-level error paths.

## v5.11.0

- Added expression-bodied anonymous functions with lexical closures.

## v5.10.0

- Added safe decimal parsing with `std/text` functions `parse_int` and `parse_float`.

## v5.9.0

- Added nullable annotations for record fields and function parameters and returns.

## v5.8.0

- Added stable key-based sorting, grouping, and left-to-right reduction for lists.

## v5.7.0

- Added optional checked function parameter and return annotations, including named record types.

## v5.6.0

- Added lazy null coalescing with `??` and direct dictionary lookup fallbacks.

## v5.5.0

- Added function values, list callbacks, and dictionary value and item accessors.

## v5.4.0

- Added release versions and dependency constraints for local packages.
- Added package versions and requirements to `nexpro deps`, with `--paths` for the original path-only output.
- Published Inventory Reconciliation as a standalone Playground tool.

## v5.3.0

- Added `csv.validate` for typed rows, line-numbered issues, and row totals.
- Added an inventory reconciliation project that compares two stock CSVs.

## v5.2.0

- Added expected and actual output and recent statement locations to named test failures in the CLI and Playground.
- Preserved the importing call site when a module fails during initialization.

## v5.1.0

- Added `nexpro check --project` for the project entry and native test files.
- Shared diagnostic fields and import or export hints across the CLI, VS Code, and Playground.

## v5.0.0

- Verified the project workflow across the CLI, generated Python, and the browser.
- Added a reusable invoice package, a second consumer, and a Learn NexPro walkthrough.

## v4.12.0

- Added named manifest tests and portable Playground bundles.

## v4.11.0

- Added local package dependencies and the `nexpro deps` command.

## v4.10.0

- Added explicit module exports for functions and record constructors.

## v4.9.1

- Forms declared in aliased modules now render and receive the submitted values.
- Browser numeric fields reject integers outside the exact input range. Project
  reports preserve large integer results and their raw JSON digits.
- The site serves its pinned Pyodide runtime and CI builds and tests the browser.
- Added Apache 2.0 licensing and an invoice workflow to Learn NexPro.

## v4.7–4.9

- Added named record rules, atomic updates, and nested record types.
- Added recursive dictionary conversion with field paths in errors.

## v4.4–4.6

- Added typed record fields and made dot and index writes use the same checks.
- Added conversions between records and dictionaries in `std/record`.

## v4.1–4.3

- Added structured catches, named arguments, and fixed-field record constructors.

## v3.7–4.0

- Added floor division, remainder, exponentiation, and text, list, and dictionary modules.
- Added null, default arguments, elif, and recoverable runtime errors.
- Added queues, linked lists, and statistics.

## v3.1–3.6

- Added browser forms, CSV processing and downloads, and shareable standalone tools.
- Added dropdowns, checkboxes, field validation, and CSV upload fields.

## v3.0.0

- Added aliased modules with isolated globals, slices, ranges, and standard math and JSON modules.
- Added VS Code source debugging, completion, hover help, and cross-platform CLI validation.
- Added project manifests, a starter command, and a NexPro test runner.
- Added execution benchmarks and regression tests for upgrading from 2.0.

## v2.0.0

Stable release of the text functions, editor diagnostics, and execution
tracing introduced in 1.7 through 1.9. See the [upgrade guide](UPGRADING.md)
for compatibility and tooling details.

## v1.9.0

Added execution tracing in the CLI, browser playground, and VS Code.

## v1.8.0

Added JSON syntax diagnostics and VS Code checks on save.

## v1.7.0

Added `trim()`, `lower()`, `upper()`, `split()`, and `join()`.

## v1.6.0

Added `sum()`, `min()`, `max()`, `keys()`, and `get()`, plus a student report example.

## v1.5.0

Added dictionaries and indexed assignment for dictionary entries and list items.

## v1.4.0

Added short-circuit logical operators and `continue`.

## v1.3.0

Added a VS Code extension with syntax highlighting and the **Check Syntax** command.

## v1.2.0

Runtime errors include NexPro file names, line numbers, and function call frames.

## v1.1.0

Added `for`, `break`, and `append()`.

## v1.0.0

First stable release. The language reference, grammar, installation guide, and
tutorial describe the supported 1.0 behavior.

- Interpret, syntax-check, and compile `.pa` programs with the CLI or playground.
- Use functions, control flow, lists, program input, and relative module imports.
- Install the universal Python wheel from the GitHub release.

## v0.3.0

Release Date:
2026

## Added

- Professional CLI

- Character Based Lexer

- Token System

- AST (Abstract Syntax Tree)

- Recursive Descent Parser

- Runtime Environment

- Interpreter

- Variables

- Strings

- Numbers

- Arithmetic Operators

- Parentheses

- Operator Precedence

- Examples

- Tests

- Professional Error System

---

Initial Stable Release.

<p align="center">
  <img src="web/nexpro-icon.png" alt="NexPro language logo" width="112" height="112">
</p>

<h1 align="center">NexPro</h1>

<h1 align="center">History of NexPro</h1>

NexPro began in August 2026 as a small programming language with a lexer,
parser, interpreter, and command-line interface. It grew into a language for
writing calculations and business rules, validating CSV and JSON data, and
turning programs into shareable browser tools.

<h2 align="center">Inventor and creator </h2>

<p align="center"> <img src="https://avatars.githubusercontent.com/u/197221117?v=4&amp;s=192" alt="Probal Dhali's GitHub profile image" width="144" height="144"> </p>

**Probal Dhali** created NexPro and maintains its public repository as
**@probal2005**. His public profile describes him as a computer science and
engineering student interested in AI, machine learning, and practical
problem-solving. The Python package credits him as the language's author.

[GitHub profile](https://github.com/probal2005) · [Portfolio](https://probaldhali.vercel.app/) · [Package authorship](pyproject.toml)

## Origins

The public repository opened on **4 August 2026**. The earliest commits
established tokenization, parsing, execution, and the CLI. The first working
implementation was marked **0.1.0**. The **0.2.0** and **0.3.0** milestones
added variables and numbers. The August work continued with a more complete
lexer, grammar, and abstract syntax tree.

[Initial project structure](https://github.com/probal2005/NexPro/commit/0c36f06) · [First working implementation](https://github.com/probal2005/NexPro/commit/84c8330) · [0.3.0 milestone](https://github.com/probal2005/NexPro/commit/47b76ac)

## Release milestones

| Version | What changed | Development record |
|---|---|---|
| **0.5–0.9** | Added compilation to standalone Python and launched the browser Playground. Functions, local variables, decisions, loops, lists, input, and modules expanded what a program could do. | [Compiler milestone](https://github.com/probal2005/NexPro/commit/3db1070) · [Playground launch](https://github.com/probal2005/NexPro/commit/483595f) |
| **1.0–2.0** | The stable CLI established a workflow for checking, running, and compiling programs. Dictionaries, text operations, tracing, diagnostics, and VS Code language support followed. | [1.0.0](https://github.com/probal2005/NexPro/releases/tag/v1.0.0) · [2.0.0](https://github.com/probal2005/NexPro/releases/tag/v2.0.0) |
| **2.1–3.0** | Aliased imports gave modules independent namespaces. Math and JSON libraries, project manifests, a test runner, and VS Code debugging helped organize and verify larger projects. | [3.0.0](https://github.com/probal2005/NexPro/releases/tag/v3.0.0) |
| **3.1–3.6** | Programs gained browser forms, CSV uploads and downloads, and shareable links that opened standalone tools. | [3.1.0](https://github.com/probal2005/NexPro/releases/tag/v3.1.0) · [3.6.0](https://github.com/probal2005/NexPro/releases/tag/v3.6.0) |
| **3.7–4.0** | Added floor division, remainder, and exponentiation, followed by default arguments, null, elif, and recoverable runtime errors. Queues, linked lists, and statistics broadened the standard library. | [3.7.0](https://github.com/probal2005/NexPro/releases/tag/v3.7.0) · [4.0.0](https://github.com/probal2005/NexPro/releases/tag/v4.0.0) |
| **4.1–4.6** | Structured errors and named arguments made validation easier to handle. Records gained required fields, defaults, type annotations, dot access, and dictionary conversion. | [4.1.0](https://github.com/probal2005/NexPro/releases/tag/v4.1.0) · [4.6.0](https://github.com/probal2005/NexPro/releases/tag/v4.6.0) |
| **4.7–4.9** | Records gained named business rules, atomic updates, and nested types with error paths such as `customer.email`. | [4.7.0](https://github.com/probal2005/NexPro/releases/tag/v4.7.0) · [4.9.0](https://github.com/probal2005/NexPro/releases/tag/v4.9.0) |
| **4.9.1 · 28 November 2026** | Adopted Apache 2.0, fixed form previews in imported modules, and preserved large integer results in browser reports. The Playground began serving its own pinned runtime, and browser tests joined GitHub CI. | [4.9.1](https://github.com/probal2005/NexPro/releases/tag/v4.9.1) |
| **4.10–5.0** | Added explicit module exports, reusable local packages, named tests, and portable Playground projects. The invoice project demonstrates running, testing, and sharing a multi-file tool. | [5.0.0](https://github.com/probal2005/NexPro/releases/tag/v5.0.0) |
| **5.1–5.14** | Added project diagnostics, named-test traces, CSV validation, package version checks, callbacks, typed and nullable values, optional access, and list comprehensions. | [5.14.0](https://github.com/probal2005/NexPro/releases/tag/v5.14.0) |
| **6.0** | Added exact decimals, calendar dates, dictionary comprehensions, destructuring, interpolation, pattern matching, type aliases, and table joins. A supplier reconciliation program demonstrates the new features together. | [6.0.0](https://github.com/probal2005/NexPro/releases/tag/v6.0.0) |
| **6.8** | Delivered the 6.1–6.8 roadmap with variadic and nested functions, decorators, specialized collections, generators, classes, interfaces, and typed exception handling. | [6.8.0](https://github.com/probal2005/NexPro/releases/tag/v6.8.0) |
| **7.0** | Added local file operations, package locks and publishing, SQLite and optional server adapters, escaped templates, and an HTTP router. The Stock API demonstrates the complete workflow. | [7.0.0](https://github.com/probal2005/NexPro/releases/tag/v7.0.0) |
| **8.0** | Added optional scientific Python adapters for arrays, dataframes, charts, statistics, machine learning, and CPU deep learning. The demand forecast demonstrates the workflow. | [8.0.0](https://github.com/probal2005/NexPro/releases/tag/v8.0.0) |
| **8.7** | Added typed locals, opt-in static analysis, null narrowing, typed interfaces, generics, and exhaustive enum matches with cross-module checking. | [8.7.0](https://github.com/probal2005/NexPro/releases/tag/v8.7.0) |
| **8.8** | Added fixed arrays, constants, static methods, regex, streams, date-time operations, and runtime profiling. | [8.8.0](https://github.com/probal2005/NexPro/releases/tag/v8.8.0) |
| **10.2** | Added buffered I/O, tasks and locks, networking, NDBC, and the optional vision adapter. | [10.2.0](https://github.com/probal2005/NexPro/releases/tag/v10.2.0) |
| **11.0** | Added structured HTML, typed forms, browser events, API requests, and captioned media. | [11.0.0](https://github.com/probal2005/NexPro/releases/tag/v11.0.0) |
| **11.0.1** | Improved interpreter/compiler parity, collection and parameter type enforcement, and portable dependency locks. | [11.0.1](https://github.com/probal2005/NexPro/releases/tag/v11.0.1) |
| **11.6** | Added structured CSS generation, a fourteen-page web design gallery, and six lessons on CSS. | [11.6.0](https://github.com/probal2005/NexPro/releases/tag/v11.6.0) |
| **12.3** | Added server application APIs for files, sessions, uploads and application tests. | [12.3.0](https://github.com/probal2005/NexPro/releases/tag/v12.3.0) |
| **13.0** | Added task composition, events, byte views, regional formatting and plugin introspection with runnable capstones. | [13.0.0](https://github.com/probal2005/NexPro/releases/tag/v13.0.0) |

## Projects and learning

By version 4.9.1, NexPro had **25 repository projects with live demos** and
**37 English lessons**. The project collection grew from small calculators
into a multi-warehouse fulfillment planner, a critical path scheduler, and a
booking optimizer. Learn NexPro follows a similar progression from a first
program to publishing a validated invoice tool. The NexPro 6.0 collection grew to **35 repository projects** and **51 English lessons**, including a supplier reconciliation capstone and ten advanced practice projects. NexPro 6.8 added eight general-purpose programming lessons, bringing the course to 59. NexPro 7.0 added five lessons on local applications, bringing the course to 64. NexPro 8.0 added five scientific interoperability lessons, bringing the course to 69. NexPro 8.7 added four lessons on types, bringing the course to 73. NexPro 8.8, 10.2, and 11.0 added lessons on language foundations, local applications, and the web platform, bringing the course to 90. NexPro 11.6 added six CSS lessons, bringing the course to 96. NexPro 12.3 added seven lessons on server applications, bringing the course to 103. NexPro 13.0 added four advanced runtime lessons, bringing the course to 107.

[Live projects](https://nexpro-playground.vercel.app/#live-projects) · [Project source](projects/README.md) · [Learn NexPro](learn%20nexpro/README.md)

## Further reading

- [Changelog](docs/CHANGELOG.md) and [complete release history](https://github.com/probal2005/NexPro/releases)
- [Language reference](docs/language.md) and [grammar](docs/grammar.md)
- [Apache License 2.0](LICENSE)

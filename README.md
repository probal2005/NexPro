<img src="web/nexpro-icon.png" alt="" width="64" height="64" align="left">

# NexPro

NexPro is a small programming language for turning calculations and rules into
shareable browser tools. Write a `.pa` file, generate a form from its field
declarations, or use the same program from a terminal or as standalone Python.

[Online Playground](https://nexpro-playground.vercel.app/) ·
[Latest release](https://github.com/probal2005/NexPro/releases/latest) ·
[Language reference](docs/language.md) ·
[History and creator](history.md) ·
[VS Code extension](editors/vscode/README.md)

## Learn NexPro

Follow the [107-lesson Learn NexPro 13.0 course](learn%20nexpro/README.md) from
your first `.pa` program to a local API and demand forecast. Use the
[language inventory](learn%20nexpro/language-inventory.md) as a reference
and the [advanced project lab](learn%20nexpro/advanced-project-lab.md) for practice.

## Built with NexPro

Explore [35 runnable NexPro projects](projects/README.md), including group
expense settlement, student report cards, and tournament standings. Each
project includes its `.pa` source, a sample input, and the expected output.
Every project has an editable live form in the Playground.

- [Multi-Warehouse Fulfillment Planner](https://nexpro-playground.vercel.app/projects/fulfillment-planner/) handles priority and staged stock deductions.
- [Inventory Reconciliation](https://nexpro-playground.vercel.app/tool.html?example=inventory-reconciliation) compares two stock CSVs and identifies invalid rows.
- [Invoice Audit](https://nexpro-playground.vercel.app/projects/invoice-audit/) validates nested customer and invoice records.
- [Booking Revenue Optimizer](https://nexpro-playground.vercel.app/projects/booking-optimizer/) finds the highest-value schedule without overlapping bookings.

[Try the Bill Splitter web demo](https://nexpro-playground.vercel.app/projects/bill-splitter/) ·
[Read its NexPro source](projects/bill-splitter/main.pa)

[Try the Order Dispatch Checker](https://nexpro-playground.vercel.app/projects/order-dispatch/) ·
[Read its NexPro rules](projects/order-dispatch/main.pa)

## Build a tool

Try **Bill Splitter form**, **Freelance Quote form**, or **Inventory reorder from CSV**
in the playground. Select **Preview tool** to generate a form from `.pa` code, or
**Run code** to process a CSV. Under **More**, choose **Share tool** for a standalone form link or **Share code**
for a link to the source and attached modules in the playground.

[Try the Inventory Reorder tool](https://nexpro-playground.vercel.app/tool.html?example=inventory) ·
[Browser tool guide](docs/HELP.md#build-a-browser-tool-with-nexpro)

Try ten [advanced projects using NexPro 6.0](projects/README.md#advanced-projects-using-nexpro-60), including meter billing, lot picking, and sales tax settlement.

## Local applications

Build a SQLite-backed form and JSON API entirely in NexPro.
[Run the Stock API](examples/stock-api/README.md) ·
[Read the host module reference](docs/host-runtime.md)

## Scientific Python adapters

Build dataframes, train a model, and write a PNG from a NexPro program.
[Run Demand Forecast](examples/demand-forecast/README.md) ·
[Install optional adapters](docs/python-interop.md)

## CSS projects

Generate responsive stylesheets from NexPro and pair them with structured
HTML. The course gallery includes fourteen pages built from shared NexPro
source. [CSS API](docs/css.md) · [Live gallery](https://nexpro-playground.vercel.app/examples/css-course/)

## Web platform

Generate semantic HTML, accessible tables and interactive forms from NexPro.
Use the local server for typed form submission and media, or publish static
documents. [Web API reference](docs/web-platform.md) · [Web examples](examples/web-platform/README.md)

## Advanced runtime capstones

Compose concurrent I/O tasks, work with binary views, format exact values
in two locales, and generate pages through interface-based plugins.
[Advanced runtime API](docs/advanced-runtime.md) · [Capstones](examples/advanced-runtime/README.md)

## Server application projects

Build typed forms, download and upload files, resize images, and implement
sessions and role checks in NexPro. [Server API](docs/server-apps.md) · [Run the projects](examples/server-apps/README.md)

## Local application runtime

Use NexPro to edit files, run worker tasks, exchange TCP messages and query a database. The optional vision adapter supplies typed face rectangles through a locked NexPro package. [Run the application examples](examples/application-runtime/README.md) · [Read the runtime reference](docs/application-runtime.md)

## Supplier reconciliation

Run the supplier reconciliation example with NexPro 8.7 or later to match supplier CSV rows against a stock
catalog, explain rejected rows, and calculate an exact invoice and credit
total. [Run the sample](examples/supplier-reconciliation/).

## Quick start

### Try it in your browser

Open the [playground](https://nexpro-playground.vercel.app/), choose **Hello world**
from **Examples**, and select **Run code**. Open **More** to check syntax or compile to Python and download the generated script.

Expand **Inputs & files** to enter one line per `input()` call, upload a CSV,
or attach imported sibling `.pa` files. Select **Stop** to interrupt a running program.

### Install the CLI

Use Python 3.11 or later. Download the wheel from the
[13.0.0 release](https://github.com/probal2005/NexPro/releases/tag/v13.0.0),
then run these commands from your download directory.

```sh
python -m pip install ./nexpro-13.0.0-py3-none-any.whl
nexpro version
```

See the [installation guide](docs/HELP.md) for virtual environments and Windows
commands. To install from a repository checkout, run `python -m pip install .`
from the repository root.

### Write your first program

Save this as `hello.pa` in UTF-8.

```text
say "Hello NexPro!"
```

```sh
nexpro check hello.pa
nexpro run hello.pa
nexpro compile hello.pa -o hello.py
python hello.py
```

The interpreter and the generated script both print `Hello NexPro!`. The
generated script runs with Python alone, including when the NexPro source
imports other `.pa` files.

## What NexPro supports

| Feature | Example |
| --- | --- |
| Variables, arithmetic, and operator precedence | [Arithmetic](examples/math.pa) |
| Functions, parameters, return values, and local scope | [Functions](examples/functions.pa) · [Scope](examples/scope.pa) |
| Conditions, short-circuit logic, and loops with `break` and `continue` | [Grade calculator](examples/grades.pa) · [Score filter](examples/score_filter.pa) |
| Lists, dictionaries, and indexed assignment | [Lists](examples/lists.pa) · [Student scorecard](examples/scorecard.pa) |
| Text input, numeric conversion, and list growth with `append()` | [Variable-length score input](examples/score_series.pa) |
| Numeric summaries and dictionary helpers | [Student report](examples/student_report.pa) |
| Unicode text cleanup, splitting, and joining | [Clean up a list of names](examples/clean_names.pa) |
| Relative imports and independent module namespaces | [Import math functions](examples/imports.pa) · [Module aliases](examples/namespaces.pa) |
| Ranges, slicing, and list sorting | [Ranked scores](examples/ranked_scores.pa) |
| Standard math and JSON modules | [JSON student report](examples/json_report.pa) |
| Typed collections, comprehensions, and optional access | [Learn NexPro data processing lessons](learn%20nexpro/README.md#data-processing-in-nexpro-60) |
| Exact decimals, dates, union types, and table joins | [Supplier reconciliation](examples/supplier-reconciliation/) |

The example below stores a student's name and scores in a dictionary, then uses
a function and a loop to calculate the average.

```text
function average(scores)
    total = 0
    for score in scores
        total = total + score
    end
    return total / len(scores)
end

student = {"name": "Ada", "scores": [70, 85, 100]}
say student["name"]
say average(student["scores"])
```

```text
Ada
85.0
```

## Command reference

| Command | What it does |
| --- | --- |
| `nexpro run file.pa` | Run a program. Add `--trace` to see executed source locations on standard error. Pass program arguments after `--`. |
| `nexpro check file.pa` | Check syntax, imports, and export declarations without running the program. Add `--types` for [static checking](docs/types.md). Use `--project` to include the project entry and native tests, or `--json` for structured diagnostics. |
| `nexpro compile file.pa -o file.py` | Generate standalone Python. Omit `-o` to write a sibling `.py` file. |
| `nexpro init my-project` | Create a starter file and project manifest. |
| `nexpro lock` | Record the resolved dependency graph and source hashes. |
| `nexpro package` | Publish or install a versioned source artifact in a directory registry. |
| `nexpro test` | Run native test files and named manifest cases. |
| `nexpro deps` | Show resolved local package paths, versions, and constraints. |
| `nexpro bundle` | Write a portable Playground project bundle to standard output. |
| `nexpro version` | Print the installed version. |
| `nexpro help` | List the available commands. |

Syntax diagnostics show the source file, line, and column. Runtime errors in
the interpreter and generated Python report NexPro source locations and
function call frames. Execution traces show statements as they run, including
statements inside imported functions. In the browser, enable **Trace execution**
before selecting **Run code**.

Try the [reusable invoice package workflow](learn%20nexpro/38-invoice-project.md) to connect these commands.

## Documentation and editor support

- [First-program tutorial](docs/tutorial.md) and [upgrade guide](docs/UPGRADING.md)
- [Language reference](docs/language.md) and [formal grammar](docs/grammar.md)
- [VS Code installation and setup](editors/vscode/README.md) for `.pa` syntax highlighting and the **NexPro: Check Syntax** and **NexPro: Run with Trace** commands
- [Changelog](docs/CHANGELOG.md) and [release downloads](https://github.com/probal2005/NexPro/releases)

## Development

From the repository root, install the project and run the test suite.

```sh
python -m pip install . pytest
python -m pytest -q
```

The language implementation lives in [`nexpro/`](nexpro/), the browser editor
in [`web/`](web/), and the VS Code extension in
[`editors/vscode/`](editors/vscode/). The playground runs NexPro through
a pinned, same-origin Pyodide runtime in a browser worker. Use Node.js 24 to
install the browser dependencies and build the site.

```sh
npm ci
npm run build
npx playwright install chromium
npm run test:browser
```

The build output goes in `dist/`. See the [browser runtime notices](web/third-party/README.md).

## License

NexPro is distributed under the [Apache License 2.0](LICENSE).

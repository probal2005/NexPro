<p align="center">
  <img src="web/nexpro-icon.png" alt="NexPro language logo" width="112" height="112">
</p>

<h1 align="center">NexPro</h1>

<p align="center">
  A programming language for data validation, business rules, and shareable web tools.
</p>

<p align="center">
  <a href="https://nexpro-playground.vercel.app/">Playground</a> ·
  <a href="https://github.com/probal2005/NexPro/releases/latest">Latest Release</a> ·
  <a href="learn%20nexpro/README.md">Learn NexPro</a> ·
  <a href="projects/README.md">Project Gallery</a> ·
  <a href="docs/language.md">Language Reference</a>
</p>

Write a `.pa` program to validate CSV or JSON, calculate exact decimal totals,
or build a form or report. Run it in the browser or with the NexPro CLI, or
compile it to standalone Python. Local programs can also use files, SQLite,
worker tasks, and optional Python adapters.

## Quick start

### Try NexPro in your browser

Open the [Playground](https://nexpro-playground.vercel.app/), select **Hello world**
under **Examples**, and choose **Run code**. Use **Inputs & files** to supply
program input or attach imported modules. Choose **Preview tool** to render a form
from a project such as Bill Splitter. [Browser tool guide](docs/HELP.md#build-a-browser-tool-with-nexpro)

### Install the CLI

Use Python 3.11 or later. Download the wheel from [NexPro 13.0.0](https://github.com/probal2005/NexPro/releases/tag/v13.0.0)
and run these commands from your download directory.

```sh
python -m pip install ./nexpro-13.0.0-py3-none-any.whl
nexpro version
```

For virtual environment setup, Windows commands, or installation from source,
see the [installation guide](docs/HELP.md). The release also includes the
[VS Code extension](editors/vscode/README.md).

### Write and run a program

Save this as `hello.pa`.

```text
const language: string = "NexPro"
say f"Hello, {language}!"
```

```sh
nexpro check --types hello.pa
nexpro run hello.pa
nexpro compile hello.pa -o hello.py
python hello.py
```

Both execution modes print `Hello, NexPro!`. The generated file runs with
Python and embeds the NexPro code from its imports.

## What NexPro supports

| Area | Capabilities | Reference |
| --- | --- | --- |
| Language | Functions, collections, generators, records, classes, interfaces, pattern matching, and optional static checking | [Language](docs/language.md) · [Types](docs/types.md) · [Grammar](docs/grammar.md) |
| Data processing | CSV and JSON, exact decimals, dates, validation, and reconciliation | [Supplier reconciliation](examples/supplier-reconciliation/README.md) |
| Web development | Semantic HTML, generated CSS, forms, browser events, and local HTTP routes | [Web platform](docs/web-platform.md) · [CSS](docs/css.md) · [Server apps](docs/server-apps.md) |
| Local runtime | File streams, SQLite and MySQL through NDBC, sockets, task groups, binary views, and locale formatting | [Host runtime](docs/host-runtime.md) · [Application runtime](docs/application-runtime.md) · [Advanced runtime](docs/advanced-runtime.md) |
| Scientific computing | Optional Python adapters for dataframes, charts, machine learning, and computer vision | [Python adapters](docs/python-interop.md) · [Demand Forecast](examples/demand-forecast/README.md) |
| Project tooling | Module imports, local packages, dependency locks, native tests, and shareable Playground bundles | [CLI guide](docs/HELP.md) · [Package example](learn%20nexpro/38-invoice-project.md) |

## Built with NexPro

| Project | What it demonstrates | Open |
| --- | --- | --- |
| Bill Splitter | Divide a bill and reconcile the exact total | [Live demo](https://nexpro-playground.vercel.app/projects/bill-splitter/) · [Source](projects/bill-splitter/main.pa) |
| Inventory Reconciliation | Compare two CSVs and report invalid rows and stock differences | [Live tool](https://nexpro-playground.vercel.app/tool.html?example=inventory-reconciliation) · [Source](projects/inventory-reconciliation/) |
| Fulfillment Planner | Allocate orders across warehouses under priority and stock rules | [Live demo](https://nexpro-playground.vercel.app/projects/fulfillment-planner/) · [Source](projects/fulfillment-planner/) |
| Supplier Reconciliation | Validate invoices and credit notes and generate a responsive HTML report | [Live report](https://nexpro-playground.vercel.app/examples/web-platform/report.html) · [Source](examples/supplier-reconciliation/) |
| CSS Course Gallery | Generate fourteen responsive pages and their stylesheet from NexPro | [Live gallery](https://nexpro-playground.vercel.app/examples/css-course/) · [Source](examples/css-course/) |
| Regional Reports Dashboard | Format the same exact values in English and Bengali | [Live dashboard](https://nexpro-playground.vercel.app/examples/advanced-runtime/dashboard.html) · [Source](examples/advanced-runtime/dashboard.pa) |
| Signup, Admin Login, and Uploader | Validate requests, check roles, manage expiring sessions, and process uploads | [Local run guide](examples/server-apps/README.md) |
| Group Chat and Plugin Documentation | Broadcast ordered messages and generate pages from interface-based plugins | [Local chat and plugin guide](examples/advanced-runtime/README.md) · [Live plugin page](https://nexpro-playground.vercel.app/examples/advanced-runtime/doc-generator.html) |

[All projects](projects/README.md) · [Live gallery index](https://nexpro-playground.vercel.app/#live-projects) · [Stock API](examples/stock-api/README.md) · [Historical COVID-19 Tracker](https://nexpro-playground.vercel.app/examples/advanced-runtime/tracker.html)

## Learn NexPro

The English course contains **107 lessons**, from your first program through
typed data, HTML and CSS, server applications, and advanced runtime projects.

| Where to start | Link |
| --- | --- |
| Run your first program | [First-program tutorial](docs/tutorial.md) |
| Follow the lessons in order | [Learn NexPro course index](learn%20nexpro/README.md) |
| Look up syntax and standard modules | [Language inventory](learn%20nexpro/language-inventory.md) |
| Build a larger project | [Advanced project lab](learn%20nexpro/advanced-project-lab.md) |

## Command reference

| Command | Purpose |
| --- | --- |
| `nexpro run file.pa` | Run a program. Add `--trace` to see executed statements. Pass program arguments after `--`. |
| `nexpro check --types file.pa` | Check syntax, imports, exports, and types. Use `--project` to include tests or `--json` for structured diagnostics. |
| `nexpro fmt file.pa --check` | Check whitespace formatting in development builds. Use `--write` to apply it. |
| `nexpro compile file.pa -o file.py` | Generate standalone Python. |
| `nexpro init my-project` | Create a project manifest and starter file. |
| `nexpro test` | Run native tests and named manifest cases. |
| `nexpro deps` / `nexpro lock` | Inspect dependencies and record their resolved graph and hashes. |
| `nexpro package` | Publish or install a versioned artifact in a directory registry. |
| `nexpro bundle` | Write a portable Playground project bundle. |
| `nexpro version` / `nexpro help` | Print the installed version or list the available commands. |

## Documentation and editor support

| Resource | Link |
| --- | --- |
| Language and types | [Language reference](docs/language.md) · [Type checking](docs/types.md) · [Formal grammar](docs/grammar.md) |
| CLI and migration | [CLI guide](docs/HELP.md) · [Upgrade guide](docs/UPGRADING.md) |
| VS Code | [Install and configure](editors/vscode/README.md) |
| Releases | [Changelog](docs/CHANGELOG.md) · [Release downloads](https://github.com/probal2005/NexPro/releases) |

## Development

The language and compiler live in [`nexpro/`](nexpro/). The browser Playground
runs on a pinned Pyodide runtime in a worker. Its source is in [`web/`](web/),
and the editor extension is in [`editors/vscode/`](editors/vscode/).

```sh
python -m pip install . pytest
python -m pytest -q
```

Use Node.js 24 to build the Playground and run its browser tests. The build
output goes in `dist/`. See the [browser runtime notices](web/third-party/README.md).

```sh
npm ci
npm run build
npx playwright install chromium
npm run test:browser
```

## Author and project history

<img src="https://avatars.githubusercontent.com/u/197221117?v=4&amp;s=192" alt="Probal Dhali's GitHub profile image" width="88" height="88">

**Probal Dhali** created NexPro and maintains the project as **@probal2005**.
He is a computer science and engineering student with interests in AI,
machine learning, and practical software development.

[GitHub profile](https://github.com/probal2005) · [Portfolio](https://probaldhali.vercel.app/) · [NexPro history](history.md)

## License

NexPro is distributed under the [Apache License 2.0](LICENSE).

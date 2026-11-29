# Upgrade NexPro

## Upgrade to NexPro 13.0

Recompile programs that use the new [runtime APIs](advanced-runtime.md).
The local task module still uses bounded workers and the existing network
grants. Binary views use fixed-width integers and share their buffer.
Regional formatting accepts exact integer and decimal values.

## Upgrade to NexPro 12.3

See the [server API](server-apps.md) for request context, cookies, sessions,
file transfers, and test helpers. Recompile applications that use the new
modules. Install the optional vision extra for image operations.

## Upgrade to NexPro 11.6

Use [std/css](css.md) to generate stylesheets and link them through the
existing HTML document API. Recompile applications that import the new
module to embed its implementation in standalone Python.

## Upgrade to NexPro 11.0.1

Recompile applications for consistent name resolution and assignment source
locations. Review collection writes that change the element type of an
annotated list or dictionary. Existing locks are accepted. New locks use
a portable format and require 11.0.1 or later.

## Upgrade to NexPro 11.0

Regenerate standalone Python to use the new [web API](web-platform.md).
The wheel and generated Python include the browser bridge. Templates and
existing HTTP routes remain available. Use the existing host grants when
serving local media or running the workshop examples.

## Upgrade to NexPro 10.2

Recompile programs that use the [new application modules](application-runtime.md).
Local file and network modules use existing host grants. Install the optional
vision extra for face detection. Existing driver-specific database modules
remain available alongside NDBC.

## Upgrade to NexPro 8.8

Regenerate standalone Python programs that use the new syntax or standard
modules. The [foundations reference](foundations.md) covers CLI arguments,
constant bindings, static methods, and date-time data. Install the
`timezones` extra on systems that lack IANA time-zone data.

## Upgrade to NexPro 8.7

Install the [8.7 wheel and VSIX](https://github.com/probal2005/NexPro/releases/tag/v8.7.0).
Regenerate standalone Python when adopting the new syntax. Run
`nexpro check --types file.pa` or `nexpro check --project --types` to adopt
[static checks](types.md) incrementally. Existing untyped code and name-only
interface methods remain valid.

## Upgrade to NexPro 8.0

Install the [8.0 wheel and VSIX](https://github.com/probal2005/NexPro/releases/tag/v8.0.0).
Install the extras for the [optional scientific adapters](python-interop.md)
your program uses. Enable them with `--allow-python` in the CLI or generated
Python. Chart output uses a separate I/O directory grant.

## Upgrade to NexPro 7.0

Install the [7.0 wheel and VSIX](https://github.com/probal2005/NexPro/releases/tag/v7.0.0).
Regenerate standalone Python to use the new standard modules. Local package manifests still work.
Use `nexpro lock` when you want changes to resolved dependency sources or
versions to be detected before an operation. Use the
[host runtime reference](host-runtime.md) to choose the explicit permissions
for a file, database, or server application.

## Upgrade to NexPro 6.8

Install the [6.8 wheel and VSIX](https://github.com/probal2005/NexPro/releases/tag/v6.8.0)
and regenerate standalone Python programs if you use the new syntax.
Existing plain and structured catches still work. A typed catch can
select a named exception or an error code. The supplier reconciliation
source on the main branch now uses a generator, so run it with 6.8 or later.

See the [general-purpose programming lessons](../learn%20nexpro/README.md#general-purpose-programming-in-nexpro-68)
for the new syntax in working examples.

## Upgrade to NexPro 6.0

Install the [6.0 wheel and VSIX](https://github.com/probal2005/NexPro/releases/tag/v6.0.0)
and confirm the version with `nexpro version`. Run `nexpro check --project`
and `nexpro test` in each project with a manifest. Regenerate existing
standalone Python from the original `.pa` source to use the 6.0 language
features in that output.

Use decimal text for exact financial inputs and format decimals before JSON
serialization. When a lookup assumes unique keys, check duplicates before
using a dictionary comprehension or join. Follow the
[supplier reconciliation capstone](../learn%20nexpro/51-supplier-reconciliation.md)
for a worked example with typed records, dates, and table joins.

## Upgrade to NexPro 5.4

Install the [5.4 wheel and VSIX](https://github.com/probal2005/NexPro/releases/tag/v5.4.0).
Use `nexpro check --project` for the entry and native tests and `nexpro test`
to run tests. Named test failures include expected and actual output, the
runtime stack when available, and the last eight executed statements.

Existing string-valued local dependency paths continue to work. The default
`nexpro deps` JSON now includes `path`, `version`, and `requires` for each
dependency. Use `nexpro deps --paths` in scripts that consume the previous
path-only format.

## Upgrade to NexPro 5.0

Install the [5.0 wheel and VSIX](https://github.com/probal2005/NexPro/releases/tag/v5.0.0).
Existing imports keep their behavior when the target has no explicit exports.
If you add an export list, update imports of that module to use an alias and
list every public function or record constructor. Existing project manifests
and native tests remain supported. Add named cases and local dependencies
when the project needs them. See the [worked invoice project](../learn%20nexpro/38-invoice-project.md).

## Upgrade to NexPro 4.9.1

Install the [4.9.1 wheel and matching VS Code extension](https://github.com/probal2005/NexPro/releases/tag/v4.9.1).
Run `nexpro version` to confirm the version. Recompile existing source when you
want the generated Python to include the fixed runtime behavior.

- **From 3.x.** `null`, `elif`, `try`, `catch`, and `throw` are reserved.
  Rename any identifiers that use these words. Functions without an explicit
  return now print `null` when their result is printed directly.
- **Existing catches.** `catch message` still binds a string. Change it to
  `catch (error)` if you need a code or source location.
- **Browser input.** Number fields accept whole numbers from
  `-9007199254740991` to `9007199254740991`. Use text fields, Program input,
  or CSV for larger integer values, then convert the text in NexPro.
  The project report and raw JSON preserve the digits of large integer results.
- **Local Playground builds.** Run `npm ci` and `npm run build`. The lockfile
  includes the browser runtime.

## Earlier upgrades

### Upgrade to NexPro 3.0

NexPro 3.0 keeps the existing `.pa` syntax, relative imports, and CLI commands.
Existing programs can keep their entry files and module paths. Existing
user-defined functions still take precedence over built-ins.

## Update the CLI and editor

1. Download and install the 3.0 Python wheel. [Release downloads](https://github.com/probal2005/NexPro/releases/tag/v3.0.0)
2. Run `nexpro version` and confirm it prints `NexPro 3.0.0`.
3. Install the matching VSIX if you use VS Code. [Extension guide](../editors/vscode/README.md)

Previously generated Python scripts remain standalone. To use new language
features, compile the `.pa` source again with the updated CLI.

## Check and trace a program

```sh
nexpro check --json examples/imports.pa
nexpro run --trace examples/imports.pa
```

The JSON check prints one object to standard output. `ok` is a boolean and
`diagnostics` is an array. A diagnostic has a `message` and includes
`filename`, `line`, and `column` when the error has a source location.
Line and column numbers start at one. A failed check returns exit code 1.

Trace lines go to standard error, while program output stays on standard
output. Each trace line gives the source file, line, and function name.
The playground displays traces separately and keeps the first 500 statements.

VS Code checks saved `.pa` files in trusted workspaces. Disable automatic
checks with `nexpro.checkOnSave`, or run **NexPro: Check Syntax** from the
Command Palette. **NexPro: Run with Trace** starts the program in the
integrated terminal.


## New tools in 2.1–2.5

Existing unaliased imports still share their importing scope. Use an alias
when modules contain names that should stay separate. Ranges, slices, and
the math and JSON modules are available on all execution paths.

The VS Code extension offers completion and hover help for built-ins and
standard modules. For breakpoints and variable inspection, launch the NexPro
debugger. The debugger uses the interpreter and handles program input from
the launch configuration.


## Projects and tests

Run `nexpro init my-project` to create `main.pa` and `nexpro.toml`. The
manifest's `[project]` table sets `entry` and `tests` relative to the project
directory. From that project, `nexpro run`, `nexpro check`, and `nexpro compile`
use the configured entry when you omit the filename.

Write `test_*.pa` files under the configured test directory. Run `nexpro test`
to execute each file independently. A false `assert expression` fails the
test and reports its source location. Test files can import other project
files using relative paths.

To debug a failing test, open the test file in VS Code, put a breakpoint on
the failing assertion, and start the NexPro debugger. Step In, Step Over,
and Continue are available in the debug toolbar. Program input can be
supplied with the launch configuration's `input` string.

Run `python scripts/benchmark.py` from a checkout with NexPro installed
to measure list creation, multi-file imports, and a loop workload.

On Windows, NexPro CLI input and output and standalone generated Python use UTF-8.

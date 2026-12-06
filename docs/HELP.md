# Install and use NexPro 13.0

Use Python 3.11 or later. Download `nexpro-13.0.0-py3-none-any.whl` from the
[GitHub release](https://github.com/probal2005/NexPro/releases/tag/v13.0.0)
and open a terminal in the download directory.

## macOS and Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install ./nexpro-13.0.0-py3-none-any.whl
source .venv/bin/activate
nexpro version
```

## Windows PowerShell

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\nexpro-13.0.0-py3-none-any.whl
.\.venv\Scripts\nexpro.exe version
```

The version command prints `NexPro 13.0.0`. On Windows, use
`.\.venv\Scripts\nexpro.exe` in place of `nexpro` if the environment is inactive.
Use `py -3` for Python commands if `python` is unavailable.

## CLI commands

| Command | Behavior |
| --- | --- |
| `nexpro run file.pa` | Interpret the program. Add `--trace` to print executed source locations to standard error. |
| `nexpro check file.pa` | Validate syntax and imports without executing statements. Add `--types` for [static checking](types.md) and `--json` for structured diagnostics. |
| `nexpro fmt file.pa` | Preview whitespace formatting in development builds. Add `--check` for CI or `--write` to update the source. |
| `nexpro compile file.pa -o file.py` | Generate a Python script. Omit `-o` to replace the source extension with `.py` in the output path. |
| `nexpro init my-project` | Create a project manifest and starter program. |
| `nexpro lock` | Record the dependency graph and source hashes. |
| `nexpro package` | Publish or install a source artifact in a directory registry. |
| `nexpro test` | Run native tests and named manifest cases. |
| `nexpro deps` | Show resolved local packages, versions, and version constraints. |
| `nexpro bundle` | Write a portable Playground project bundle to standard output. |
| `nexpro version` | Print the installed version. |
| `nexpro help` | List available commands. Use `--help` after a command for its options. |

To install from a repository checkout, run `python -m pip install .` from its
root inside your environment. The [tutorial](tutorial.md) starts with a
Hello World program you can create in any directory. Continue with [Learn NexPro](../learn%20nexpro/README.md) or try the [advanced project lab](../learn%20nexpro/advanced-project-lab.md).

## Scientific adapters

Follow the [adapter reference](python-interop.md) to install optional Python
dependencies. Run with `--allow-python` to use them from the CLI or generated
Python. The [Demand Forecast example](../examples/demand-forecast/README.md)
shows the complete workflow.

## Host capabilities

For trusted local source, use `nexpro run --io-root data app.pa` to grant file
and SQLite access within an existing directory. Add `--allow-network` to
enable optional database adapters or start a loopback HTTP listener. Compiled
Python accepts the same flags. See the [host runtime reference](host-runtime.md).

### Build a browser tool with NexPro

Open **Bill Splitter form** or **Freelance Quote form** in the playground examples and click **Preview tool**. Edit the generated form and click **Calculate**.

- `number_field(label, default, minimum)` accepts decimal input. The minimum is optional.
- `text_field(label, default)` accepts text. The default is optional.
- `result(label, value)` displays a labeled result. Each input field needs a unique label.

When you run a tool from the command line or compile it to Python, the fields return their defaults and results print to standard output.

### Import and export CSV

Select **Inventory reorder from CSV** and click **Run code** to try the sample.
To use your own file, choose **Open CSV** and run again. **Download CSV output**
saves the program's output. The inventory example expects `sku,stock,minimum,target`
columns and writes `sku,quantity`.

Import `"std/csv" as csv` for `csv.parse(text)`, `csv.stringify(rows)`,
and [typed validation with `csv.validate`](language.md#csv-validation).
Parsing uses the first row as column names and returns cell values as text.
Writing uses the first dictionary's key order and requires the same columns in
each row. In the playground, `json.parse(input())` reads an uploaded CSV as text.

### Share a tool

Select **Share code** to copy a link with your source and attached `.pa` files.
Values entered in the form, Program input, and uploaded CSV contents are omitted.
Defaults and other values written directly in source are part of the code.
The recipient can inspect the shared code and choose when to execute it.
Links support up to 12,000 bytes of source and module data combined, including
JSON encoding.

### Field controls and validation

Use `number_field(label, default, min, max, step, message)` for numeric bounds,
increments and a custom message. The last four arguments are optional.
Use `select_field(label, options, default)` for a dropdown and
`checkbox_field(label, default)` for a true or false value.
`field_check(label, condition, message)` displays a message alongside a declared
field and returns the condition. Use it in an `if` block to skip calculations
when a field is invalid. In terminal programs an unsuccessful check raises an error.

### Publish a form link

**Share tool** creates a link to a standalone page with a generated form and a **View source**
section. The recipient starts the tool explicitly. Built-in examples open their
forms automatically. The link uses the same source and module limits as **Share code**.

### Build a tool that accepts CSV

`csv_field(label, columns, default)` adds a UTF-8 file picker and returns CSV text.
The column list and default text are optional. In the browser, a missing file or
an invalid upload yields empty text, so guard import logic with `if file != ""`.
Use `csv.parse(text, columns)` to require columns in scripts as well.
`download_csv(filename, text)` adds a named download in a browser tool and writes
the text to standard output in terminal programs. Uploads and combined downloads
are limited to 512 KB per file and 512 KB total per run for downloads.

Try **Inventory CSV form**. Its CSV header is `sku,stock,minimum,target`.
For example, the row `A-01,2,4,10` produces a reorder quantity of 8 in
`reorder.csv`. Messages about stock values count data rows starting at one.

## Test and share a multi-file project

In `nexpro.toml`, define `[cases.case_name]` with optional `input` and
required `stdout` strings. Include the final newline in the expected text
when the program uses `say` or `result()`. Run `nexpro test` to execute
these named cases alongside existing `test_*.pa` files. Each case starts
with fresh program state.

Run `nexpro bundle > project.json` in the project directory. Under
**Inputs & files**, choose **Open project bundle** in the Playground.
Use **Run code** with the first declared sample, **More → Run project tests**
to run the bundled cases, or **Preview tool** to use the generated form.

**Share code** and **Share tool** include the source, reachable modules,
and declared fixtures. Live form entries, the current Program input, and
files selected in the browser stay out of the link. Put only public sample
data in manifest cases you intend to share. For projects too large for a
12,000-byte link payload, share the bundle file. The browser accepts
bundles up to 512 KB and runs up to 30 named cases. Native test files run
through the CLI.

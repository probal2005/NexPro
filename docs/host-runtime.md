# NexPro host runtime

See the [application runtime reference](application-runtime.md) for buffered files, tasks, sockets, NDBC, and vision.

Use these modules from trusted NexPro programs running locally. The CLI and
generated Python accept the same two grants:

- `--io-root DIRECTORY` enables file and SQLite operations inside an existing
  directory. Programs use paths relative to that directory. Resolved paths
  must stay within it.
- `--allow-network` enables database connections and networking. HTTP and TCP
  listeners bind IPv4 loopback.

Application-level grants describe what the NexPro standard modules can do.
Use operating-system isolation for running code from outside your trust
boundary. The public Playground gives programs browser-supplied input and
supports template rendering and in-process HTTP dispatch.

The [server application reference](server-apps.md) describes downloads, multipart requests, sessions, and test utilities.

## Files and paths

| Module | Operation | Behavior |
| --- | --- | --- |
| `std/path` | `join(part, ...)` | Combine relative path components. |
| `std/path` | `mkdir(name)`, `exists(name)`, `list(name)` | Create a directory tree, test existence, or return sorted entry names. The list path defaults to the root. |
| `std/file` | `open(name, mode)` | Open UTF-8 text. Modes are `r`, `w`, `a`, and `x`. The default is `r`. |
| `std/file` | `read(handle)`, `read_line(handle)` | Read remaining text or a line. A line at EOF is `null`. |
| `std/file` | `write(handle, text)`, `close(handle)` | Write text and return the character count, or close the handle. |

Use `finally` to close open handles. Use `x` to create a file only if the name
is available.

## SQLite and SQL transactions

`std/sqlite.connect(name)` opens a database relative to the I/O root.
Omit the name for an in-memory database. `execute(connection, statement,
parameters)` runs one statement. Result rows are dictionaries with unique
column names. Statements without result rows return the driver's row count.
Use `?` for positional SQLite parameters and `:name` for dictionary parameters.

`begin`, `commit`, `rollback`, and `close` accept the connection. Outside an
explicit transaction, statements run in autocommit mode. Keep schema and
query text in the application and bind user values as parameters. The SQLite
adapter restricts database attachment and PRAGMA statements.

## Optional server databases

Install the appropriate extra in the same Python environment used to run
NexPro or generated Python:

```sh
python -m pip install './nexpro-11.0.1-py3-none-any.whl[mysql]'
```

From a source checkout, use `python -m pip install '.[mysql]'` or
`python -m pip install '.[mongo]'`. For a downloaded wheel, install the wheel
with its extra as shown above, substituting `mongo` when needed.

- `std/mysql.connect(config)` accepts `host`, `port`, `user`, `password`,
  `database`, and optional `ca_file`. It verifies the TLS certificate and
  server identity. The SQL operations are the same as SQLite, with `%s` for
  positional parameters and `%(name)s` for named parameters.
- `std/mongo.connect(uri, ca_file)` accepts a MongoDB URI without query
  options and an optional CA path. It verifies TLS. Use
  `insert(connection, database, collection, document)` and
  `find(connection, database, collection, filter, limit)`. Find defaults to
  100 rows and accepts limits up to 1,000. The top-level `_id` is returned
  as text. Call `close(connection)` when done.

A custom CA path is relative to the I/O root and also requires `--io-root`.
Supply credentials through private configuration or standard input.

## Incremental CSV validation

Use `std/csv_file.validate_rows(path, schema)` with `--io-root` to read a UTF-8
CSV file incrementally. The file can begin with a UTF-8 BOM. The path is
relative to the granted directory. The interpreter and compiled Python
support this API. Playground programs can use `std/csv.validate_rows(text, schema)`
to process text already provided to the browser.

Each event contains `kind`, `line`, `row`, and `issues`. The line is the
one-based physical line at which the record starts. Accepted events contain
the converted row. Rejected events describe width or field errors and allow
reading subsequent records. A `header_error` or `record_error` is terminal.
Iterating a file opens it on demand and closes it at EOF. Use
`std/iter.close` in `finally` to close it when leaving early.

See [the streaming CSV example](../examples/stream_csv.pa). Put
`measurements.csv` with a `quantity` column in a local data directory and run
`nexpro run examples/stream_csv.pa --io-root DATA_DIRECTORY`.

## Package locks and publishing

Run `nexpro package publish REGISTRY` inside a project whose manifest has a
name and version. The command writes `NAME/VERSION.nexpkg` into the registry
directory. A release path is immutable. Artifacts contain the package's .pa
sources, manifests, encountered dependency sources, and optional README and
license files. Publication expects a filesystem with hard-link support.

Run `nexpro package install REGISTRY NAME VERSION` in the consuming project.
The command copies the release into `.nexpro/packages` and prints a relative
path. Use that path in the consuming manifest's dependency entry and keep
your version requirement. Commit the application manifest and
`nexpro.lock`, and make the same installed artifact available when rebuilding.

A static HTTPS registry serves the same `NAME/VERSION.nexpkg` paths.
Install with an independently trusted SHA-256 of the exact artifact bytes:

```sh
nexpro package install https://packages.example/releases rules 1.0.0 --sha256 HASH
```

A checksum mismatch stops installation before any package files are written.
The installed path is used in the manifest as with a local registry.

`nexpro lock` records the resolved graph and SHA-256 fingerprints of
dependency manifests and source. New locks normalize CRLF to LF and the CLI accepts existing format 1 locks. Run, check, compile, test, bundle, and dependency inspection verify an existing lock.
Review source changes before refreshing the lock. Registry directories can
be shared through ordinary file sync within a trusted group.

## Templates and HTTP

See the [web platform reference](web-platform.md) for structured documents, typed forms, browser events, and media assets.

Compile trusted HTML with `std/template.compile(text)` and use
`render(template, values)` to substitute escaped scalar values such as
`{{ item.name }}`. Place substitutions in HTML text or ordinary quoted
attributes. Validate any dynamic URLs separately.

Use `std/http.app()` to create a router and
`route(app, method, path, handler)` for GET, POST, PUT, PATCH, or DELETE.
A handler receives `method`, `path`, `params`, `query`, `json`, and `form`.
Query and form keys map to lists of text values. Path parameters are text.
Return a value for a JSON 200 response or use `http.json(value, status)`
or `http.html(text, status)`.

`dispatch(app, method, target, json)` tests routes in process.
`response_data(response)` returns status, headers, content type, and body.
`serve(app, port)` uses IPv4 loopback and defaults to port 8000. The
development listener handles JSON and URL-encoded form bodies up to 1 MiB.
The [Stock API](../examples/stock-api/README.md) demonstrates editable inputs,
SQLite persistence, validation, and JSON endpoints.

This listener is intended for local development. Published applications need
a production server, authentication when appropriate, HTTPS, and deployment
configuration.

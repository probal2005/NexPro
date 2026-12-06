# NexPro server application APIs

NexPro 12.3 adds practical tools for web input, file transfers, sessions, and
testing. Use `nexpro check --types` before running the examples. The local
server accepts `--allow-network`. File operations and SQLite use `--io-root`.
The same flags apply to standalone Python.

## Language and data tools

Use `let` and `const` for typed bindings, `type_of` for inspection, and
explicit conversions such as `int`. NexPro uses `if` and `match` for
decisions, `for` and `while` for iteration, and `function` for declarations.
It exposes source locations in diagnostics and traces.

- `std/math.pi()` and `e()` provide constants. `floor`, `ceil`, `sin`,
  `cos` and `atan2` provide basic numeric operations. `bits(operation, x, y)`
  supports `and`, `or`, `xor`, `left_shift` and `right_shift` on integers.
- `std/text.count(text, fragment)` counts non-overlapping occurrences.
- `std/json.pretty(value)` serializes indented JSON. `std/html.image_sources`
  extracts the `src` attributes of image elements from HTML text. Fetch
  and resolve URLs separately if needed.
- Compose the existing callback, variadic, regex, date/time, list,
  dictionary and generator APIs for larger transformations.

## Files and HTTP downloads

Use `std/stream_file` to open, read, write and close binary or text streams.
Use `std/path.exists` to check existence and `std/stream_file.remove` to
delete a path within the I/O root.

`std/net.download(url, destination, timeout_seconds)` accepts HTTP or HTTPS,
expects a 200 response and returns the number of bytes saved. It uses the
network and I/O grants, the existing one-MiB HTTP response limit and socket
timeouts. Errors leave the destination unchanged. Publishing a completed
download requires filesystem hard-link support and a new destination.

`std/http.attachment(path, filename)` responds with a file download. Choose
a simple output name, such as `handout.pdf`. The response is limited to one
MiB. Use a route that selects a known file in your application.

## Request fields and form validation

A route receives `method`, `path`, `params`, `query`, `json`, `form`,
`cookies` and `uploads`. Query values and repeated form values are lists.
Read request context explicitly from the handler parameter.

`std/forms.validate` supports required fields, length and range rules,
choices, `email` and `url`. The URL type accepts absolute HTTP(S) URLs without
credentials. Prefer 422 for parsed input that fails field validation.

## Cookies, sessions and CSRF

`std/session.store(seconds, capacity)` creates a bounded in-memory store.
`create(store, data)` returns a random token and a separate CSRF token.
`get(store, token)` returns a copy of the stored data or null after expiry.
`remove` invalidates a token. `verify_csrf` tests the current token against
the value supplied with a state-changing request. Rotate the session when
its authorization changes.

`std/http.cookie(response, name, value, max_age, secure)` sets one
`HttpOnly` and `SameSite=Strict` cookie on the response. A maximum age of
zero expires it. Pass `true` for the Secure flag when using HTTPS. The local
demo uses HTTP loopback. Session data expires and is cleared on process restart.

`std/session.hash_password` and `verify_password` use salted
PBKDF2-HMAC-SHA256. The account demo stores hashes in SQLite and gives
new accounts the member role. Create the bootstrap admin credentials
privately and remove the bootstrap file after successful setup.

## Multipart uploads and image resizing

Use `enctype="multipart/form-data"` on an HTML form. The local HTTP server
accepts at most one MiB per request and 32 multipart parts. Text fields
appear in `request["form"]`, while file fields appear in `request["uploads"]`
as lists of in-memory handles. Malformed multipart data returns 400.
`std/upload.info(handle)` exposes filename, declared content type and size.
Treat the filename and type as client-supplied hints. Choose a server-side
destination in `std/upload.save(handle, destination)`. Writes are exclusive
and use the I/O root. An unpersisted handle needs no temporary upload cleanup.

`std/vision.resize_image(source, destination, width, height)` fits a local
image within the bounds and returns the resulting dimensions. It decodes
the image with Pillow, applies size limits and exports PNG or JPEG. Install
the `vision` extra, grant `--allow-python` and use an output path that does
not yet exist.

## Tests, structured logs and debugging

`std/test.stub(value)` returns a callable that returns a fixed value.
`calls(stub)` exposes its positional and named arguments. Use the same
helper as a spy by asserting which calls your application made.
`test.fixture(setup, scenario, teardown)` passes the resource to the
scenario and releases it in `finally`. Define native tests as `test_*.pa`
in the project test directory and run `nexpro test`.

`std/log.write(level, message, fields)` writes JSON to standard error.
Use `nexpro run --trace` for statement locations and the NexPro VS Code
debug adapter for breakpoints. Use named exceptions and composition to
keep application logic testable. Use `finally` for deterministic cleanup.

See the [examples and run instructions](../examples/server-apps/README.md).


## Deploy a JSON API with ASGI

The development checkout includes `nexpro.asgi.create_app`. In your .pa
entry file, construct a `std/http` router in a global variable named `app`
and register its routes. Put the following in `service.py` next to it:

```python
from pathlib import Path
from nexpro.asgi import create_app

app = create_app(Path(__file__).with_name("api.pa"))
```

Install NexPro from source and install a Python ASGI server such as Uvicorn.
Run `uvicorn service:app` to try locally. Configure access controls and TLS
through your deployment platform. The adapter accepts JSON bodies up to
1 MiB and serializes handler execution within each worker. Workers have
separate state. Use a shared database for shared state. The adapter does
not forward cookies or support multipart input. An optional `io_root`
keyword grants access to an existing data directory.

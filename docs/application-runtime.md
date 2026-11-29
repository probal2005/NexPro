# NexPro application runtime

The modules below work in the local interpreter and standalone Python.
Use `--io-root DIRECTORY` for file and SQLite access and `--allow-network`
for outbound networking, TCP listeners, and MySQL. The public Playground
can parse and encode URLs. Its browser runtime does not grant host files,
background workers, network access or optional Python adapters.

See the [advanced runtime reference](advanced-runtime.md) for task composition, binary data and plugin examples.

## 9.7. Buffered files

`std/stream_file.open(path, mode, encoding, buffer_size)` opens a managed
handle. Text uses `r`, `w`, `a`, or exclusive creation `x`, with UTF-8 as
the default encoding. Add `b` to use byte lists whose elements are integers
from 0 to 255. The default buffer is platform-managed. The optional buffer
size accepts a positive integer.

- `read(handle, size)` reads a bounded chunk. The default is 65,536 units.
  It returns empty text or an empty list at EOF.
- `write(handle, data)` returns the number of units written.
- `flush(handle)` flushes buffered data. `close(handle)` releases the handle.
  Use `finally` to close files, including on failed writes.

File handles stay inside NexPro. The I/O root grants capability to paths
inside its resolved directory. Use ordinary OS permissions to control which
paths a local user may read or write.

## 9.8. Tasks and channels

Import `std/task`. `pool(workers, capacity)` creates a bounded thread pool.
It accepts 1–16 workers and at most 256 running and queued tasks combined.

- `run(function, arguments)` calls a function on the current thread.
- `start(pool, function, arguments)` schedules work and returns a task handle.
  Arguments default to an empty list. A full pool raises `pool_full`.
- `result(task, timeout)` waits for a result or raises the task's error.
  Waiting can time out without stopping the task.
- `cancel(task)` returns true if queued work was cancelled before starting.
  A running function can stop when `cancelled()` becomes true.
- `close(pool)` requests cancellation, cancels queued work, and joins running
  workers. Use it in a `finally` block on the main thread. Worker functions
  should use finite timeouts and check for cancellation.
- `channel(capacity)` creates a bounded queue. `send(channel, value, timeout)`
  and `receive(channel, timeout)` exchange a JSON copy of the message. Use
  JSON-compatible values with text keys for dictionaries.

Scheduling priority is managed by the host OS, and host Python determines how
threads execute CPU-bound work. Worker arguments and globals can contain
shared references. Use messages to transfer data by value and locks to
coordinate intentional shared writes.

## 9.9. Locking

`std/sync.lock(reentrant)` creates a mutex. Pass `true` to let the owning
thread acquire it again. `with_lock(lock, function, arguments, timeout)`
runs the callback while holding the lock and releases it when the callback
returns or throws. A deadline raises `lock_timeout`. Acquire shared locks in
a consistent order and avoid joining another worker while holding a lock it
needs.

## 10.0. Networking

`std/net.parse_url(url)` returns scheme, host, port, path, query, and fragment.
`encode_url(text)` percent-encodes a single component. `request(method, url,
body, headers, timeout)` issues a direct HTTP or HTTPS request and returns
`status`, `headers` and `bytes`. Responses are limited to one MiB. HTTPS uses
the host trust store. The caller can inspect a redirect response and decide
whether to issue another request.

For TCP, `listen(port, timeout)` binds IPv4 loopback. Port 0 chooses an
available port. Use `port(listener)`, `accept(listener)`, and
`connect(host, port, timeout)`. Each `send(socket, text)` produces a bounded
UTF-8 frame and `receive(socket)` reads one frame, returning null when the
peer closes cleanly between frames. Partial frames fail the connection.
Close listener and connection handles with `close(socket)` in `finally`.

## 10.1. NDBC

`std/ndbc.connect("sqlite", path)` opens a local or in-memory SQLite
database. `connect("mysql", options)` uses the existing MySQL driver,
TLS options and network permission. Install the `mysql` extra for this
driver. MongoDB keeps its document API.

- `execute(connection, sql, parameters)` returns rows or an affected-row
  count. `query` returns a result cursor. Use `columns(cursor)` for column
  labels, `next(cursor)` for a row or null, and `close_cursor(cursor)`.
- Bind values in a positional list using `?` markers. The MySQL adapter
  converts markers to the native driver form while preserving quoted values
  and comments. Use dialect-compatible SQL where sharing statements.
- Use `begin`, `commit` and `rollback` explicitly. Connections and borrowed
  leases share these operations.
- `pool(driver, options, capacity)` creates a pool owned by its creating
  thread. `acquire` borrows one connection and `release` closes open
  cursors, rolls back pending work and returns the connection. Release all
  leases before `close_pool`. In-memory SQLite needs pool capacity 1.

## 10.2. Packages and face detection

Install the `vision` extra, for example `python -m pip install '.[vision]'`
from a source checkout. Run with `--allow-python` and an explicit I/O root.
`std/vision.detect_faces(image_path, minimum_size)` returns rectangles with
integer `x`, `y`, `width` and `height`. Coordinates are pixels from the
upper-left corner. The optional OpenCV classifier detects frontal faces,
and the adapter reports locations without identity data.

The [local example package](../examples/application-runtime/packages/face-records/)
exports a typed `Face` record and a scanner. The application consumes it
through a versioned manifest and committed package lock. Use
`nexpro check --types` inside the application directory to verify imports
and types, and `nexpro lock` after reviewing deliberate dependency changes.

Try the [five application programs](../examples/application-runtime/README.md).

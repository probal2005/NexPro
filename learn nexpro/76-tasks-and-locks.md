# 76. Tasks, channels, and locks

A worker pool runs background tasks using a fixed number of threads. The
capacity also limits queued tasks. Use a channel to communicate by value.
Use a mutex to coordinate a change to shared state.

Try the [Snake engine](../examples/application-runtime/snake.pa). The main
task reads the player's input and sends direction changes. The engine
returns its score and status. End both operations in a `finally` block.

**Practice.** Run a counter update from two workers under one lock. Add a
second lock and require both functions to acquire them in the same order.
Return a distinct status when a worker sees `cancelled()`.

See [tasks](../docs/application-runtime.md#98-tasks-and-channels) and
[locking](../docs/application-runtime.md#99-locking).

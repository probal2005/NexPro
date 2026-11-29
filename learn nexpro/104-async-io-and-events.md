# 104. Concurrent I/O, timers, and events

A task handle represents work started on a bounded worker. A timer schedules a callback after a delay. A named event can notify listeners in registration order.

Use `std/task.all` to keep task results in input order, or `race` to consume the first completed result. Unlike an event callback, a task handle can be waited on and cancelled. Compare this API with promises and async/await in other languages.

**Practice.** Start Group Chat with three clients. Send one message from each. Confirm all clients see the same order, then disconnect one peer and watch the remaining clients continue.

[Group Chat source and commands](../examples/advanced-runtime/README.md#group-chat)

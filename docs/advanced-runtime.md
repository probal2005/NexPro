# Advanced NexPro runtime

NexPro 13.0 adds worker task composition, events, fixed byte buffers,
regional formatting, and interface-based plugin dispatch. The examples
work with the interpreter and standalone Python.

## Concurrent I/O and timers

Create a bounded `std/task.pool` before launching tasks. Use `finally` to
close it. The returned task handles work with the existing `result` and
`cancel` APIs. The local runtime requires `--allow-network` for network
operations. The browser Playground supports the pure data helpers.

| API | Behavior |
| --- | --- |
| `after(pool, seconds, callback, args?)` | Schedule a callback after a delay. Cancelling its wait raises `task_cancelled`. |
| `all(tasks, timeout?)` | Wait for the group and return results in input order. A failed task propagates its error. |
| `race(tasks, timeout?)` | Return `index` and `value` for the first observed completed task. If several are ready, pick the earliest listed index. |
| `receive_socket(pool, socket)` | Receive a framed peer message on a worker. A clean disconnect returns null. |
| `http(pool, method, url, body?, headers?, timeout?)` | Run the existing bounded HTTP client on a worker. |

Group waits use one deadline. A wait timing out leaves task ownership with
the caller. Cancel unnecessary work and close sockets during cleanup.
A running network operation obeys its socket timeout. This API composes
task handles and uses the current NexPro syntax.

## Events

`std/events.new()` creates an emitter. `on(emitter, name, callback)`
returns a subscription token. `emit(emitter, name, value?)` calls listeners
in registration order and returns their results. `off(emitter, token)`
removes one subscription.

Emission runs synchronously on the calling task. Subscription changes take
effect on future emissions. Use the local worker API when a listener needs
concurrent I/O. Use channels and mutexes for process-local coordination.
The binary view API requires caller-side synchronization when threads share
a buffer.

## Binary views

`std/binary.buffer(size_or_bytes)` allocates at most one MiB. A buffer holds
bytes in the range 0–255. `bytes(buffer)` returns a list copy.

`view(buffer, kind, offset?, count?, endian?)` creates an indexed integer
view over that storage. Kinds are `u8`, `i8`, `u16`, `i16`, `u32`, `i32`,
`u64` and `i64`. The default byte order is big endian. Views use zero-based,
nonnegative indices. They share data with other views over the same buffer.
A write outside the integer range raises a runtime error and leaves the
buffer unchanged.

## Locale formatting

`std/locale.number(value, locale)` formats exact integers and finite decimal
values. `date(value, locale)` formats a Gregorian calendar date.
`list(values, locale)` joins a list of text values. The supported locales are
`en-US` and `bn-BD`. Bengali formatting uses Bengali digits and South Asian
grouping. The library supplies deterministic formats independent of host
locale configuration.

## Public metadata and plugins

`std/reflect.describe(value)` returns language type information. Records
report public fields. Classes and instances report their public method
names and class name. Instances also report public fields. Static methods
are listed separately.

`invoke(plugin, interface, method, args?)` calls a public instance method
declared by the interface. It checks nominal interface membership before
dispatch. Define your interface in an explicitly imported NexPro module so
each plugin uses the same contract. Compose plugins through their exported
classes and public methods. For comparison, getter proxies intercept property
access and weak maps associate metadata with objects without extending their
lifetime. The 13.0 plugin API exposes explicit public introspection and
interface dispatch.

## Reproduce the capstones

See the [advanced examples](../examples/advanced-runtime/README.md) for Group
Chat, the Regional Reports Dashboard, Plugin Documentation, and the
archived COVID-19 Tracker. See the [server application examples](../examples/server-apps/README.md)
for Signup, Admin Login and Uploader.

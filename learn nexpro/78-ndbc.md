# 78. Database cursors and pools

NDBC gives SQLite and MySQL a shared connection and transaction API.
A result cursor visits rows in order. A pool bounds the number of open
connections and reuses them after a lease ends.

Try the [Orders example](../examples/application-runtime/orders.pa). It
commits one insert, rolls a second insert back, and reads the first row
through a result cursor. Its query binds the order ID in a parameter list.

**Practice.** Remove the explicit rollback and release the lease. Acquire
it again and check that the uncommitted row is absent.

See [NDBC](../docs/application-runtime.md#101-ndbc).

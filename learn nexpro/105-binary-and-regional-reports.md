# 105. Binary views and regional formatting

A buffer stores bytes. A view interprets a region as fixed-width integers with a given byte order. A locale formatter changes the display of a number or date while preserving the source value.

Run Binary Demo. It writes 9,007,199,254,740,993 to a `u64` view, then reads the same bytes through a little-endian view. The Regional Reports Dashboard presents the number in English and Bengali.

**Practice.** Swap the byte order and predict the last item's value. Format an exact decimal in both locales. Use a mutex if workers share a mutable buffer.

[Binary demo](../examples/advanced-runtime/binary-demo.pa) · [Dashboard source](../examples/advanced-runtime/dashboard.pa)

# 79. Optional adapters and typed packages

A NexPro package exports a deliberate public API. A dependency manifest
selects a compatible source and the lock records its resolved version and
content. An optional native adapter supplies computation through that API.

Run [Face Detection](../examples/application-runtime/faces.pa) with the
`vision` extra and an I/O root containing a local photograph. The
[face-records package](../examples/application-runtime/packages/face-records/)
converts adapter results to the typed `Face` record before returning them.

**Practice.** Print the area of each detected rectangle. Then review a
local change to the package and regenerate the lock with `nexpro lock`.

See [packages and face detection](../docs/application-runtime.md#102-packages-and-face-detection).

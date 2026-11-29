# 75. Buffered text and binary files

A stream moves data through a handle in chunks. A text stream decodes bytes
to Unicode. A binary stream returns byte lists. Buffering avoids requiring a
separate device read or write for every item.

Try the [Text Editor](../examples/application-runtime/editor.pa). The reader
uses bounded reads and the writer opens the output with exclusive creation.

**Practice.** Open a binary file in `rb`, read a block, then open another
file in `xb` and write that block. Use `finally` to release both handles.
Try opening a path outside the configured I/O root and inspect the error.

See [buffered files](../docs/application-runtime.md#97-buffered-files).

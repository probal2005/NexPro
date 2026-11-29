# 77. URLs, HTTP, and TCP

A URL identifies a resource. Percent-encode a component when you need a
literal delimiter or a character outside the URL's unreserved set. An HTTP
response includes a status, headers and body. TCP delivers a byte stream,
so the NexPro TCP API adds framing to preserve message boundaries.

Run the [two-client Chat](../examples/application-runtime/chat.pa) with
`--allow-network`. Its listener binds loopback and the clients each send
one UTF-8 message.

**Practice.** Send a multiline message and verify that the receiver still
gets exactly one frame. Close the client and observe how the server handles
the next read.

See [networking](../docs/application-runtime.md#100-networking).

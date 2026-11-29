# 106. Public metadata and plugin interfaces

Introspection describes values at runtime. An interface defines what a plugin can do. A class implements that interface and the consumer can call its declared operations.

Plugin Documentation imports two implementations of one PageSection contract. It lists public metadata with `std/reflect.describe` and invokes named methods through that interface. Proxy and weak-reference concepts describe different mechanisms for intercepting accesses or attaching metadata.

**Practice.** Add another section plugin. Give it one extra public method and verify interface dispatch only accepts declared operations.

[Plugin Documentation source](../examples/advanced-runtime/doc-generator.pa)

# 103. Application classes, tests, and debugging

Classes group state and behavior. Composition lets a handler receive a collaborator that tests can replace. Use a named exception for recoverable failure, structured logging for operational information, and `finally` for deterministic cleanup.

Review the Accounts class and its private connection. Run `nexpro test` in the application examples to execute the fixture and record the stub's arguments. Set a breakpoint in a handler or run with `--trace` to inspect statement locations.

**Quiz.** What does a fixture own? How do inheritance and composition affect testing? Make a scenario fail and verify teardown still runs.

[Account class](../examples/server-apps/accounts.pa) · [Test source](../examples/server-apps/tests/test_double.pa)

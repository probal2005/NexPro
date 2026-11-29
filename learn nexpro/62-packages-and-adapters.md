# 62. Package publishing, locking, and database adapters

[Course index](README.md)

A package artifact contains the source and resolved dependency tree for a
specific release. A lock records which local package versions and source hashes
a project expects.

## Publish and reuse invoice rules

Use a disposable copy of the [invoice project example](../examples/project-workflow/).
From the repository root:

sh
cd examples/project-workflow/invoice-rules
nexpro package publish ../registry
cd ../invoice-tool
nexpro package install ../registry invoice-rules 1.0.0


Replace the path of `rules` in the invoice tool manifest with the path printed
by install. Keep the existing version constraint. Run:

sh
nexpro lock
nexpro deps
nexpro test


The tests still pass. The registry contains `invoice-rules/1.0.0.nexpkg`, and
the project contains `nexpro.lock`.

## Optional server databases

SQLite is included with Python. Install the MySQL or MongoDB extra when a
project needs a server database and run it with `--allow-network`. Server
connections verify TLS certificates. Connection inputs should come from a
local configuration file or standard input. See the
[adapter signatures and examples](../docs/host-runtime.md#optional-server-databases).

## Exercise

Edit an installed package's .pa source in the disposable copy, then run
`nexpro test`. Review the change before regenerating the lock.

<details>
<summary>Show the answer</summary>

NexPro reports a stale dependency lock. Restore the installed source to
recover the original lock, or run `nexpro lock` to record reviewed changes.

</details>

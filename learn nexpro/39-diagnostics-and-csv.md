# Check, debug, and validate a two-CSV project

Use [Inventory Reconciliation](../projects/inventory-reconciliation/) to
compare expected and counted stock. Its `.pa` files validate both inputs,
index rows by SKU, and count matches, quantity differences, missing items,
and unexpected items.

## Check before running

From the project folder, run:

```sh
nexpro check --project
nexpro test
nexpro bundle > inventory.json
```

Change the import in `main.pa` to a missing filename and run the check again.
Read the file and line in the diagnostic, then restore the original path.
Try **NexPro: Check Syntax** in VS Code or open the bundle from **Inputs &
files** in the Playground and choose **Check syntax**.

## Read a failed test

Change the expected quantity-difference count in the `mixed_count` case,
then run `nexpro test`. Compare **Expected** and **Actual**. The reported
recent statements show the last eight source locations executed. A runtime
failure also shows the call stack when source locations are available.
Restore the expected count and confirm that both cases pass.

## Validate stock files

[Open Inventory Reconciliation](https://nexpro-playground.vercel.app/tool.html?example=inventory-reconciliation).
Upload two files with `sku,quantity` headers. Include a negative quantity,
a row with too few cells, and an otherwise valid row after them. The tool
reports the first validation issues and compares the surviving valid rows.
Rename a required header to see the tool flag an incomplete comparison.

## Verify a package version

In [the invoice tool project](../examples/project-workflow/invoice-tool/),
run `nexpro deps` to see the version loaded from the package directory and
the range required by the tool. Change the lower bound to `>=2.0.0` and run
`nexpro check --project`. The diagnostic names the package and its version.
Restore the original range and run the named tests.

[Course index](README.md) · [Next lesson →](40-callbacks.md)

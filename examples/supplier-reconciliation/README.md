<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Supplier reconciliation

This NexPro 8.7 example validates supplier and stock catalog CSVs, joins
them by SKU, and reports accepted IDs, rejected rows with reasons, and
unmatched SKUs. Its decimal total includes invoices and subtracts credit
notes. The report also identifies overdue matched rows.

From the repository root, run the sample through either execution mode:

```sh
nexpro check --types examples/supplier-reconciliation/main.pa
nexpro run examples/supplier-reconciliation/main.pa < examples/supplier-reconciliation/sample.json
nexpro compile examples/supplier-reconciliation/main.pa -o supplier.py
python supplier.py < examples/supplier-reconciliation/sample.json
```

Both execution modes report three accepted rows, four rejected rows, one unmatched
SKU, and an exact total of `2.75`. To use the Playground, paste [main.pa](main.pa)
into the editor and paste [sample.json](sample.json) into **Program input**.

Supply one JSON line with `catalog` and `supplier` CSV text and an ISO
`as_of` date. The catalog needs `sku,available`. The supplier data needs
`id,sku,quantity,unit_price,kind,due`. Use `invoice` or `credit` as the kind.
Duplicate IDs among structurally valid supplier rows are rejected. An
invalid catalog or duplicate catalog SKU stops the reconciliation.

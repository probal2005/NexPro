<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Inventory Reconciliation

Compare expected stock with a physical count and see matching, changed, missing, and unexpected SKUs. [Read the NexPro code](main.pa).

[Open the live tool](https://nexpro-playground.vercel.app/tool.html?example=inventory-reconciliation) to upload two files. Select **Inventory Reconciliation** in the Playground and click **Run** for the sample. Use **Preview tool** to provide two CSV files. Each file needs `sku` and `quantity` columns. The tool reports invalid quantities, malformed row widths, and duplicate SKUs. It keeps the first valid row for a repeated SKU and compares complete files using the valid records.

```json
{
  "expected": "sku,quantity\nA,2\nB,5\nC,3\n",
  "counted": "sku,quantity\nA,2\nB,7\nD,4\nE,-1\nA,8\n"
}
```

Run the current source with NexPro 6.0 or later.

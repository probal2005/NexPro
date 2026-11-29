<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Purchase Price Audit

Compare ordered prices against billed prices and flag unmatched or duplicate SKUs. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/purchase-price-audit/).

## How it works

Each billed SKU supplies a unit price. The report multiplies the price difference by ordered quantity. Duplicate bill prices are excluded.

**NexPro 6.0 features** — CSV validation, table joins, optional lookups, exact decimals, and interpolation.

## Run locally

Run `nexpro run projects/purchase-price-audit/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/purchase-price-audit/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "orders": "sku,quantity,unit_price\nA,3,2.00\nB,2,4.00\nC,1,5.00",
  "bills": "sku,unit_price\nA,2.15\nB,3.90\nD,2.00\nD,2.10"
}
```

## Expected output

```json
{
  "total_variance": "0.25",
  "differences": [
    {
      "sku": "A",
      "difference": "0.45"
    },
    {
      "sku": "B",
      "difference": "-0.20"
    }
  ],
  "unmatched": [
    "C"
  ],
  "issues": [
    "Duplicate bill SKU D"
  ]
}
```

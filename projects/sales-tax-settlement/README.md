<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Sales Tax Settlement

Calculate per-region tax for sales and credits with explicit rounding. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/sales-tax-settlement/).

## How it works

Enter tax rates as decimal fractions. This example uses per-line half-up rounding and deducts credits.

**NexPro 6.0 features** — Decimal rounding, type aliases, pattern matching, and dictionary comprehensions.

## Run locally

Run `nexpro run projects/sales-tax-settlement/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/sales-tax-settlement/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "rates": [
    {
      "region": "N",
      "rate": "0.075"
    },
    {
      "region": "S",
      "rate": "0.05"
    }
  ],
  "sales": [
    {
      "id": "T1",
      "region": "N",
      "amount": "10.10",
      "kind": "sale"
    },
    {
      "id": "T2",
      "region": "N",
      "amount": "2.00",
      "kind": "credit"
    },
    {
      "id": "T3",
      "region": "S",
      "amount": "5.00",
      "kind": "sale"
    },
    {
      "id": "T4",
      "region": "X",
      "amount": "2.00",
      "kind": "sale"
    }
  ]
}
```

## Expected output

```json
{
  "tax_total": "0.86",
  "regions": {
    "N": "0.61",
    "S": "0.25"
  },
  "issues": [
    {
      "id": "T4",
      "code": "unknown_region"
    }
  ]
}
```

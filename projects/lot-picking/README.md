<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Expiry-First Lot Picking

Allocate orders from the earliest valid lot and report shortages and expired stock. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/lot-picking/).

## How it works

Orders are fulfilled in input order, with partial allocations allowed. A lot is usable through its expiration date.

**NexPro 6.0 features** — Typed nested records, ISO dates, grouping, and dictionary comprehensions.

## Run locally

Run `nexpro run projects/lot-picking/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/lot-picking/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "as_of": "2024-06-01",
  "lots": [
    {
      "id": "late",
      "sku": "A",
      "expires": "2024-06-12",
      "units": 4
    },
    {
      "id": "early",
      "sku": "A",
      "expires": "2024-06-05",
      "units": 3
    },
    {
      "id": "expired",
      "sku": "A",
      "expires": "2024-05-31",
      "units": 10
    }
  ],
  "orders": [
    {
      "id": "O1",
      "sku": "A",
      "units": 5
    },
    {
      "id": "O2",
      "sku": "A",
      "units": 4
    }
  ]
}
```

## Expected output

```json
{
  "allocations": [
    {
      "order": "O1",
      "lot": "early",
      "units": 3
    },
    {
      "order": "O1",
      "lot": "late",
      "units": 2
    },
    {
      "order": "O2",
      "lot": "late",
      "units": 2
    }
  ],
  "shortages": [
    {
      "order": "O2",
      "missing": 2
    }
  ],
  "expired": [
    "expired"
  ],
  "remaining": {
    "late": 0,
    "early": 0
  }
}
```

<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Receivables Aging

Bucket unpaid invoice balances by days past due and flag unreadable amounts or dates. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/receivables-aging/).

## How it works

A balance due today is current. The older bucket starts at 31 days past due.

**NexPro 6.0 features** — Typed nested records, date arithmetic, decimals, and dictionary comprehensions.

## Run locally

Run `nexpro run projects/receivables-aging/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/receivables-aging/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "as_of": "2024-04-15",
  "invoices": [
    {
      "id": "R1",
      "due": "2024-04-20",
      "amount": "10.10",
      "paid": "1.00"
    },
    {
      "id": "R2",
      "due": "2024-04-10",
      "amount": "20.00",
      "paid": "10.25"
    },
    {
      "id": "R3",
      "due": "2024-03-01",
      "amount": "5.50",
      "paid": "0.00"
    }
  ]
}
```

## Expected output

```json
{
  "balances": {
    "current": "9.10",
    "overdue": "9.75",
    "over_30": "5.50"
  },
  "open": [
    {
      "id": "R1",
      "bucket": "current",
      "days_past_due": 0,
      "balance": "9.10"
    },
    {
      "id": "R2",
      "bucket": "overdue",
      "days_past_due": 5,
      "balance": "9.75"
    },
    {
      "id": "R3",
      "bucket": "over_30",
      "days_past_due": 45,
      "balance": "5.50"
    }
  ],
  "issues": []
}
```

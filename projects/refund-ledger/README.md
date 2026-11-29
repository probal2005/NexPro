<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Refund Ledger

Apply charges and refunds in order while rejecting excessive refunds and duplicate events. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/refund-ledger/).

## How it works

Events are applied in input order. Once an event is recognized, its ID cannot be reused.

**NexPro 6.0 features** — Union types, pattern matching, decimal balances, and optional lookup.

## Run locally

Run `nexpro run projects/refund-ledger/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/refund-ledger/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
[
  {
    "id": "E1",
    "order": "O1",
    "kind": "charge",
    "amount": "12.50"
  },
  {
    "id": "E2",
    "order": "O1",
    "kind": "refund",
    "amount": "2.25"
  },
  {
    "id": "E3",
    "order": "O1",
    "kind": "refund",
    "amount": "11.00"
  },
  {
    "id": "E2",
    "order": "O1",
    "kind": "refund",
    "amount": "2.25"
  }
]
```

## Expected output

```json
{
  "posted": [
    "E1",
    "E2"
  ],
  "balances": {
    "O1": "10.25"
  },
  "issues": [
    {
      "id": "E3",
      "code": "excess_refund"
    },
    {
      "id": "E2",
      "code": "duplicate_event"
    }
  ]
}
```

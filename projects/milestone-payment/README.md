<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Milestone Payment Review

Match contract milestones with approvals and total the amounts ready to pay. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/milestone-payment/).

## How it works

Only matching approvals on or before the review date release a payment.

**NexPro 6.0 features** — Typed collection conversion, table joins, date comparison, and exact decimal totals.

## Run locally

Run `nexpro run projects/milestone-payment/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/milestone-payment/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "as_of": "2024-07-15",
  "milestones": [
    {
      "id": "M1",
      "due": "2024-07-10",
      "amount": "100.25"
    },
    {
      "id": "M2",
      "due": "2024-07-12",
      "amount": "45.40"
    },
    {
      "id": "M3",
      "due": "2024-07-20",
      "amount": "20.00"
    }
  ],
  "acceptances": [
    {
      "id": "M1",
      "date": "2024-07-12",
      "decision": "approved"
    },
    {
      "id": "M2",
      "date": "2024-07-14",
      "decision": "pending"
    },
    {
      "id": "X",
      "date": "2024-07-11",
      "decision": "approved"
    }
  ]
}
```

## Expected output

```json
{
  "payable": "100.25",
  "ready": [
    {
      "id": "M1",
      "late_days": 2
    }
  ],
  "held": [
    {
      "id": "M2",
      "reason": "Awaiting valid approval"
    },
    {
      "id": "M3",
      "reason": "Approval missing"
    }
  ],
  "unknown": [
    "X"
  ]
}
```

<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Meter Billing

Join consecutive meter readings, compute exact charges, and flag gaps or resets. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/meter-billing/).

## How it works

Each valid meter charge is rounded to two decimal places before summing. Decreasing readings are flagged for review.

**NexPro 6.0 features** — CSV validation, table joins, destructuring, decimal rounding, and dictionary comprehensions.

## Run locally

Run `nexpro run projects/meter-billing/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/meter-billing/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "previous": "meter,reading\nA,100\nB,50\nC,15",
  "current": "meter,reading\nA,112\nB,45\nD,9",
  "tariff": "0.175"
}
```

## Expected output

```json
{
  "usage": 12,
  "total": "2.10",
  "charges": [
    {
      "meter": "A",
      "usage": 12,
      "charge": "2.10"
    }
  ],
  "missing_current": [
    "C"
  ],
  "missing_previous": [
    "D"
  ],
  "issues": [
    "B: Reading decreased."
  ]
}
```

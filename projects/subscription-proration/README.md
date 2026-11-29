<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Subscription Proration

Calculate daily seat charges across mid-cycle seat changes. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/subscription-proration/).

## How it works

The finish date is exclusive. A seat change takes effect at the start of its date, including leap day.

**NexPro 6.0 features** — Typed dates and decimals, nested record conversion, sort keys, and interpolation.

## Run locally

Run `nexpro run projects/subscription-proration/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/subscription-proration/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "start": "2024-02-27",
  "finish": "2024-03-03",
  "seat_day_rate": "0.50",
  "seats": 2,
  "changes": [
    {
      "date": "2024-03-01",
      "seats": 3
    },
    {
      "date": "2024-02-29",
      "seats": 4
    }
  ]
}
```

## Expected output

```json
{
  "seat_charge": "7.00",
  "segments": [
    {
      "start": "2024-02-27",
      "end": "2024-02-29",
      "days": 2,
      "seats": 2,
      "charge": "2.00"
    },
    {
      "start": "2024-02-29",
      "end": "2024-03-01",
      "days": 1,
      "seats": 4,
      "charge": "2.00"
    },
    {
      "start": "2024-03-01",
      "end": "2024-03-03",
      "days": 2,
      "seats": 3,
      "charge": "3.00"
    }
  ]
}
```

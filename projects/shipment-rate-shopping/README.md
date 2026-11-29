<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Shipment Rate Shopping

Compare eligible parcel quotes and rank carriers by rounded cost. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/shipment-rate-shopping/).

## How it works

Weight rounds up to the next kilogram. Tied costs retain carrier input order.

**NexPro 6.0 features** — Typed records, decimal rounding, comprehensions, and anonymous sort keys.

## Run locally

Run `nexpro run projects/shipment-rate-shopping/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/shipment-rate-shopping/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "zone": "N",
  "grams": 1250,
  "rates": [
    {
      "carrier": "Swift",
      "zone": "N",
      "max_grams": 2000,
      "base": "3.00",
      "per_kg": "0.85"
    },
    {
      "carrier": "Parcel",
      "zone": "N",
      "max_grams": 5000,
      "base": "2.50",
      "per_kg": "0.95"
    },
    {
      "carrier": "Local",
      "zone": "S",
      "max_grams": 3000,
      "base": "1.50",
      "per_kg": "0.90"
    }
  ]
}
```

## Expected output

```json
{
  "billable_kg": 2,
  "best": {
    "carrier": "Parcel",
    "cost": "4.40"
  },
  "quotes": [
    {
      "carrier": "Parcel",
      "cost": "4.40"
    },
    {
      "carrier": "Swift",
      "cost": "4.70"
    }
  ],
  "issues": []
}
```

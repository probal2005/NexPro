<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Event Venue Budget Planner

Rank venues by total cost and identify options with too few seats. [Read the NexPro code](main.pa)

[Open the live form](https://nexpro-playground.vercel.app/projects/event-venue-budget/) · [Calculation rules](rules.pa) · [Validation tests](test_rules.pa)

## Run

From the repository root, run:

```sh
nexpro run projects/event-venue-budget/main.pa < projects/event-venue-budget/sample.json
nexpro run projects/event-venue-budget/test_rules.pa
```

Use integer cents and basis points for contingency. A contingency of `1000` means 10%. Contingency is rounded half up to the nearest cent. Ties keep input order.

## Sample input

```json
{"guests":40,"contingency_basis_points":1000,"venues":[{"name":"Atrium","capacity":60,"fixed_cents":30000,"catering_cents_per_guest":2000},{"name":"Studio","capacity":45,"fixed_cents":15000,"catering_cents_per_guest":1800},{"name":"Loft","capacity":35,"fixed_cents":10000,"catering_cents_per_guest":1200}]}
```

## Expected output

```json
{
  "cheapest": "Studio",
  "eligible": [
    {
      "name": "Studio",
      "base_cents": 87000,
      "contingency_cents": 8700,
      "total_cents": 95700
    },
    {
      "name": "Atrium",
      "base_cents": 110000,
      "contingency_cents": 11000,
      "total_cents": 121000
    }
  ],
  "excluded": [
    {
      "name": "Loft",
      "missing_seats": 5
    }
  ]
}
```

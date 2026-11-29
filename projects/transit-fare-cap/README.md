<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Transit Fare Cap Calculator

Apply daily and Monday-to-Sunday weekly caps to transit fares. [Read the NexPro code](main.pa)

[Open the live form](https://nexpro-playground.vercel.app/projects/transit-fare-cap/) · [Calculation rules](rules.pa) · [Validation tests](test_rules.pa)

## Run

From the repository root, run:

```sh
nexpro run projects/transit-fare-cap/main.pa < projects/transit-fare-cap/sample.json
nexpro run projects/transit-fare-cap/test_rules.pa
```

Enter dates as `YYYY-MM-DD` and fares in integer cents. Weeks reset on Monday. Charges are attributed to each travel date in chronological order.

## Sample input

```json
{"daily_cap_cents":500,"weekly_cap_cents":900,"journeys":[{"date":"2024-05-07","fare_cents":550},{"date":"2024-05-06","fare_cents":300},{"date":"2024-05-06","fare_cents":300},{"date":"2024-05-13","fare_cents":300}]}
```

## Expected output

```json
{
  "days": [
    {
      "date": "2024-05-06",
      "week_start": "2024-05-06",
      "uncapped_cents": 600,
      "charged_cents": 500
    },
    {
      "date": "2024-05-07",
      "week_start": "2024-05-06",
      "uncapped_cents": 550,
      "charged_cents": 400
    },
    {
      "date": "2024-05-13",
      "week_start": "2024-05-13",
      "uncapped_cents": 300,
      "charged_cents": 300
    }
  ],
  "total_cents": 1200
}
```

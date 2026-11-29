<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Savings Goal Planner

Forecast a savings balance and see when it reaches a target. [Read the NexPro code](main.pa)

[Open the live form](https://nexpro-playground.vercel.app/projects/savings-goal/) · [Calculation rules](rules.pa) · [Validation tests](test_rules.pa)

## Run

From the repository root, run:

```sh
nexpro run projects/savings-goal/main.pa < projects/savings-goal/sample.json
nexpro run projects/savings-goal/test_rules.pa
```

Money fields are decimal strings. Deposits begin in month one. The forecast excludes interest and stops after 1,200 deposits. A goal that cannot be reached within the forecast has `months: null`.

## Sample input

```json
{"target":"500.00","starting":"125.00","monthly":"150.00"}
```

## Expected output

```json
{
  "reached": true,
  "months": 3,
  "schedule": [
    {
      "month": 0,
      "balance": "125.00"
    },
    {
      "month": 1,
      "balance": "275.00"
    },
    {
      "month": 2,
      "balance": "425.00"
    },
    {
      "month": 3,
      "balance": "575.00"
    }
  ]
}
```

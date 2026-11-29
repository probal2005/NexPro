<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Production Yield Report

Calculate good, rejected and rework rates for each production batch. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/production-yield/) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/production-yield/main.pa < projects/production-yield/sample.json
nexpro run projects/production-yield/test_rules.pa
```

Counts are nonnegative integers. The three rates are rounded separately to basis points. A zero-unit batch has undefined rates and reports null.

## Sample input

```json
{"batches":"batch,good,rejected,rework\nB1,90,5,5\nB2,0,0,0\n"}
```

## Expected output

```json
{
  "batches": [
    {
      "batch": "B1",
      "total": 100,
      "yield_bps": 9000,
      "rejected_bps": 500,
      "rework_bps": 500
    },
    {
      "batch": "B2",
      "total": 0,
      "yield_bps": null,
      "rejected_bps": null,
      "rework_bps": null
    }
  ],
  "batch_count": 2
}
```

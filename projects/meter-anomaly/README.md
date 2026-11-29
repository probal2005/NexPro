<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Utility Meter Anomaly Report

Flag missing dates, meter resets and above-threshold usage. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/meter-anomaly/) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/meter-anomaly/main.pa < projects/meter-anomaly/sample.json
nexpro run projects/meter-anomaly/test_rules.pa
```

Use data for one cumulative meter. Enter whole readings and a maximum daily usage threshold. The usage threshold is multiplied by days elapsed between readings.

## Sample input

```json
{"threshold":50,"readings":"date,reading\n2024-05-04,220\n2024-05-01,100\n2024-05-02,180\n2024-05-05,30\n"}
```

## Expected output

```json
{
  "issues": [
    {
      "date": "2024-05-02",
      "kind": "high_usage",
      "value": 80
    },
    {
      "date": "2024-05-04",
      "kind": "missing_days",
      "value": 1
    },
    {
      "date": "2024-05-05",
      "kind": "meter_reset",
      "value": -190
    }
  ],
  "issue_count": 3
}
```

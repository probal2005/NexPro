<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Energy Audit Dashboard

Compare whole kWh against a monthly baseline and show a chart and table. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/energy-audit-dashboard/) · [Sample web report](https://nexpro-playground.vercel.app/projects/energy-audit-dashboard/preview.html) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/energy-audit-dashboard/main.pa < projects/energy-audit-dashboard/sample.json
nexpro run projects/energy-audit-dashboard/test_rules.pa
```

Use unique YYYY-MM month labels to get chronological sorting. Current minus baseline is the change. The chart uses a common scale for all shown values.

## Sample input

```json
{"months":[{"month":"2024-02","current_kwh":520,"baseline_kwh":600},{"month":"2024-01","current_kwh":420,"baseline_kwh":500}]}
```

## Expected output

```json
{
  "months": [
    {
      "month": "2024-01",
      "current_kwh": 420,
      "baseline_kwh": 500,
      "change_kwh": -80
    },
    {
      "month": "2024-02",
      "current_kwh": 520,
      "baseline_kwh": 600,
      "change_kwh": -80
    }
  ],
  "current_kwh": 940,
  "baseline_kwh": 1100,
  "change_kwh": -160
}
```

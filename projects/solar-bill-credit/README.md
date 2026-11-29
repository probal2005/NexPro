<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Solar Bill Credit Estimator

Estimate a monthly bill from net energy and fixed charges. [Read the NexPro code](main.pa)

[Open the live form](https://nexpro-playground.vercel.app/projects/solar-bill-credit/) · [Calculation rules](rules.pa) · [Validation tests](test_rules.pa)

## Run

From the repository root, run:

```sh
nexpro run projects/solar-bill-credit/main.pa < projects/solar-bill-credit/sample.json
nexpro run projects/solar-bill-credit/test_rules.pa
```

Use whole kWh and integer cents. This model nets energy across one billing month, applies the supplied rates and fixed charge, and reports any credit left after the bill reaches zero.

## Sample input

```json
{"use_kwh":400,"generated_kwh":500,"import_rate_cents":24,"export_rate_cents":8,"fixed_cents":1200}
```

## Expected output

```json
{
  "imported_kwh": 0,
  "exported_kwh": 100,
  "charge_cents": 1200,
  "credit_cents": 800,
  "bill_cents": 400,
  "unused_credit_cents": 0
}
```

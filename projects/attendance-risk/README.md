<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Class Attendance Risk Checker

Calculate attendance and the consecutive classes needed to reach a target. [Read the NexPro code](main.pa)

[Open the live form](https://nexpro-playground.vercel.app/projects/attendance-risk/) · [Calculation rules](rules.pa) · [Validation tests](test_rules.pa)

## Run

From the repository root, run:

```sh
nexpro run projects/attendance-risk/main.pa < projects/attendance-risk/sample.json
nexpro run projects/attendance-risk/test_rules.pa
```

One basis point is 0.01 percentage points. Future classes are assumed to be attended. With no classes held, the rate is `null`. A 100% target is unreachable after a missed class, so `classes_needed` is `null`.

## Sample input

```json
{"held":20,"attended":14,"target_percent":75}
```

## Expected output

```json
{
  "rate_basis_points": 7000,
  "classes_needed": 4,
  "meets_target": false
}
```

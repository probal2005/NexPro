<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Numeric Data Quality Profile

Profile a numeric CSV column and flag rows with missing, invalid, or out-of-range values. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/numeric-data-profile/) · [Rules](rules.pa) · [Sample data](sample.json) · [Tests](test_rules.pa)

The CSV needs id and value headers. Bounds are inclusive. The report numbers data records from one and computes the sum and extrema from valid values only. When no values qualify, the extrema are null.

## Run locally

```sh
nexpro run projects/numeric-data-profile/main.pa < projects/numeric-data-profile/sample.json
nexpro run projects/numeric-data-profile/test_rules.pa
```

## Sample input

```json
{
  "minimum": 0,
  "maximum": 100,
  "csv": "id,value\nA,42\nB,\nC,abc\nD,120\nE,18\n"
}
```

## Expected output

```json
{
  "total": 5,
  "valid": 2,
  "minimum": 18,
  "maximum": 42,
  "sum": 60,
  "issues": [
    {
      "id": "B",
      "row": 2,
      "reason": "missing"
    },
    {
      "id": "C",
      "row": 3,
      "reason": "not_an_integer"
    },
    {
      "id": "D",
      "row": 4,
      "reason": "out_of_range"
    }
  ]
}
```

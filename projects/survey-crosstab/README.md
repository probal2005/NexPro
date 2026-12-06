<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Weighted Survey Cross-Tab

Summarize weighted choices within each group while retaining raw response counts. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/survey-crosstab/) · [Rules](rules.pa) · [Sample data](sample.json) · [Tests](test_rules.pa)

Each row is one response. Group and choice labels are trimmed and compared case-sensitively. Shares use the group’s total weight. Each share is rounded separately, so rounded shares can differ slightly from 100%. Rates are rounded to the nearest whole basis point, with ties rounded up. One hundred basis points equal one percentage point.

## Run locally

```sh
nexpro run projects/survey-crosstab/main.pa < projects/survey-crosstab/sample.json
nexpro run projects/survey-crosstab/test_rules.pa
```

## Sample input

```json
{
  "responses": [
    {
      "group": "North",
      "choice": "Bus",
      "weight": 3
    },
    {
      "group": "North",
      "choice": "Rail",
      "weight": 1
    },
    {
      "group": "South",
      "choice": "Rail",
      "weight": 2
    },
    {
      "group": "North",
      "choice": "Bus",
      "weight": 2
    }
  ]
}
```

## Expected output

```json
{
  "responses": 4,
  "total_weight": 8,
  "groups": 2,
  "breakdown": [
    {
      "group": "North",
      "choice": "Bus",
      "responses": 2,
      "weight": 5,
      "share_bps": 8333
    },
    {
      "group": "North",
      "choice": "Rail",
      "responses": 1,
      "weight": 1,
      "share_bps": 1667
    },
    {
      "group": "South",
      "choice": "Rail",
      "responses": 1,
      "weight": 2,
      "share_bps": 10000
    }
  ]
}
```

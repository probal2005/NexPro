<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Paired Trial Outcome Report

Compare matched baseline and follow-up measurements and count the direction of each change. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/paired-trial/) · [Rules](rules.pa) · [Sample data](sample.json) · [Tests](test_rules.pa)

Use one pair per subject and a measurement where lower is better, such as processing time. Delta is follow-up minus baseline. The median of an even number of changes is the average of the two middle values. An empty trial has no median. This is a descriptive report.

## Run locally

```sh
nexpro run projects/paired-trial/main.pa < projects/paired-trial/sample.json
nexpro run projects/paired-trial/test_rules.pa
```

## Sample input

```json
{
  "pairs": [
    {
      "id": "A",
      "before": 20,
      "after": 16
    },
    {
      "id": "B",
      "before": 30,
      "after": 39
    },
    {
      "id": "C",
      "before": 10,
      "after": 10
    }
  ]
}
```

## Expected output

```json
{
  "pairs": 3,
  "improved": 1,
  "worsened": 1,
  "unchanged": 1,
  "total_delta": 5,
  "median_delta": 0,
  "changes": [
    {
      "id": "A",
      "before": 20,
      "after": 16,
      "delta": -4
    },
    {
      "id": "B",
      "before": 30,
      "after": 39,
      "delta": 9
    },
    {
      "id": "C",
      "before": 10,
      "after": 10,
      "delta": 0
    }
  ]
}
```

<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Binary Classification Scorecard

Evaluate binary predictions with a confusion matrix, accuracy, precision, recall, and F1. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/classification-scorecard/) · [Rules](rules.pa) · [Sample data](sample.json) · [Tests](test_rules.pa)

Label 1 is positive. Precision uses predicted positives, recall uses actual positives, and F1 uses twice the true-positive count divided by twice that count plus false positives and false negatives. A metric with a zero denominator returns null. Rates are rounded to the nearest whole basis point, with ties rounded up. One hundred basis points equal one percentage point.

## Run locally

```sh
nexpro run projects/classification-scorecard/main.pa < projects/classification-scorecard/sample.json
nexpro run projects/classification-scorecard/test_rules.pa
```

## Sample input

```json
{
  "predictions": [
    {
      "actual": 1,
      "predicted": 1
    },
    {
      "actual": 1,
      "predicted": 0
    },
    {
      "actual": 0,
      "predicted": 1
    },
    {
      "actual": 0,
      "predicted": 0
    },
    {
      "actual": 1,
      "predicted": 1
    }
  ]
}
```

## Expected output

```json
{
  "examples": 5,
  "matrix": {
    "true_positive": 2,
    "false_positive": 1,
    "true_negative": 1,
    "false_negative": 1
  },
  "accuracy_bps": 6000,
  "precision_bps": 6667,
  "recall_bps": 6667,
  "f1_bps": 6667
}
```

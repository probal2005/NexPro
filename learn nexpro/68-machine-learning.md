# 68. Train, score, and predict

[← Previous lesson](67-charts-and-statistics.md) · [Course index](README.md) · [Next lesson →](69-cpu-deep-learning.md)

## Definition and syntax

Use `fit`, `score`, and `predict` with `std/sklearn`. XGBoost and LightGBM expose the same flow through the boost extra.

## Use and limits

Use a holdout set to measure prediction error outside the training data. Regression reports mean absolute error. Classification uses integer labels and reports accuracy.

[Install the required adapter](../docs/python-interop.md#install-and-enable-adapters).

## Runnable example

[Open the example .pa file](examples/68-machine-learning.pa).

```nexpro
import "std/sklearn" as model
import "std/math" as math
trained = model.fit([[1], [2], [3], [4]], [10, 12, 14, 16], "regression", 7)
report = model.score(trained, [[5], [6]], [18, 20])
say math.round(report["mean_absolute_error"], 6)
say [math.round(value, 2) for value in model.predict(trained, [[7], [8]])]
```

**Expected output**

```text
0.0
[22.0, 24.0]
```

## Exercise

Change the first holdout target to 20.

<details>
<summary>Show the answer</summary>

The mean absolute error becomes 1.0. Predictions stay the same because training data was unchanged.

</details>

[← Previous lesson](67-charts-and-statistics.md) · [Course index](README.md) · [Next lesson →](69-cpu-deep-learning.md)

# 69. CPU deep learning and Python interoperability

[← Previous lesson](68-machine-learning.md) · [Course index](README.md)

## Definition and syntax

The optional PyTorch and TensorFlow/Keras adapters train a small dense regression model. Both return an in-memory model with `predict` and `score`.

## Use and limits

Install the torch extra for this example or use the tensorflow extra and change the import to `std/tensorflow`. Run with `--allow-python`. The example checks an error tolerance because exact results can vary by backend version.

[Install the required adapter](../docs/python-interop.md#install-and-enable-adapters).

## Runnable example

[Open the example .pa file](examples/69-cpu-deep-learning.pa).

```nexpro
import "std/torch" as model
features = [[value] for value in range(8)]
targets = [2 * value + 1 for value in range(8)]
trained = model.fit(features, targets, 160, 7)
report = model.score(trained, [[2], [5]], [5, 11])
say report["mean_absolute_error"] < 0.4
say len(model.predict(trained, [[2], [5]]))
```

**Expected output**

```text
true
2
```

## Exercise

Add a third prediction row.

<details>
<summary>Show the answer</summary>

The number of predictions becomes 3. The earlier score checks still use the original two rows.

</details>

[← Previous lesson](68-machine-learning.md) · [Course index](README.md)

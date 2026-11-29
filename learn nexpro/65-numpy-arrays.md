# 65. Numeric arrays and NumPy

[← Previous lesson](64-http-api.md) · [Course index](README.md) · [Next lesson →](66-pandas-dataframes.md)

## Definition and syntax

Create an array with `std/numpy.array(values, dtype)`. A rectangular array keeps its dimensions and one numeric type. Choose `float64`, `int64`, or `bool`.

## Use and limits

Run with the science extra and `--allow-python`. Shape and dtype have separate inspection functions. Integer arithmetic reports an error when a result exceeds int64.

[Install the required adapter](../docs/python-interop.md#install-and-enable-adapters).

## Runnable example

[Open the example .pa file](examples/65-numpy-arrays.pa).

```nexpro
import "std/numpy" as np
matrix = np.array([[1, 2], [3, 4]], "int64")
say np.shape(matrix)
say np.dtype(matrix)
say np.values(np.matmul(matrix, matrix))
```

**Expected output**

```text
[2, 2]
int64
[[7, 10], [15, 22]]
```

## Exercise

Replace the matrix with the 2×2 identity matrix.

<details>
<summary>Show the answer</summary>

The shape and dtype stay the same. The product is the identity matrix.

</details>

[← Previous lesson](64-http-api.md) · [Course index](README.md) · [Next lesson →](66-pandas-dataframes.md)

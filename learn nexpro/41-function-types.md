# 41. Function annotations and nullable types

[← Previous lesson](40-callbacks.md) · [Course index](README.md) · [Next lesson →](42-optional-access.md)

## Definition and syntax

An annotation checks a parameter, return value, or record field. Use `integer?` to accept an integer or `null`, and `-> integer?` for the return type.

## Advantages and limits

Typed boundaries reveal unexpected values. Checks happen at runtime. A default applies when an argument is omitted; an explicit null is passed through.

## Runnable example

[Open the example .pa source](examples/41-function-types.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
function discount(rate: integer? = 5) -> integer?
    return rate
end

say discount()
say discount(null)
say discount(0)
```

**Expected output**

```text
5
null
0
```

## Exercise

Call `discount("5")` inside a structured catch.

<details>
<summary>Show the answer</summary>

The error code is `function_parameter_type`.

</details>

[See the feature in a complete project](../projects/receivables-aging/).

[← Previous lesson](40-callbacks.md) · [Course index](README.md) · [Next lesson →](42-optional-access.md)

# 57. Classes, constructors, and methods

[← Previous lesson](56-generators.md) · [Course index](README.md) · [Next lesson →](58-inheritance.md)

## Definition and syntax

Use `class Name ... end` to group fields and methods. A call such as `Counter(10)` invokes `init`. Write `self` as the first argument in each method.

## Use and limits

Objects keep state between calls. Constructors and methods receive the object automatically. Other function arguments follow it in the declaration.

## Runnable example

[Open the .pa example](examples/57-classes.pa). Run it with `nexpro run` or paste it into the Playground.

```nexpro
class Counter
    function init(self, start)
        self.value = start
    end
    function add(self, step)
        self.value = self.value + step
        return self.value
    end
end

counter = Counter(10)
say counter.add(3)
say counter.add(2)
```

**Expected output**

```text
13
15
```

## Exercise

Start at 0.

<details>
<summary>Show the answer</summary>

The counter prints `3` and then `5`.

</details>

[Supplier reconciliation project](../examples/supplier-reconciliation/)

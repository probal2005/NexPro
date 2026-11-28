# 58. Inheritance, abstract methods, and private members

[← Previous lesson](57-classes.md) · [Course index](README.md) · [Next lesson →](59-typed-exceptions.md)

## Definition and syntax

Declare a contract with `interface ShapeLike` and `method area`, then list it with `implements ShapeLike`. Extend an earlier class with `class Child extends Base`. Use `abstract method_name` to require an implementation. A child can override an inherited method.

## Use and limits

Base-class annotations accept subclass instances. Interface annotations accept instances of classes that explicitly implement the interface or inherit that implementation. The interface declares required public method names. Abstract classes cannot be instantiated until required methods are implemented. An underscore-prefixed member is private to methods of its declaring class on the current receiver.

## Runnable example

[Open the .pa example](examples/58-inheritance.pa). Run it with `nexpro run` or paste it into the Playground.

```nexpro
interface Measured
    method area
end

class Shape implements Measured
    abstract area
    function init(self, size)
        self.side = size
    end
end

class Square extends Shape
    function area(self)
        return self.side * self.side
    end
end

function measure(shape: Measured)
    return shape.area()
end

say measure(Square(4))
```

**Expected output**

```text
16
```

## Exercise

Change the side length to 5.

<details>
<summary>Show the answer</summary>

The area is `25`.

</details>

[Supplier reconciliation project](../examples/supplier-reconciliation/)

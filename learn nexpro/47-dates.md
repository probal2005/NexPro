# 47. ISO dates and day intervals

[← Previous lesson](46-decimals.md) · [Course index](README.md) · [Next lesson →](48-nested-conversion.md)

## Definition and syntax

Import `std/date` to parse `YYYY-MM-DD` dates, shift them with `add_days`, and compute signed intervals with `days_between`.

## Advantages and limits

Dates handle month boundaries and leap years. They represent calendar days. The project decides whether an end date is inclusive.

## Runnable example

[Open the example .pa source](examples/47-dates.pa)

Paste this into the [Playground](https://nexpro-playground.vercel.app/) or save it as a .pa file and use `nexpro run`.

```nexpro
import "std/date" as dates
start = dates.parse("2024-02-28")
finish = dates.add_days(start, 2)
say finish
say dates.days_between(start, finish)
say dates.days_between(finish, start)
```

**Expected output**

```text
2024-03-01
2
-2
```

## Exercise

Change the start date to 2023-02-28.

<details>
<summary>Show the answer</summary>

The finish becomes `2023-03-02`. The signed differences stay the same.

</details>

[See the feature in a complete project](../projects/subscription-proration/).

[← Previous lesson](46-decimals.md) · [Course index](README.md) · [Next lesson →](48-nested-conversion.md)

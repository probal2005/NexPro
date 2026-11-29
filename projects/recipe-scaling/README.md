<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Recipe Scaling & Grocery List

Scale ingredients and combine repeated names within the same unit. [Read the NexPro code](main.pa)

[Open the live form](https://nexpro-playground.vercel.app/projects/recipe-scaling/) · [Calculation rules](rules.pa) · [Validation tests](test_rules.pa)

## Run

From the repository root, run:

```sh
nexpro run projects/recipe-scaling/main.pa < projects/recipe-scaling/sample.json
nexpro run projects/recipe-scaling/test_rules.pa
```

Use integer thousandths of the stated unit. For example, `200000` with unit `g` means 200 grams. Names and units are trimmed and lowercased. Repeated ingredients combine before scaling and rounding half up.

## Sample input

```json
{"base_servings":4,"target_servings":6,"ingredients":[{"name":"Flour","unit":"g","quantity_milli":200000},{"name":" flour ","unit":"G","quantity_milli":50000},{"name":"Milk","unit":"ml","quantity_milli":120000}]}
```

## Expected output

```json
{
  "servings": 6,
  "grocery_list": [
    {
      "name": "flour",
      "unit": "g",
      "quantity_milli": 375000
    },
    {
      "name": "milk",
      "unit": "ml",
      "quantity_milli": 180000
    }
  ]
}
```

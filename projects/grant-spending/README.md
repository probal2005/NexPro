<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Grant Spending Monitor

Compare grant allocations with actual spending and flag overspending. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/grant-spending/) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/grant-spending/main.pa < projects/grant-spending/sample.json
nexpro run projects/grant-spending/test_rules.pa
```

Each category requires one allocation. Enter amounts in nonnegative whole cents. Negative balances indicate overspending.

## Sample input

```json
{"allocations":"category,cents\nTravel,30000\nEquipment,50000\n","expenses":"category,cents\nEquipment,52000\nTravel,10000\nTravel,5000\n"}
```

## Expected output

```json
{
  "categories": [
    {
      "category": "Equipment",
      "allocated_cents": 50000,
      "spent_cents": 52000,
      "remaining_cents": -2000
    },
    {
      "category": "Travel",
      "allocated_cents": 30000,
      "spent_cents": 15000,
      "remaining_cents": 15000
    }
  ],
  "remaining_cents": 13000,
  "over_budget_categories": 1
}
```

<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Food Donation Allocation

Allocate usable food lots based on expiry, receiving capacity and priority. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/food-donation/) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/food-donation/main.pa < projects/food-donation/sample.json
nexpro run projects/food-donation/test_rules.pa
```

Use YYYY-MM-DD dates and nonnegative whole units. Lots expiring before the planning date are excluded. Earliest expiry and lowest site priority number come first. Equal priorities break ties by ID.

## Sample input

```json
{"as_of":"2024-05-10","donations":"lot,expires,units\nA,2024-05-12,12\nB,2024-05-11,8\nC,2024-05-09,5\n","sites":"site,capacity,priority\nEast,6,2\nWest,10,1\n"}
```

## Expected output

```json
{
  "allocations": [
    {
      "lot": "B",
      "site": "West",
      "units": 8
    },
    {
      "lot": "A",
      "site": "West",
      "units": 2
    },
    {
      "lot": "A",
      "site": "East",
      "units": 6
    }
  ],
  "unallocated_units": 4,
  "expired_units": 5
}
```

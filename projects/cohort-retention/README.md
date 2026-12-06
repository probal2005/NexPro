<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Cohort Retention Report

Measure exact-week retention for signup cohorts and distinguish future weeks from inactivity. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/cohort-retention/) · [Rules](rules.pa) · [Sample data](sample.json) · [Tests](test_rules.pa)

Week numbers are consecutive periods on a shared timeline. A member counts once per activity week. An unobserved future period returns null. An observed period with zero activity returns zero. The horizon includes week zero. Rates are rounded to the nearest whole basis point, with ties rounded up. One hundred basis points equal one percentage point.

## Run locally

```sh
nexpro run projects/cohort-retention/main.pa < projects/cohort-retention/sample.json
nexpro run projects/cohort-retention/test_rules.pa
```

## Sample input

```json
{
  "observed_through": 12,
  "weeks": 2,
  "members": [
    {
      "id": "A",
      "joined": 10,
      "active": [
        10,
        11,
        11
      ]
    },
    {
      "id": "B",
      "joined": 10,
      "active": [
        12
      ]
    },
    {
      "id": "C",
      "joined": 11,
      "active": [
        11
      ]
    }
  ]
}
```

## Expected output

```json
{
  "cohort_count": 2,
  "members": 3,
  "retention": [
    {
      "joined": 10,
      "size": 2,
      "week": 0,
      "active": 1,
      "retention_bps": 5000
    },
    {
      "joined": 10,
      "size": 2,
      "week": 1,
      "active": 1,
      "retention_bps": 5000
    },
    {
      "joined": 10,
      "size": 2,
      "week": 2,
      "active": 1,
      "retention_bps": 5000
    },
    {
      "joined": 11,
      "size": 1,
      "week": 0,
      "active": 1,
      "retention_bps": 10000
    },
    {
      "joined": 11,
      "size": 1,
      "week": 1,
      "active": 0,
      "retention_bps": 0
    },
    {
      "joined": 11,
      "size": 1,
      "week": 2,
      "active": null,
      "retention_bps": null
    }
  ]
}
```

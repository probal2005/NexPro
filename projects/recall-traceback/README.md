<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Product Recall Traceback

Find shipments and stores affected by a recalled lot. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/recall-traceback/) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/recall-traceback/main.pa < projects/recall-traceback/sample.json
nexpro run projects/recall-traceback/test_rules.pa
```

The lot ID is matched exactly after trimming. Shipment, lot and store together identify a unique line. Unit counts must be positive.

## Sample input

```json
{"lot":"L7","shipments":"shipment,lot,store,units\nS1,L7,North,14\nS2,L8,West,4\nS3,L7,East,6\n"}
```

## Expected output

```json
{
  "lot": "L7",
  "shipments": [
    {
      "shipment": "S1",
      "store": "North",
      "units": 14
    },
    {
      "shipment": "S3",
      "store": "East",
      "units": 6
    }
  ],
  "stores": [
    "East",
    "North"
  ],
  "total_units": 20
}
```

<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Service Latency Percentiles

Compare latency percentiles and count service requests above a target. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/latency-percentiles/) · [Rules](rules.pa) · [Sample data](sample.json) · [Tests](test_rules.pa)

Percentiles use nearest rank: sort the samples and select the value at rank ceiling(p × count / 100), with ranks starting at one. Values equal to the target do not exceed it. An empty request list has null percentiles.

## Run locally

```sh
nexpro run projects/latency-percentiles/main.pa < projects/latency-percentiles/sample.json
nexpro run projects/latency-percentiles/test_rules.pa
```

## Sample input

```json
{
  "target_ms": 200,
  "requests": [
    {
      "endpoint": "/orders",
      "ms": 20
    },
    {
      "endpoint": "/orders",
      "ms": 200
    },
    {
      "endpoint": "/orders",
      "ms": 390
    },
    {
      "endpoint": "/status",
      "ms": 12
    }
  ]
}
```

## Expected output

```json
{
  "requests": 4,
  "above_target": 1,
  "overall": {
    "p50_ms": 20,
    "p95_ms": 390,
    "p99_ms": 390
  },
  "endpoints": [
    {
      "endpoint": "/orders",
      "samples": 3,
      "above_target": 1,
      "p50_ms": 200,
      "p95_ms": 390,
      "p99_ms": 390
    },
    {
      "endpoint": "/status",
      "samples": 1,
      "above_target": 0,
      "p50_ms": 12,
      "p95_ms": 12,
      "p99_ms": 12
    }
  ]
}
```

<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# API Quota Planner

Simulate a fixed-minute request quota and show when rejected requests can retry. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/api-quota-planner/) · [HTTP server](server.pa) · [Rules](rules.pa) · [Tests](test_rules.pa)

This simulation uses fixed 60-second windows, beginning at second zero. A 429 decision includes the seconds until the next window. The HTTP service returns the report as JSON and applies no rate limit to incoming traffic.

## Try it

Run from the repository root.

```sh
nexpro run projects/api-quota-planner/main.pa < projects/api-quota-planner/sample.json
nexpro run projects/api-quota-planner/test_rules.pa
```

## Run the HTTP API locally

```sh
nexpro run projects/api-quota-planner/server.pa --allow-network
```

In a second terminal, set `NEXPRO_DEMO_URL` to the loopback URL printed by the server.

```sh
curl "$NEXPRO_DEMO_URL/health"
curl --json @projects/api-quota-planner/sample.json "$NEXPRO_DEMO_URL/api/evaluate"
```

The evaluation endpoint returns HTTP 200 with the result or HTTP 422 with a validation message for an invalid input object. The server is a local example. Each evaluation starts with the submitted JSON, and the Playground form evaluates the same rules in the browser.

## Sample input

```json
{
  "limit": 2,
  "requests": [
    {
      "second": 58
    },
    {
      "second": 59
    },
    {
      "second": 59
    },
    {
      "second": 60
    }
  ]
}
```

## Expected output

```json
{
  "accepted": 3,
  "rejected": 1,
  "decisions": [
    {
      "second": 58,
      "status": 200,
      "remaining": 1,
      "retry_after": 0
    },
    {
      "second": 59,
      "status": 200,
      "remaining": 0,
      "retry_after": 0
    },
    {
      "second": 59,
      "status": 429,
      "remaining": 0,
      "retry_after": 1
    },
    {
      "second": 60,
      "status": 200,
      "remaining": 1,
      "retry_after": 0
    }
  ]
}
```

<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Parcel Tracking Timeline API

Build a parcel timeline while filtering duplicate scans and rejecting invalid transitions. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/parcel-tracking-api/) · [HTTP server](server.pa) · [Rules](rules.pa) · [Tests](test_rules.pa)

The parcel progresses from pending to received, in transit, and delivered. Keep events in arrival order. Repeated IDs and unexpected transitions appear separately from the accepted timeline.

## Try it

Run from the repository root.

```sh
nexpro run projects/parcel-tracking-api/main.pa < projects/parcel-tracking-api/sample.json
nexpro run projects/parcel-tracking-api/test_rules.pa
```

## Run the HTTP API locally

```sh
nexpro run projects/parcel-tracking-api/server.pa --allow-network
```

In a second terminal, set `NEXPRO_DEMO_URL` to the loopback URL printed by the server.

```sh
curl "$NEXPRO_DEMO_URL/health"
curl --json @projects/parcel-tracking-api/sample.json "$NEXPRO_DEMO_URL/api/evaluate"
```

The evaluation endpoint returns HTTP 200 with the result or HTTP 422 with a validation message for an invalid input object. The server is a local example. Each evaluation starts with the submitted JSON, and the Playground form evaluates the same rules in the browser.

## Sample input

```json
{
  "parcel": "P-901",
  "scans": [
    {
      "id": "s1",
      "event": "received"
    },
    {
      "id": "s2",
      "event": "in_transit"
    },
    {
      "id": "s2",
      "event": "in_transit"
    },
    {
      "id": "s3",
      "event": "delivered"
    }
  ]
}
```

## Expected output

```json
{
  "parcel": "P-901",
  "status": "delivered",
  "timeline": [
    {
      "id": "s1",
      "event": "received"
    },
    {
      "id": "s2",
      "event": "in_transit"
    },
    {
      "id": "s3",
      "event": "delivered"
    }
  ],
  "ignored": [
    {
      "id": "s2",
      "reason": "duplicate_scan"
    }
  ]
}
```

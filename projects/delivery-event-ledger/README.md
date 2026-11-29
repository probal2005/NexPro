<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Delivery Event Ledger API

Replay delivery events by ID and distinguish new events, retries, and conflicting reuse. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/delivery-event-ledger/) · [HTTP server](server.pa) · [Rules](rules.pa) · [Tests](test_rules.pa)

The first delivery for an ID determines its topic and reference within a batch. Identical repeats count as retries. Conflicts preserve the first delivery. The example processes a supplied history without receiving external events.

## Try it

Run from the repository root.

```sh
nexpro run projects/delivery-event-ledger/main.pa < projects/delivery-event-ledger/sample.json
nexpro run projects/delivery-event-ledger/test_rules.pa
```

## Run the HTTP API locally

```sh
nexpro run projects/delivery-event-ledger/server.pa --allow-network
```

In a second terminal, set `NEXPRO_DEMO_URL` to the loopback URL printed by the server.

```sh
curl "$NEXPRO_DEMO_URL/health"
curl --json @projects/delivery-event-ledger/sample.json "$NEXPRO_DEMO_URL/api/evaluate"
```

The evaluation endpoint returns HTTP 200 with the result or HTTP 422 with a validation message for an invalid input object. The server is a local example. Each evaluation starts with the submitted JSON, and the Playground form evaluates the same rules in the browser.

## Sample input

```json
{
  "events": [
    {
      "id": "D-1",
      "topic": "order.ready",
      "reference": "O-19"
    },
    {
      "id": "D-1",
      "topic": "order.ready",
      "reference": "O-19"
    },
    {
      "id": "D-1",
      "topic": "order.cancelled",
      "reference": "O-19"
    },
    {
      "id": "D-2",
      "topic": "order.sent",
      "reference": "O-19"
    }
  ]
}
```

## Expected output

```json
{
  "processed": 2,
  "retries": 1,
  "conflicts": 1,
  "decisions": [
    {
      "id": "D-1",
      "result": "processed"
    },
    {
      "id": "D-1",
      "result": "retry"
    },
    {
      "id": "D-1",
      "result": "conflict"
    },
    {
      "id": "D-2",
      "result": "processed"
    }
  ]
}
```

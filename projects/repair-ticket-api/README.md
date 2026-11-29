<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Repair Ticket Workflow API

Replay a repair ticket's state changes and flag actions that are out of order. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/repair-ticket-api/) · [HTTP server](server.pa) · [Rules](rules.pa) · [Tests](test_rules.pa)

The state starts open. Assign, repair, and close in order. Unassign returns an assigned ticket to open, and reopening a repaired ticket sends it back to assigned. A rejected step leaves the state intact.

## Try it

Run from the repository root.

```sh
nexpro run projects/repair-ticket-api/main.pa < projects/repair-ticket-api/sample.json
nexpro run projects/repair-ticket-api/test_rules.pa
```

## Run the HTTP API locally

```sh
nexpro run projects/repair-ticket-api/server.pa --allow-network
```

In a second terminal, set `NEXPRO_DEMO_URL` to the loopback URL printed by the server.

```sh
curl "$NEXPRO_DEMO_URL/health"
curl --json @projects/repair-ticket-api/sample.json "$NEXPRO_DEMO_URL/api/evaluate"
```

The evaluation endpoint returns HTTP 200 with the result or HTTP 422 with a validation message for an invalid input object. The server is a local example. Each evaluation starts with the submitted JSON, and the Playground form evaluates the same rules in the browser.

## Sample input

```json
{
  "ticket": "R-104",
  "actions": [
    "assign",
    "repair",
    "close",
    "reopen",
    "repair"
  ]
}
```

## Expected output

```json
{
  "ticket": "R-104",
  "status": "closed",
  "accepted": 3,
  "rejected": [
    {
      "step": 4,
      "action": "reopen",
      "status": "closed"
    },
    {
      "step": 5,
      "action": "repair",
      "status": "closed"
    }
  ]
}
```

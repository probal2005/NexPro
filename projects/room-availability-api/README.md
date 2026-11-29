<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Room Availability API

Find a room with enough seats and report conflicts for a proposed time slot. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/room-availability-api/) · [HTTP server](server.pa) · [Rules](rules.pa) · [Tests](test_rules.pa)

Times are expressed as minutes from midnight in one day. A booking ending at the requested start time does not overlap. The result shows only rooms large enough for the requested number of seats.

## Try it

Run from the repository root.

```sh
nexpro run projects/room-availability-api/main.pa < projects/room-availability-api/sample.json
nexpro run projects/room-availability-api/test_rules.pa
```

## Run the HTTP API locally

```sh
nexpro run projects/room-availability-api/server.pa --allow-network
```

In a second terminal, set `NEXPRO_DEMO_URL` to the loopback URL printed by the server.

```sh
curl "$NEXPRO_DEMO_URL/health"
curl --json @projects/room-availability-api/sample.json "$NEXPRO_DEMO_URL/api/evaluate"
```

The evaluation endpoint returns HTTP 200 with the result or HTTP 422 with a validation message for an invalid input object. The server is a local example. Each evaluation starts with the submitted JSON, and the Playground form evaluates the same rules in the browser.

## Sample input

```json
{
  "seats": 8,
  "start": 600,
  "end": 660,
  "rooms": [
    {
      "room": "Maple",
      "seats": 8
    },
    {
      "room": "Cedar",
      "seats": 12
    }
  ],
  "bookings": [
    {
      "room": "Maple",
      "start": 570,
      "end": 610
    },
    {
      "room": "Cedar",
      "start": 660,
      "end": 720
    }
  ]
}
```

## Expected output

```json
{
  "available": [
    {
      "room": "Cedar",
      "seats": 12
    }
  ],
  "conflicts": [
    {
      "room": "Maple",
      "overlap_start": 600,
      "overlap_end": 610
    }
  ]
}
```

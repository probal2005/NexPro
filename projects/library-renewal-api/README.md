<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Library Loan Renewal API

Check a library renewal against overdue days, holds, and the renewal limit. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/library-renewal-api/) · [HTTP server](server.pa) · [Rules](rules.pa) · [Tests](test_rules.pa)

Eligible loans get 14 days added to the original due date. A loan can be renewed twice. An overdue loan or a loan with active holds keeps its current due date.

## Try it

Run from the repository root.

```sh
nexpro run projects/library-renewal-api/main.pa < projects/library-renewal-api/sample.json
nexpro run projects/library-renewal-api/test_rules.pa
```

## Run the HTTP API locally

```sh
nexpro run projects/library-renewal-api/server.pa --allow-network
```

In a second terminal, set `NEXPRO_DEMO_URL` to the loopback URL printed by the server.

```sh
curl "$NEXPRO_DEMO_URL/health"
curl --json @projects/library-renewal-api/sample.json "$NEXPRO_DEMO_URL/api/evaluate"
```

The evaluation endpoint returns HTTP 200 with the result or HTTP 422 with a validation message for an invalid input object. The server is a local example. Each evaluation starts with the submitted JSON, and the Playground form evaluates the same rules in the browser.

## Sample input

```json
{
  "loan": "L-12",
  "due": "2026-12-08",
  "as_of": "2026-11-30",
  "renewals": 1,
  "holds": 0
}
```

## Expected output

```json
{
  "loan": "L-12",
  "eligible": true,
  "due": "2026-12-22",
  "renewals": 2,
  "reasons": []
}
```

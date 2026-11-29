<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Community Event Signup Preview

Validate a session time and group size against available seats. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/community-signup/) · [Sample web report](https://nexpro-playground.vercel.app/projects/community-signup/preview.html) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/community-signup/main.pa < projects/community-signup/sample.json
nexpro run projects/community-signup/test_rules.pa
```

This browser demo previews a request. It does not reserve seats or send personal data. When a group exceeds capacity, the result preserves the original seat count.

## Sample input

```json
{"session":"Reading circle","time":"10:00","party_size":3,"sessions":[{"name":"Reading circle","time":"10:00","seats":8}]}
```

## Expected output

```json
{
  "session": "Reading circle",
  "time": "10:00",
  "requested": 3,
  "fits": true,
  "remaining_seats": 5
}
```

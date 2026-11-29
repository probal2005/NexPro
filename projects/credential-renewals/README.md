<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Credential Renewals

Sort expired and upcoming credentials and flag duplicate IDs. [Read the NexPro code](main.pa).

[Open the live form](https://nexpro-playground.vercel.app/projects/credential-renewals/).

## How it works

Expiry today enters the renewal queue. The configured renewal window is inclusive.

**NexPro 6.0 features** — ISO calendar dates, table duplicate detection, typed collections, and filtering.

## Run locally

Run `nexpro run projects/credential-renewals/main.pa` and provide the sample below as one line of JSON on standard input.
Use `nexpro compile projects/credential-renewals/main.pa -o report.py` to generate standalone Python.

## Sample input

```json
{
  "as_of": "2024-02-28",
  "window": 5,
  "credentials": [
    {
      "id": "A",
      "owner": "Ava",
      "expires": "2024-02-27"
    },
    {
      "id": "B",
      "owner": "Bo",
      "expires": "2024-03-02"
    },
    {
      "id": "C",
      "owner": "Cam",
      "expires": "2024-03-15"
    },
    {
      "id": "D",
      "owner": "Dev",
      "expires": "2024-03-03"
    },
    {
      "id": "D",
      "owner": "Drew",
      "expires": "2024-03-06"
    }
  ]
}
```

## Expected output

```json
{
  "expired": [
    {
      "id": "A",
      "owner": "Ava",
      "days_remaining": -1,
      "status": "expired"
    }
  ],
  "renew": [
    {
      "id": "B",
      "owner": "Bo",
      "days_remaining": 3,
      "status": "renew"
    }
  ],
  "current_count": 1,
  "issues": [
    {
      "id": "D",
      "message": "Credential ID is duplicated."
    },
    {
      "id": "D",
      "message": "Credential ID is duplicated."
    }
  ]
}
```

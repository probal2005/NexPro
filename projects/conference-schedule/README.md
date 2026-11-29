<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Conference Schedule Builder

Build a track agenda and flag overlapping talks by the same speaker. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/conference-schedule/) · [Sample web report](https://nexpro-playground.vercel.app/projects/conference-schedule/preview.html) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/conference-schedule/main.pa < projects/conference-schedule/sample.json
nexpro run projects/conference-schedule/test_rules.pa
```

Enter 24-hour times for a single conference day. Two talks conflict when their times overlap and their speaker names match, ignoring case.

## Sample input

```json
{"sessions":[{"title":"Welcome","speaker":"Ada","track":"Main","start":"09:00","finish":"09:30"},{"title":"Data Clinic","speaker":"Ada","track":"Workshop","start":"09:15","finish":"10:00"}]}
```

## Expected output

```json
{
  "agenda": [
    {
      "track": "Main",
      "start": "09:00",
      "finish": "09:30",
      "title": "Welcome",
      "speaker": "Ada"
    },
    {
      "track": "Workshop",
      "start": "09:15",
      "finish": "10:00",
      "title": "Data Clinic",
      "speaker": "Ada"
    }
  ],
  "speaker_conflicts": [
    {
      "speaker": "Ada",
      "first": "Welcome",
      "second": "Data Clinic"
    }
  ]
}
```

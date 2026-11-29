<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Bilingual Public Notice Board

Show a public notice with English and Bengali dates and exact numbers. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/bilingual-notices/) · [Sample web report](https://nexpro-playground.vercel.app/projects/bilingual-notices/preview.html) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/bilingual-notices/main.pa < projects/bilingual-notices/sample.json
nexpro run projects/bilingual-notices/test_rules.pa
```

Provide the English and Bengali text. NexPro formats one underlying date and place count for both locales.

## Sample input

```json
{"date":"2024-02-29","places":12500,"english":"Community reading day","bengali":"সবার জন্য পাঠের দিন"}
```

## Expected output

```json
{
  "notices": [
    {
      "language": "en-US",
      "date": "February 29, 2024",
      "places": "12,500",
      "notice": "Community reading day"
    },
    {
      "language": "bn-BD",
      "date": "২৯ ফেব্রুয়ারি ২০২৪",
      "places": "১২,৫০০",
      "notice": "সবার জন্য পাঠের দিন"
    }
  ]
}
```

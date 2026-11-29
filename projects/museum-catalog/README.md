<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Museum Exhibit Catalog

Organize exhibit details and source links into browsable categories. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/museum-catalog/) · [Sample web report](https://nexpro-playground.vercel.app/projects/museum-catalog/preview.html) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/museum-catalog/main.pa < projects/museum-catalog/sample.json
nexpro run projects/museum-catalog/test_rules.pa
```

Use HTTP(S) source links. The generated catalog has category navigation and expandable object details; sample records illustrate catalog structure.

## Sample input

```json
{"exhibits":[{"category":"Instruments","title":"Astrolabe","summary":"An instrument for observing the sky.","source":"https://www.metmuseum.org/"},{"category":"Textiles","title":"Woven sampler","summary":"A sample of a repeating geometric weave.","source":"https://www.si.edu/"}]}
```

## Expected output

```json
{
  "exhibits": [
    {
      "category": "Instruments",
      "title": "Astrolabe",
      "summary": "An instrument for observing the sky.",
      "source": "https://www.metmuseum.org/"
    },
    {
      "category": "Textiles",
      "title": "Woven sampler",
      "summary": "A sample of a repeating geometric weave.",
      "source": "https://www.si.edu/"
    }
  ]
}
```

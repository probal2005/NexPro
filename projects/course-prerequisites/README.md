<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Course Prerequisite Explorer

Find available courses, missing prerequisites and dependency cycles. [Read the NexPro code](main.pa)

[Live form](https://nexpro-playground.vercel.app/projects/course-prerequisites/) · [Sample web report](https://nexpro-playground.vercel.app/projects/course-prerequisites/preview.html) · [Rules](rules.pa) · [Validation tests](test_rules.pa)

## Run locally

```sh
nexpro run projects/course-prerequisites/main.pa < projects/course-prerequisites/sample.json
nexpro run projects/course-prerequisites/test_rules.pa
```

The report lists uncompleted courses. A cycle dependency means that the course is in a cycle or depends on one. A completed course satisfies a prerequisite.

## Sample input

```json
{"completed":["Intro"],"courses":[{"id":"Intro","requires":[]},{"id":"Data","requires":["Intro"]},{"id":"Capstone","requires":["Data"]},{"id":"Loop A","requires":["Loop B"]},{"id":"Loop B","requires":["Loop A"]}]}
```

## Expected output

```json
{
  "courses": [
    {
      "course": "Capstone",
      "status": "blocked",
      "missing": [
        "Data"
      ]
    },
    {
      "course": "Data",
      "status": "available",
      "missing": []
    },
    {
      "course": "Loop A",
      "status": "cycle_dependency",
      "missing": []
    },
    {
      "course": "Loop B",
      "status": "cycle_dependency",
      "missing": []
    }
  ]
}
```

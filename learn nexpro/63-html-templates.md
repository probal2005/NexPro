# 63. Reusable HTML templates

[Course index](README.md)

## Definition and syntax

Compile trusted HTML with `std/template.compile`. Render it with a dictionary of values. Field names such as `item.name` look up nested dictionaries.

## Use and limits

Substitution escapes HTML. Use fields in text or quoted ordinary attribute values. Keep script, CSS, and URL logic in the application and validate any dynamic URLs separately.

## Runnable example

[Open the example .pa file](examples/63-html-templates.pa).

```nexpro
import "std/template" as template
card = template.compile("<p>{{ item.name }}</p>")
say template.render(card, {"item": {"name": "<demo>"}})
say template.render(card, {"item": {"name": "Rice"}})
```

**Expected output**

```text
<p>&lt;demo&gt;</p>
<p>Rice</p>
```

## Exercise

Remove the name field from the first record.

<details>
<summary>Show the answer</summary>

The template raises `template_field` for the missing value.

</details>

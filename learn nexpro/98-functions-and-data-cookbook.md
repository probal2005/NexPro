# 98. Functions and data transformations

Callbacks let you pass behavior to collection helpers. Use default and variadic parameters for flexible arity, a lambda for a concise expression, and a generator to produce values on demand. Collections can be shared between names.

The Report example calls a function for each JSON object before producing a semantic table. The Image Link Extractor uses an HTML parser. Use `std/text.count`, `std/json.pretty`, `std/regex`, and the date/time modules where appropriate.

**Quiz.** Compare passing a scalar and passing a list into a function. Refactor the report mapping as a lambda and try a name containing `<` and `&`.

[Report](../examples/server-apps/report.pa) · [Extractor](../examples/server-apps/extract-links.pa)

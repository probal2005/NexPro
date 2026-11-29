# Generate CSS with NexPro

Import `std/css` to build a standalone stylesheet from `.pa` source. The
interpreter, compiled Python and Playground emit the same CSS. Use
`std/html.document` with a `styles` option to link the generated file.
The browser applies the cascade and performs layout.

```text
import "std/css" as css

sheet = css.stylesheet([
    css.rule(":root", {"--accent": "#135f53"}),
    css.rule(".card", {"color": "var(--accent)", "padding": "1rem"}, [
        css.rule("& > h2", {"margin-block-start": 0})
    ]),
    css.media("(min-width: 40rem)", [
        css.rule(".card", {"padding": "2rem"})
    ])
])
say sheet
```

| API | Result |
| --- | --- |
| `rule(selector, properties, nested?)` | Creates a style rule. The property dictionary preserves declaration order. A nested selector starts with `&`. |
| `stylesheet(rules)` | Serializes the rules to CSS text in the given order. |
| `media(query, rules)` | Applies rules when the media query matches. Use this for breakpoints and reduced motion. |
| `supports(condition, rules)` | Applies rules when the browser supports a declaration or other CSS condition. |
| `frame(position, properties)` | Defines a keyframe at `from`, `to`, or a percentage from 0 to 100. |
| `keyframes(name, frames)` | Combines frames under an animation name. Reference it from the `animation` property. |

Use property names such as `display`, `border-inline-start` or `--surface`.
Pass a number for unitless CSS and a string for values such as `1rem`,
`repeat(2, minmax(0, 1fr))` and `clamp(1rem, 4vw, 3rem)`. A single
dictionary entry represents one declaration. For repeated property fallbacks,
use successive rules with the same selector to preserve cascade order.

The builder checks property names, balanced quotes and brackets, and rule
boundaries. The browser validates selectors and interprets property values.
Use trusted stylesheet definitions. The component API accepts ordinary
selectors, combinators, functions and conditions with balanced delimiters.
Raw braces, comments, escapes and declaration separators are outside that
API. Add comments in the `.pa` source using `#`.

## Run or compile the course examples

Run from the repository root.

```sh
mkdir css-demo
cp web/favicon.png css-demo/icon.png
nexpro check --types examples/css-course/site.pa
nexpro run examples/css-course/site.pa --io-root css-demo
python -m http.server 8000 --bind 127.0.0.1 -d css-demo
```

Open `http://127.0.0.1:8000/`. The generator writes fourteen HTML pages,
`course.css` and the existing browser runtime for the form demos. Run
`nexpro compile examples/css-course/site.pa -o css-site.py` and
`python css-site.py --io-root css-demo` to generate the same files from
standalone Python.

See the [project guide](../examples/css-course/README.md) and the
[course index](../learn%20nexpro/README.md).

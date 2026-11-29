# NexPro web platform

NexPro 11.0 can generate complete HTML documents and make interactive pages
from `.pa` source. Use the local interpreter or compiled Python to run a web
server. Static output can be hosted on any web server.

Use [std/css](css.md) to generate stylesheets from NexPro.

## Documents, elements, and attributes

Import `std/html`. Use `element(tag, attributes, children)` to build an
`html_node`. Pass `null` for attributes or children that are absent. A
child may be a node, text, a number, or a list of children. Ordinary text
and attribute values are escaped. Void elements such as `input` and `col`
accept no children.

`fragment(children)` groups nodes without adding a wrapper. `render(value)`
returns escaped HTML or serializes the node. `document(title, body, options)`
adds the doctype, UTF-8 charset, mobile viewport, rendered body, and a head
with the requested metadata.

| Document option | Meaning |
| --- | --- |
| `lang` | Language tag, with `en` as the default |
| `description` | Text for the page description |
| `canonical` | Preferred URL for this page |
| `favicon` | Tab icon URL |
| `styles` | List of stylesheet URLs |
| `runtime` | Same-origin URL serving `std/dom.runtime()` |

Common global attributes include `id`, `class`, `title`, `lang`, `dir`,
`hidden`, `tabindex`, `role`, and `translate`. Element-specific attributes
include `href` on links, `scope` on headers, and `for` on labels. `aria-*`
and `data-*` attributes are supported. Boolean attributes use actual
NexPro booleans. URL attributes accept relative paths and HTTP(S) targets.
Event bindings use `std/dom.on`. Inline event attributes and raw HTML strings
are outside the structured builder's API.

Use `escape` and `unescape` for entity text. `encode_component` encodes a
single URL component. `asset(part, ...)` constructs a portable relative
path from simple file or directory names. Put CSS in a stylesheet, then
size layouts and media using CSS. These features use the browser's native
HTML semantics and accessibility tree.

## Tables, lists, and formatting

`table(caption, headers, rows)` builds a table with a header row and
`scope="col"` attributes. For column groups or row headers, build `caption`,
`colgroup`, `col`, `thead`, `tbody`, `tr`, `th` and `td` directly.
Ordinary lists use `ol` or `ul` with `li`. A description list uses `dl`
with `dt` and `dd`.

| Meaning | Element |
| --- | --- |
| Alternate voice, attention, emphasis, and importance | `i`, `b`, `em`, `strong` |
| Side notes and highlights | `small`, `mark` |
| Document changes | `ins`, `del` |
| Subscripts and superscripts | `sub`, `sup` |
| Code, keyboard input, and program output | `code`, `kbd`, `samp`, `pre` |

## Forms and server validation

Build a `form` with `input`, `label`, `button`, `select`, `option`,
`textarea`, `fieldset`, `legend`, and `datalist` as needed. For scalar
form values, use `std/forms.validate(data, schema)`. The result contains
`ok`, typed `values`, and an `errors` dictionary keyed by field name.

Rules support `string`, `integer`, `boolean`, `email`, and `url`. Use `required`,
integer `min` and `max`, and `choices`. For text, bounds apply to character
count after trimming. For integers, bounds apply to the numeric value.
An unchecked or omitted optional field can be absent from the value map.
The validation function does not persist data.

The browser can display errors by placing `data-nx-error-for` on an
element inside the form and linking that field to it with
`aria-describedby`. The bridge updates the error and sets `aria-invalid`.
Use an `aria-live` result after the form for status.

## DOM and Web APIs

`std/dom.on(event, actions)` creates a dictionary of attributes to merge
into a node's attributes. Supported events are `click`, `input`, `change`,
`submit`, `play`, `pause`, `timeupdate`, `ended`, and `loadedmetadata`.
Actions select nodes by a simple ID selector such as `#result`.

- `action("text", "#result", "Ready")` writes plain text.
- `action("copy_value", "#preview", "#name")` copies a form value as text.
- `action("toggle_hidden", "#details")` toggles the hidden state.
- `request_json("/api/catalog", "#result", "GET", "message")` renders a
  scalar JSON property. POST sends named values from the associated form.
  Endpoints are same-origin and redirects are rejected. A server may return
  field errors as `{"errors": {"field": "Message"}}`.

Serve the bridge returned by `runtime()` with
`std/http.asset(script, "javascript")` or save it as a static file. The
document has to load the bridge through its `runtime` option. The compiled
Python version embeds the bridge and needs no adjacent JavaScript source.

## Media, iframes, and host files

`std/media.element("audio", sources, attributes, tracks)` builds an audio
player. Use `"video"` for video. Build typed `source` and `track` nodes
with `std/html.element`. Native browser media controls are enabled by
default. Bind `play`, `pause`, and `seek` actions to controls and
`media_status` to update a text element with playing state and time.
Supported file formats depend on the browser.

`std/http.media(path)` serves local WAV, MP3, Ogg, MP4, or WebM files with
a MIME type and single byte-range support for seeking. It uses `--io-root`
and limits each asset to eight MiB. `std/http.asset` also serves text CSS,
SVG, and VTT. An `iframe` requires a title and receives an empty sandbox,
which is suitable for resource previews. The local HTTP server requires
`--allow-network` and listens on loopback.

See the [web examples](../examples/web-platform/README.md) and
[Learn NexPro](../learn%20nexpro/README.md).

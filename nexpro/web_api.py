"""HTML documents and a declarative browser API for NexPro programs."""

import json
import math
import re
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote, urlsplit

from nexpro.standard import _CodedError

_BROWSER_FILE = Path(__file__).with_name("browser-runtime.js")
_BROWSER_SOURCE = None
_TAGS = frozenset("""
a abbr address article aside audio b blockquote br button caption cite code col colgroup
data datalist dd del details dfn div dl dt em fieldset figcaption figure footer form
h1 h2 h3 h4 h5 h6 header hr i iframe img input ins kbd label legend li main mark nav
ol optgroup option output p picture pre progress q samp section select small source span
strong sub summary sup table tbody td textarea tfoot th thead time tr track u ul var video wbr
""".split())
_VOID = frozenset("br col hr img input source track wbr".split())
_URL_ATTRS = frozenset("href src action poster cite".split())
_GLOBAL_ATTRS = frozenset("id class title lang dir hidden tabindex role translate".split())
_BOOLEAN_ATTRS = frozenset("hidden controls muted loop autoplay playsinline default required checked disabled readonly multiple selected reversed open".split())
_ELEMENT_ATTRS = {
    "a": "href target rel download", "img": "src alt width height loading",
    "audio": "src controls loop muted autoplay preload", "video": "src poster controls loop muted autoplay preload width height playsinline",
    "source": "src type media", "track": "src kind srclang label default",
    "iframe": "src title width height loading referrerpolicy sandbox",
    "form": "action method autocomplete enctype", "input": "name type value placeholder min max step pattern minlength maxlength size autocomplete list multiple checked required disabled readonly accept",
    "textarea": "name placeholder rows cols minlength maxlength required disabled readonly",
    "select": "name multiple required disabled size", "option": "value label selected disabled", "optgroup": "label disabled",
    "button": "type name value disabled", "label": "for", "fieldset": "disabled name",
    "output": "for name", "progress": "value max", "details": "open",
    "td": "colspan rowspan headers", "th": "colspan rowspan headers scope abbr",
    "col": "span", "colgroup": "span", "ol": "start reversed type", "li": "value",
    "time": "datetime", "ins": "cite datetime", "del": "cite datetime", "q": "cite", "blockquote": "cite", "data": "value",
}
_RELATIVE = re.compile(r"^[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*$")
_ID_SELECTOR = re.compile(r"^#[A-Za-z_][A-Za-z0-9_-]*$")


def _web_url(value, local_only=False):
    if (not isinstance(value, str) or not value or value != value.strip()
            or "\\" in value or any(char.isspace() or ord(char) < 32 for char in value)):
        raise _CodedError("invalid_url", "Use a URL without whitespace or backslashes.")
    try:
        parts = urlsplit(value)
    except ValueError as error:
        raise _CodedError("invalid_url", "Malformed URL.") from error
    if parts.scheme in ("http", "https") and not local_only and parts.hostname and parts.username is None:
        return value
    if parts.scheme or parts.netloc or value.startswith("//"):
        raise _CodedError("invalid_url", "Use a relative URL or an allowed HTTP(S) URL.")
    return value


def _attribute_allowed(tag, name):
    return (name in _GLOBAL_ATTRS or name in _ELEMENT_ATTRS.get(tag, "").split()
            or re.fullmatch(r"(?:aria|data)-[a-z0-9][a-z0-9_-]*", name))


def _attribute_markup(tag, attributes):
    if attributes is None:
        attributes = {}
    if not isinstance(attributes, dict):
        raise TypeError("Attributes must be a dictionary.")
    parts = []
    for name, value in attributes.items():
        if not isinstance(name, str) or not _attribute_allowed(tag, name):
            raise _CodedError("invalid_attribute", f"Attribute '{name}' is unavailable for '{tag}'.")
        if value is None or (value is False and name in _BOOLEAN_ATTRS):
            continue
        if name in _BOOLEAN_ATTRS:
            if value is not True:
                raise TypeError(f"Attribute '{name}' accepts a boolean.")
            parts.append(f" {name}")
            continue
        if name in _URL_ATTRS:
            value = _web_url(value)
        if type(value) not in (str, int, float, bool):
            raise TypeError(f"Attribute '{name}' requires a scalar value.")
        text = str(value).lower() if type(value) is bool else str(value)
        parts.append(f' {name}="{escape(text, quote=True)}"')
    return "".join(parts)


class _HtmlNode:
    _nexpro_type = "html_node"

    def __init__(self, markup):
        self.markup = markup


def _html_content(value):
    if isinstance(value, _HtmlNode):
        return value.markup
    if isinstance(value, (list, tuple)):
        return "".join(map(_html_content, value))
    if value is None:
        return ""
    if type(value) in (str, int, float, bool):
        return escape(str(value), quote=True)
    raise TypeError("HTML children must be nodes, scalar text, or lists of children.")


def _html_element(tag, attributes=None, children=None):
    if not isinstance(tag, str) or tag not in _TAGS:
        raise _CodedError("invalid_element", f"Unsupported HTML element '{tag}'.")
    if attributes is not None and not isinstance(attributes, dict):
        raise TypeError("Attributes must be a dictionary.")
    if tag == "iframe":
        attributes = dict(attributes or {})
        if attributes.get("sandbox", "") != "":
            raise _CodedError("invalid_attribute", "Frames use an empty sandbox by default.")
        attributes["sandbox"] = ""
        attributes.setdefault("referrerpolicy", "no-referrer")
        if not attributes.get("title"):
            raise ValueError("An iframe requires a descriptive title.")
    if tag == "a" and attributes and attributes.get("target") == "_blank":
        attributes = dict(attributes)
        attributes["rel"] = "noopener noreferrer"
    opening = f"<{tag}{_attribute_markup(tag, attributes)}>"
    if tag in _VOID:
        if children is not None:
            raise ValueError(f"Empty element '{tag}' cannot have children.")
        return _HtmlNode(opening)
    return _HtmlNode(f"{opening}{_html_content(children)}</{tag}>")


def _html_fragment(children):
    return _HtmlNode(_html_content(children))


def _html_page(title, body, options=None):
    options = {} if options is None else options
    if not isinstance(title, str) or not isinstance(options, dict):
        raise TypeError("A document needs a text title and a dictionary of options.")
    allowed = {"lang", "description", "canonical", "favicon", "styles", "runtime"}
    if options.keys() - allowed:
        raise ValueError("Unknown document option.")
    lang = options.get("lang", "en")
    if not isinstance(lang, str) or not re.fullmatch(r"[A-Za-z0-9-]{1,35}", lang):
        raise ValueError("Use a language tag such as en or bn.")
    head = ['<meta charset="utf-8">', '<meta name="viewport" content="width=device-width,initial-scale=1">',
            f"<title>{escape(title)}</title>"]
    if "description" in options:
        description = options["description"]
        if not isinstance(description, str):
            raise TypeError("The page description must be text.")
        head.append(f'<meta name="description" content="{escape(description, quote=True)}">')
    for key, rel in (("canonical", "canonical"), ("favicon", "icon")):
        if key in options:
            head.append(f'<link rel="{rel}" href="{escape(_web_url(options[key]), quote=True)}">')
    styles = options.get("styles", [])
    if not isinstance(styles, list):
        raise TypeError("Stylesheets must be a list of URLs.")
    for url in styles:
        head.append(f'<link rel="stylesheet" href="{escape(_web_url(url), quote=True)}">')
    if "runtime" in options:
        head.append(f'<script defer src="{escape(_web_url(options["runtime"], local_only=True), quote=True)}"></script>')
    return f'<!doctype html>\n<html lang="{lang}"><head>{"".join(head)}</head><body>{_html_content(body)}</body></html>'


def _html_table(caption, headers, rows):
    if not isinstance(headers, list) or not isinstance(rows, list):
        raise TypeError("Table headers and rows must be lists.")
    if not headers or any(not isinstance(row, list) or len(row) != len(headers) for row in rows):
        raise ValueError("Every row must have one cell per header.")
    return _html_element("table", None, [
        _html_element("caption", None, caption),
        _html_element("thead", None, _html_element("tr", None, [
            _html_element("th", {"scope": "col"}, heading) for heading in headers
        ])),
        _html_element("tbody", None, [
            _html_element("tr", None, [_html_element("td", None, cell) for cell in row]) for row in rows
        ]),
    ])


def _web_escape(text):
    if not isinstance(text, str):
        raise TypeError("Expected text to escape.")
    return escape(text, quote=True)


def _web_unescape(text):
    if not isinstance(text, str):
        raise TypeError("Expected text to decode.")
    return unescape(text)


def _web_asset(*parts):
    if not parts or any(not isinstance(part, str) or not _RELATIVE.fullmatch(part) for part in parts):
        raise ValueError("Use relative asset path segments containing letters, numbers, dots, hyphens, or underscores.")
    return "/".join(parts)


def _forms_validate(data, schema):
    if not isinstance(data, dict) or not isinstance(schema, dict):
        raise TypeError("Form data and schema must be dictionaries.")
    values, errors = {}, {}
    for name, spec in schema.items():
        if not isinstance(name, str) or not isinstance(spec, dict):
            raise TypeError("Each form field needs a name and a rule dictionary.")
        kind = spec.get("type", "string")
        if (kind not in ("string", "integer", "boolean", "email", "url")
                or spec.keys() - {"type", "required", "min", "max", "choices"}
                or type(spec.get("required", False)) is not bool
                or any(type(spec[key]) is not int for key in ("min", "max") if key in spec)
                or ("choices" in spec and not isinstance(spec["choices"], list))):
            raise ValueError(f"Invalid form rule for '{name}'.")
        raw = data.get(name)
        if raw is None or raw == "":
            if spec.get("required"):
                errors[name] = "This field is required."
            continue
        if kind == "boolean" and type(raw) is bool:
            value = raw
        elif kind == "boolean" and isinstance(raw, str) and raw in ("on", "true", "false", "1", "0"):
            value = raw in ("on", "true", "1")
        elif kind == "integer" and (type(raw) is int or isinstance(raw, str) and re.fullmatch(r"[+-]?[0-9]{1,16}", raw)):
            value = int(raw)
            if not -(2**53 - 1) <= value <= 2**53 - 1:
                errors[name] = "Enter a whole number within the supported range."
                continue
        elif kind in ("string", "email", "url") and isinstance(raw, str):
            value = raw.strip()
            if not value and spec.get("required"):
                errors[name] = "This field is required."
                continue
            if kind == "email" and not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
                errors[name] = "Enter an email address."
                continue
            if kind == "url":
                try:
                    parts = urlsplit(_web_url(value))
                    if parts.scheme not in ("http", "https") or not parts.hostname:
                        raise ValueError("Expected an absolute HTTP(S) URL.")
                    parts.port
                except ValueError:
                    errors[name] = "Enter a valid HTTP or HTTPS URL."
                    continue
        else:
            errors[name] = f"Enter a valid {kind}."
            continue
        measured = len(value) if isinstance(value, str) else value
        if "min" in spec and measured < spec["min"]:
            errors[name] = f"Minimum allowed value or length is {spec['min']}."
        elif "max" in spec and measured > spec["max"]:
            errors[name] = f"Maximum allowed value or length is {spec['max']}."
        elif "choices" in spec and not any(type(value) is type(choice) and value == choice for choice in spec["choices"]):
            errors[name] = "Choose an available option."
        else:
            values[name] = value
    return {"ok": not errors, "values": values, "errors": errors}


def _dom_selector(selector):
    if not isinstance(selector, str) or not _ID_SELECTOR.fullmatch(selector):
        raise ValueError("Use a simple ID selector such as #message.")
    return selector


def _dom_action(operation, target, value=None):
    if operation not in ("text", "copy_value", "toggle_hidden", "play", "pause", "seek", "media_status"):
        raise ValueError("Unknown DOM action.")
    _dom_selector(target)
    if operation in ("copy_value", "media_status"):
        _dom_selector(value)
    if operation == "text" and not isinstance(value, str):
        raise TypeError("A text action needs a string.")
    if operation == "seek" and (type(value) not in (int, float) or not 0 <= value <= 86_400):
        raise ValueError("Seek time must be between zero and 86400 seconds.")
    return {"op": operation, "target": target, "value": value}


def _dom_request(url, target, method="GET", field="message"):
    _web_url(url, local_only=True)
    _dom_selector(target)
    if method not in ("GET", "POST") or not isinstance(field, str) or not _RELATIVE.fullmatch(field):
        raise ValueError("Use GET or POST and a valid JSON field name.")
    return {"op": "json", "url": url, "target": target, "method": method, "field": field}


_DOM_EVENTS = frozenset("click input change submit play pause timeupdate ended loadedmetadata".split())


def _dom_on(event, actions):
    if not isinstance(event, str) or event not in _DOM_EVENTS or not isinstance(actions, list):
        raise ValueError("Choose a supported event and a list of actions.")
    if len(actions) > 16 or any(not isinstance(action, dict) for action in actions):
        raise ValueError("Use at most sixteen action dictionaries for an event.")
    return {f"data-nx-{event}": json.dumps(actions, ensure_ascii=False, allow_nan=False, separators=(",", ":"))}


def _dom_runtime():
    return _BROWSER_FILE.read_text(encoding="utf-8") if _BROWSER_SOURCE is None else _BROWSER_SOURCE


def _media_element(kind, sources, attributes=None, tracks=None):
    if kind not in ("audio", "video") or not isinstance(sources, list):
        raise TypeError("Use audio or video and a list of source nodes.")
    tracks = [] if tracks is None else tracks
    if not isinstance(tracks, list):
        raise TypeError("Media tracks must be a list.")
    attributes = dict(attributes or {})
    attributes.setdefault("controls", True)
    attributes.setdefault("preload", "metadata")
    return _html_element(kind, attributes, [*sources, *tracks])


WEB_MODULES = {
    "std/html": {
        "element": _html_element, "fragment": _html_fragment, "render": _html_content, "document": _html_page,
        "table": _html_table, "escape": _web_escape, "unescape": _web_unescape, "asset": _web_asset,
        "encode_component": lambda text: quote(text, safe=""),
    },
    "std/forms": {"validate": _forms_validate},
    "std/dom": {"on": _dom_on, "action": _dom_action, "request_json": _dom_request, "runtime": _dom_runtime},
    "std/media": {"element": _media_element},
}


# Stylesheets

_CSS_PROPERTY = re.compile(r"(?:--[A-Za-z_][A-Za-z0-9_-]*|-?[a-z][a-z0-9-]*)\Z")
_CSS_IDENTIFIER = re.compile(r"-?[A-Za-z_][A-Za-z0-9_-]*\Z")


class _CssRule:
    _nexpro_type = "css_rule"

    def __init__(self, heading, declarations=(), children=()):
        self.heading = heading
        self.declarations = declarations
        self.children = children

    def render(self, depth=0):
        indent = "  " * depth
        declarations = [f"{indent}  {name}: {value};" for name, value in self.declarations]
        children = [child.render(depth + 1) for child in self.children]
        return "\n".join([f"{indent}{self.heading} {{", *declarations, *children, f"{indent}}}"])


def _css_component(text):
    # Check component boundaries. The browser interprets the CSS grammar.
    if not isinstance(text, str) or not text.strip():
        raise TypeError("A CSS component requires nonempty text.")
    if any(char in text for char in "{};\\\x00\r\n") or "/*" in text or "*/" in text:
        raise _CodedError("invalid_css", "CSS components must not introduce rule boundaries.")
    pairs = {")": "(", "]": "["}
    opened = []
    quoted = None
    for char in text:
        if quoted:
            if char == quoted:
                quoted = None
        elif char in ("'", '"'):
            quoted = char
        elif char in "([":
            opened.append(char)
        elif char in pairs and (not opened or opened.pop() != pairs[char]):
            raise _CodedError("invalid_css", "Unbalanced CSS component.")
    if quoted or opened:
        raise _CodedError("invalid_css", "Unbalanced CSS component.")
    return text.strip()


def _css_declarations(values):
    if not isinstance(values, dict):
        raise TypeError("CSS declarations require a property dictionary.")
    result = []
    for name, value in values.items():
        if not isinstance(name, str) or not _CSS_PROPERTY.fullmatch(name):
            raise _CodedError("invalid_css", f"Invalid CSS property '{name}'.")
        if type(value) in (int, float):
            if type(value) is float and not math.isfinite(value):
                raise _CodedError("invalid_css", "CSS numbers must be finite.")
            value = str(value)
        result.append((name, _css_component(value)))
    return tuple(result)


def _css_rules(rules, allowed):
    if not isinstance(rules, list) or any(type(rule) is not allowed for rule in rules):
        raise TypeError("Expected a list of stylesheet rules.")
    return tuple(rules)


class _CssStyle(_CssRule):
    pass


class _CssGroup(_CssRule):
    pass


class _CssFrame(_CssRule):
    pass


class _CssAnimation(_CssRule):
    pass


def _css_rule(selector, declarations, nested=None):
    selector = _css_component(selector)
    if selector.startswith("@"):
        raise _CodedError("invalid_css", "Use a stylesheet group for CSS at-rules.")
    children = () if nested is None else _css_rules(nested, _CssStyle)
    if any(not child.heading.startswith("&") for child in children):
        raise _CodedError("invalid_css", "A nested rule must start with &.")
    return _CssStyle(selector, _css_declarations(declarations), children)


def _css_group(kind, condition, rules):
    if not isinstance(rules, list) or any(type(rule) not in (_CssStyle, _CssGroup, _CssAnimation) for rule in rules):
        raise TypeError("Expected stylesheet rules inside the conditional group.")
    if any(isinstance(rule, _CssStyle) and rule.heading.startswith("&") for rule in rules):
        raise _CodedError("invalid_css", "An & selector requires a parent style rule.")
    return _CssGroup(f"@{kind} {_css_component(condition)}", children=tuple(rules))


def _css_media(query, rules):
    return _css_group("media", query, rules)


def _css_supports(condition, rules):
    return _css_group("supports", condition, rules)


def _css_frame(offset, declarations):
    position = _css_component(offset)
    if position not in ("from", "to") and (
            not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?%", position) or float(position[:-1]) > 100):
        raise _CodedError("invalid_css", "Keyframe positions use from, to, or 0–100%.")
    return _CssFrame(position, _css_declarations(declarations))


def _css_keyframes(name, frames):
    if not isinstance(name, str) or not _CSS_IDENTIFIER.fullmatch(name):
        raise _CodedError("invalid_css", "Use a CSS identifier for the animation name.")
    return _CssAnimation(f"@keyframes {name}", children=_css_rules(frames, _CssFrame))


def _css_stylesheet(rules):
    if not isinstance(rules, list) or any(type(rule) not in (_CssStyle, _CssGroup, _CssAnimation) for rule in rules):
        raise TypeError("A stylesheet needs a list of rules, groups, or animations.")
    if any(isinstance(rule, _CssStyle) and rule.heading.startswith("&") for rule in rules):
        raise _CodedError("invalid_css", "An & selector requires a parent style rule.")
    return "\n\n".join(rule.render() for rule in rules) + ("\n" if rules else "")


WEB_MODULES["std/css"] = {
    "rule": _css_rule, "stylesheet": _css_stylesheet,
    "media": _css_media, "supports": _css_supports,
    "frame": _css_frame, "keyframes": _css_keyframes,
}


def _html_image_sources(markup):
    from html.parser import HTMLParser

    if not isinstance(markup, str):
        raise TypeError("Expected HTML text.")

    class Images(HTMLParser):
        def __init__(self):
            super().__init__()
            self.sources = []

        def handle_starttag(self, tag, attributes):
            if tag == "img":
                value = dict(attributes).get("src")
                if value:
                    self.sources.append(value)

    parser = Images()
    parser.feed(markup)
    parser.close()
    return parser.sources


WEB_MODULES["std/html"]["image_sources"] = _html_image_sources

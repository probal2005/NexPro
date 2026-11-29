# 82. Unicode, entities, symbols, and URLs

UTF-8 preserves Unicode text. Entities express reserved characters or symbols. A URL describes a resource, and encoding one component keeps reserved separators from changing its meaning.

Use `html.unescape("&copy;")` for ©, put emoji directly in NexPro text, and use `html.encode_component("two words")` for `two%20words`. Construct `assets/icon.png` with `html.asset("assets", "icon.png")`.

Automatic escaping keeps text separate from markup. Entity decoding produces text which is still escaped when rendered.

**Practice.** Generate links to two fragments and add a Unicode caption containing `<`, `&`, and an emoji.

[Field Guide source](../examples/web-platform/site.pa)

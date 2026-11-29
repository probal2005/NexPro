# 81. Elements, attributes, and semantics

An element describes a part of a page. Attributes supply properties such as a link destination or accessible name. Global attributes apply across element types. Element-specific attributes apply to the tags that use them.

Build `html.element("nav", {"aria-label": "Main navigation"}, links)`. Use `main`, `article`, `section`, `header`, and `footer` for their semantic roles.

Semantic elements expose their meaning to browsers and assistive tools. Additional styling belongs in CSS.

**Practice.** Replace a generic container with a semantic element and inspect the browser accessibility tree.

[Document and attribute reference](../docs/web-platform.md#documents-elements-and-attributes)

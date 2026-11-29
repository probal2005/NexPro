# 86. Form controls and typed validation

A form gathers named values. A label connects to a control through its `for` attribute and the control's `id`. A fieldset and legend group related fields.

Workshop Studio uses a text field, number field, dropdown, textarea, datalist, submit button and server validation. `std/forms.validate` can parse strings, integers, booleans and emails and report per-field errors.

Browser constraints give quick feedback. Server validation protects the data contract when a request comes from another client. The basic validator handles scalar fields.

**Practice.** **Quiz.** What is the difference between `id` and `name`? Change the seat limit, submit an invalid count, and verify the correct error appears beside the field.

[Workshop Studio source](../examples/web-platform/studio.pa)

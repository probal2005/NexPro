# 100. HTTP request context and form validation

A handler receives path parameters, query values, JSON or form fields. The HTTP method describes the operation. Validate data on the server before using it.

Run the Public Health Survey with fictional data. Submit invalid and valid email and URL values. Send `PUT` and `PATCH` to `/survey/demo` and inspect the method in the output.

**Quiz.** Which request fields are lists? How does malformed input differ from parsed input with field errors? Add a required field and test both paths.

[Survey source](../examples/server-apps/survey.pa)

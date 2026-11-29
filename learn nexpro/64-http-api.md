# 64. HTTP routes and JSON APIs

[Course index](README.md) · [Next lesson →](65-numpy-arrays.md)

## Definition and syntax

Register NexPro functions with `std/http.route`. Each handler receives a request dictionary and returns a value for a JSON response, or a response made with `http.json` or `http.html`.

## Use and limits

Use dispatch to test routing without opening a socket. A route like `/stock/{sku}` binds a path parameter. Use response_data to inspect status, headers, and body.

## Runnable example

[Open the example .pa file](examples/64-http-api.pa).

```nexpro
import "std/http" as http
app = http.app()
http.route(app, "GET", "/stock/{sku}", |request| {"sku": request["params"]["sku"]})
good = http.response_data(http.dispatch(app, "GET", "/stock/RICE"))
bad = http.response_data(http.dispatch(app, "POST", "/stock/RICE"))
say good["body"]["sku"]
say bad["status"]
```

**Expected output**

```text
RICE
405
```

## Exercise

Change the second request target to /unknown.

<details>
<summary>Show the answer</summary>

The status becomes `404`. The path does not match any registered route.

</details>

[Run the SQLite-backed Stock API](../examples/stock-api/README.md) to try actual HTTP requests and an editable form.

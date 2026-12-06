import asyncio
import json

from nexpro.asgi import create_app


def test_asgi_json_routes_and_request_errors(tmp_path):
    source = tmp_path / "api.pa"
    source.write_text('''
import "std/http" as http

function echo(request)
    return http.json({"value": request["json"], "id": request["params"]["id"]})
end

app = http.app()
http.route(app, "POST", "/echo/{id}", echo)
''', encoding="utf-8")
    app = create_app(source)

    async def request(method, chunks, media=b"application/json"):
        messages = iter(chunks)
        events = []

        async def receive():
            return next(messages)

        async def send(event):
            events.append(event)

        await app({
            "type": "http", "method": method, "path": "/echo/42",
            "headers": [(b"content-type", media)],
        }, receive, send)
        return events

    def body(payload, more=False):
        return {"type": "http.request", "body": payload, "more_body": more}

    events = asyncio.run(request("POST", [body(b'{"value":', True), body(b'5}')]))
    assert events[0]["status"] == 200
    assert json.loads(events[1]["body"]) == {"value": {"value": 5}, "id": "42"}
    assert asyncio.run(request("POST", [body(b'{')]))[0]["status"] == 400
    assert asyncio.run(request("POST", [body(b'x')], b"text/plain"))[0]["status"] == 415
    assert asyncio.run(request("POST", [body(b"x" * (1024 * 1024 + 1))]))[0]["status"] == 413
    assert asyncio.run(request("GET", [body(b'')]))[0]["status"] == 405
    assert asyncio.run(request("POST", [{"type": "http.disconnect"}])) == []

"""ASGI integration for a NexPro JSON API defined with std/http."""

import asyncio
import json
import logging
from pathlib import Path
from threading import Lock
from urllib.parse import quote

from nexpro.cli import load_program
from nexpro.host import (
    _HTTP_LIMIT, _WebApp, _http_dispatch, _http_json, configure_host, reset_host,
)
from nexpro.interpreter import Interpreter
from nexpro.project import PackageGraph, find_project


def _invalid_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


async def _request_json(scope, receive):
    body = bytearray()
    while True:
        event = await receive()
        if event["type"] == "http.disconnect":
            return None
        chunk = event.get("body", b"")
        if len(body) + len(chunk) > _HTTP_LIMIT:
            return True, _http_json({"error": "body_too_large"}, 413)
        body.extend(chunk)
        if not event.get("more_body", False):
            break
    if not body:
        return False, None
    types = [value.split(b";", 1)[0].strip().lower()
             for key, value in scope["headers"] if key.lower() == b"content-type"]
    if types != [b"application/json"]:
        return True, _http_json({"error": "unsupported_media_type"}, 415)
    try:
        return False, json.loads(body.decode("utf-8"), parse_constant=_invalid_constant)
    except (ValueError, RecursionError):
        return True, _http_json({"error": "invalid_body"}, 400)


def _encode_response(response):
    try:
        content_type = response.content_type
        if content_type.startswith("application/json"):
            body = json.dumps(response.value, ensure_ascii=False, allow_nan=False).encode("utf-8")
        elif isinstance(response.value, bytes):
            body = response.value
        else:
            body = response.value.encode("utf-8")
    except (ValueError, TypeError, RecursionError):
        response = _http_json({"error": "invalid_response"}, 500)
        content_type = response.content_type
        body = b'{"error":"invalid_response"}'
    if response.status in (204, 205, 304):
        body = b""
    headers = [(b"content-type", content_type.encode("ascii")), (b"x-content-type-options", b"nosniff")]
    # Forward only headers used by the JSON API contract.
    if response.status == 405 and "Allow" in response.headers:
        headers.append((b"allow", response.headers["Allow"].encode("ascii")))
    return response.status, headers, body


async def _send_response(send, encoded):
    status, headers, body = encoded
    await send({"type": "http.response.start", "status": status, "headers": headers})
    await send({"type": "http.response.body", "body": body})


def create_app(source, *, binding="app", io_root=None):
    """Load a trusted .pa file once and expose the named std/http router."""
    source = Path(source).resolve()
    io_root = Path(io_root).resolve() if io_root is not None else None
    project = find_project(source.parent)
    interpreter = Interpreter()
    token = configure_host(io_root)
    try:
        interpreter.visit(load_program(
            source, project_root=project.root if project else None,
            graph=PackageGraph(project) if project else None,
        ))
        router = interpreter.globals.get(binding)
    finally:
        reset_host(token)
    if not isinstance(router, _WebApp):
        raise ValueError(f"NexPro variable {binding!r} must hold a std/http app.")
    lock = Lock()

    def dispatch(method, target, value):
        # A loaded program can mutate module state, so dispatch serially per worker.
        with lock:
            token = configure_host(io_root)
            try:
                return _encode_response(_http_dispatch(router, method, target, value))
            finally:
                reset_host(token)

    async def application(scope, receive, send):
        if scope["type"] == "lifespan":
            while True:
                event = await receive()
                if event["type"] == "lifespan.startup":
                    await send({"type": "lifespan.startup.complete"})
                elif event["type"] == "lifespan.shutdown":
                    await send({"type": "lifespan.shutdown.complete"})
                    return
        if scope["type"] != "http":
            raise ValueError("NexPro ASGI supports HTTP requests.")
        request = await _request_json(scope, receive)
        if request is None:
            return
        rejected, value = request
        if rejected:
            await _send_response(send, _encode_response(value))
            return
        try:
            path = scope.get("raw_path") or quote(scope["path"]).encode("ascii")
            query = scope.get("query_string", b"")
            target = path.decode("ascii")
            if query:
                target += "?" + query.decode("ascii")
        except UnicodeError:
            await _send_response(send, _encode_response(_http_json({"error": "invalid_target"}, 400)))
            return
        try:
            response = await asyncio.to_thread(dispatch, scope["method"], target, value)
        except Exception:
            logging.getLogger(__name__).exception("NexPro API handler failed")
            response = _encode_response(_http_json({"error": "internal_error"}, 500))
        await _send_response(send, response)

    return application

"""Phase 2 standard modules and explicit host capabilities."""

from contextvars import ContextVar
from functools import wraps
from pathlib import Path, PureWindowsPath
from threading import Condition
from urllib.parse import urlsplit

from nexpro.standard import _CodedError, _FunctionValue, _Iterator, _csv_schema, _csv_validation_events


_HOST = ContextVar("nexpro_host", default=(None, False, False))


def configure_host(root=None, network=False, python_adapters=False):
    import sys

    if sys.platform == "emscripten" and (root is not None or network or python_adapters):
        raise _CodedError("permission_denied", "Host access is unavailable in the Playground.")
    if root is not None:
        try:
            root = Path(root).resolve(strict=True)
        except (OSError, RuntimeError) as error:
            raise _CodedError("io_error", "The I/O root could not be resolved.") from error
        if not root.is_dir():
            raise ValueError("The I/O root must be a directory.")
    return _HOST.set((root, network, python_adapters))


def reset_host(token):
    _HOST.reset(token)


def _compiled_host_args():
    import argparse

    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--io-root")
    parser.add_argument("--allow-network", action="store_true")
    parser.add_argument("--allow-python", action="store_true")
    settings, _ = parser.parse_known_args()
    configure_host(settings.io_root, settings.allow_network, settings.allow_python)


def _require_network():
    if not _HOST.get()[1]:
        raise _CodedError("permission_denied", "Network access requires --allow-network.")


def _require_python():
    if not _HOST.get()[2]:
        raise _CodedError("permission_denied", "Python adapters require --allow-python.")


def _host_path(name):
    root = _HOST.get()[0]
    if root is None:
        raise _CodedError("permission_denied", "File access requires --io-root.")
    if not isinstance(name, str):
        raise TypeError("Expected a relative path inside the I/O root.")
    relative = Path(name)
    if relative.anchor or ":" in name or any(PureWindowsPath(part).is_reserved() for part in relative.parts):
        raise ValueError("Expected a relative path inside the I/O root.")
    try:
        target = (root / relative).resolve()
    except (OSError, RuntimeError) as error:
        raise _CodedError("io_error", "The requested path could not be resolved.") from error
    if not target.is_relative_to(root):
        raise _CodedError("permission_denied", "The path leaves the I/O root.")
    return target


def _io_error(operation):
    @wraps(operation)
    def invoke(*args):
        try:
            return operation(*args)
        except OSError as error:
            raise _CodedError("io_error", str(error)) from error
    return invoke


def _path_join(*parts):
    if not parts or any(not isinstance(part, str) or Path(part).is_absolute() for part in parts):
        raise ValueError("Join requires relative path components.")
    return Path(*parts).as_posix()


@_io_error
def _path_list(name="."):
    return sorted(item.name for item in _host_path(name).iterdir())


@_io_error
def _path_mkdir(name):
    _host_path(name).mkdir(parents=True, exist_ok=True)


def _path_exists(name):
    return _host_path(name).exists()


class _TextFile:
    _nexpro_type = "file"

    def __init__(self, stream):
        self.stream = stream


@_io_error
def _file_open(name, mode="r"):
    if mode not in ("r", "w", "x", "a"):
        raise ValueError("File mode must be r, w, x, or a.")
    return _TextFile(_host_path(name).open(mode, encoding="utf-8", newline=None if mode == "r" else ""))


def _file_stream(file):
    if not isinstance(file, _TextFile):
        raise TypeError("Expected a text file handle.")
    return file.stream


@_io_error
def _file_read(file):
    return _file_stream(file).read()


@_io_error
def _file_read_line(file):
    line = _file_stream(file).readline()
    return None if line == "" else line.removesuffix("\n")


@_io_error
def _file_write(file, text):
    if not isinstance(text, str):
        raise TypeError("Expected text to write.")
    return _file_stream(file).write(text)


@_io_error
def _file_close(file):
    _file_stream(file).close()


class _Database:
    _nexpro_type = "database"

    def __init__(self, driver, connection, errors):
        self.driver = driver
        self.connection = connection
        self.errors = errors


def _db_wrap(operation):
    @wraps(operation)
    def invoke(database, *args):
        if not isinstance(database, _Database):
            raise TypeError("Expected a SQL connection.")
        try:
            return operation(database, *args)
        except database.errors as error:
            raise _CodedError("database_error", str(error)) from error
    return invoke


def _sqlite_connect(name=":memory:"):
    if _HOST.get()[0] is None:
        raise _CodedError("permission_denied", "SQLite access requires --io-root.")
    import sqlite3

    location = name if name == ":memory:" else _host_path(name)
    try:
        connection = sqlite3.connect(location, isolation_level=None)
    except sqlite3.Error as error:
        raise _CodedError("database_error", str(error)) from error

    def authorize(action, first, second, database, trigger):
        if action in (sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH, sqlite3.SQLITE_PRAGMA):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    connection.set_authorizer(authorize)
    connection.execute("SELECT 1")
    return _Database("sqlite", connection, (sqlite3.Error,))


def _mysql_connect(options):
    _require_network()

    if type(options) is not dict or options.keys() - {"host", "port", "user", "password", "database", "ca_file"}:
        raise ValueError("MySQL options are host, port, user, password, database, and optional ca_file.")
    try:
        import pymysql
    except ImportError as error:
        raise _CodedError("adapter_unavailable", "Install NexPro with the mysql extra.") from error
    options = dict(options)
    ca = options.pop("ca_file", None)
    ca_path = str(_host_path(ca)) if ca is not None else None
    try:
        connection = pymysql.connect(**options, autocommit=True, ssl_ca=ca_path,
                                     ssl_verify_cert=True, ssl_verify_identity=True,
                                     connect_timeout=5, read_timeout=10, write_timeout=10)
    except (pymysql.MySQLError, OSError, ValueError) as error:
        raise _CodedError("database_error", str(error)) from error
    return _Database("mysql", connection, (pymysql.MySQLError,))


@_db_wrap
def _sql_execute(database, statement, parameters=None):
    if not isinstance(statement, str) or (parameters is not None and not isinstance(parameters, (list, dict))):
        raise TypeError("Expected SQL text and a parameter list or dictionary.")
    if parameters is not None and any(value is not None and type(value) not in (str, int, float, bool)
                                      for value in (parameters.values() if isinstance(parameters, dict) else parameters)):
        raise TypeError("SQL parameters must be text, a number, a boolean, or null.")
    cursor = database.connection.cursor()
    try:
        if parameters is None:
            cursor.execute(statement)
        else:
            cursor.execute(statement, parameters)
        if cursor.description:
            columns = [column[0] for column in cursor.description]
            if len(columns) != len(set(columns)):
                raise _CodedError("database_error", "Use unique column labels in query results.")
            return [dict(zip(columns, row)) for row in cursor]
        return cursor.rowcount
    finally:
        cursor.close()


@_db_wrap
def _sql_begin(database):
    if database.driver == "sqlite":
        database.connection.execute("BEGIN").close()
    else:
        database.connection.begin()


@_db_wrap
def _sql_commit(database):
    database.connection.commit()


@_db_wrap
def _sql_rollback(database):
    database.connection.rollback()


@_db_wrap
def _sql_close(database):
    database.connection.close()


class _Mongo:
    _nexpro_type = "database"

    def __init__(self, client, errors):
        self.client = client
        self.errors = errors


def _mongo_connect(uri, ca_file=None):
    _require_network()
    if not isinstance(uri, str) or not uri.startswith(("mongodb://", "mongodb+srv://")):
        raise ValueError("Expected a MongoDB connection URI.")
    # Options that load client files stay outside the public adapter surface.
    if "?" in uri:
        raise ValueError("Use a MongoDB URI without query options.")
    try:
        import pymongo
    except ImportError as error:
        raise _CodedError("adapter_unavailable", "Install NexPro with the mongo extra.") from error
    ca_path = str(_host_path(ca_file)) if ca_file is not None else None
    client = None
    try:
        client = pymongo.MongoClient(uri, tls=True, tlsCAFile=ca_path, serverSelectionTimeoutMS=5000,
                                     connectTimeoutMS=5000, socketTimeoutMS=10000)
        client.admin.command("ping")
    except (pymongo.errors.PyMongoError, ValueError, OSError) as error:
        if client is not None:
            client.close()
        raise _CodedError("database_error", str(error)) from error
    return _Mongo(client, (pymongo.errors.PyMongoError,))


def _mongo_collection(database, db_name, name):
    if not isinstance(database, _Mongo):
        raise TypeError("Expected a MongoDB connection.")
    if not isinstance(db_name, str) or not isinstance(name, str):
        raise TypeError("Database and collection names must be text.")
    return database.client[db_name][name]


def _mongo_find(database, db_name, name, filters, limit=100):
    if type(filters) is not dict or type(limit) is not int or not 1 <= limit <= 1000:
        raise ValueError("Use a filter dictionary and a limit from 1 to 1000.")
    try:
        collection = _mongo_collection(database, db_name, name)
        with collection.find(filters).limit(limit) as cursor:
            return [{**row, "_id": str(row["_id"])} for row in cursor]
    except getattr(database, "errors", ()) as error:
        raise _CodedError("database_error", str(error)) from error


def _mongo_insert(database, db_name, name, document):
    if type(document) is not dict:
        raise TypeError("Expected a document dictionary.")
    try:
        collection = _mongo_collection(database, db_name, name)
        return str(collection.insert_one(dict(document)).inserted_id)
    except getattr(database, "errors", ()) as error:
        raise _CodedError("database_error", str(error)) from error


def _mongo_close(database):
    if not isinstance(database, _Mongo):
        raise TypeError("Expected a MongoDB connection.")
    database.client.close()


class _Template:
    _nexpro_type = "template"

    def __init__(self, source):
        import re

        if not isinstance(source, str):
            raise TypeError("Template source must be text.")
        self.parts = re.split(r"{{\s*([A-Za-z_][A-Za-z0-9_.]*)\s*}}", source)
        if any("{{" in literal or "}}" in literal for literal in self.parts[::2]):
            raise ValueError("Expected a template field such as {{ item.name }}.")


def _template_render(template, values):
    from html import escape

    if not isinstance(template, _Template) or not isinstance(values, dict):
        raise TypeError("Expected a template and a dictionary of values.")
    output = []
    for index, part in enumerate(template.parts):
        if index % 2 == 0:
            output.append(part)
            continue
        value = values
        for name in part.split("."):
            if not isinstance(value, dict) or name not in value:
                raise _CodedError("template_field", f"Missing template field '{part}'.")
            value = value[name]
        if value is not None and type(value) not in (str, int, float, bool):
            raise TypeError("Template fields need scalar values.")
        output.append(escape("" if value is None else str(value), quote=True))
    return "".join(output)


_HTTP_METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")
_HTTP_LIMIT = 1024 * 1024


class _WebApp:
    _nexpro_type = "web_app"

    def __init__(self):
        self.routes = []


class _Response:
    _nexpro_type = "response"

    def __init__(self, value, status, content_type):
        if type(status) is not int or not 200 <= status <= 599:
            raise ValueError("An HTTP response status must be between 200 and 599.")
        self.value = value
        self.status = status
        self.content_type = content_type
        self.headers = {}


def _http_json(value, status=200):
    return _Response(value, status, "application/json; charset=utf-8")


def _http_html(value, status=200):
    if not isinstance(value, str):
        raise TypeError("HTML response content must be text.")
    return _Response(value, status, "text/html; charset=utf-8")


def _http_asset(value, kind):
    types = {"javascript": "text/javascript; charset=utf-8", "css": "text/css; charset=utf-8",
             "svg": "image/svg+xml", "vtt": "text/vtt; charset=utf-8"}
    if not isinstance(value, str) or not isinstance(kind, str) or kind not in types:
        raise TypeError("Expected text and javascript, css, svg, or vtt asset type.")
    return _Response(value, 200, types[kind])


@_io_error
def _http_media(name):
    path = _host_path(name)
    types = {".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg",
             ".mp4": "video/mp4", ".webm": "video/webm"}
    content_type = types.get(path.suffix.lower())
    if not content_type or not path.is_file():
        return _http_json({"error": "media_not_found"}, 404)
    with path.open("rb") as stream:
        value = stream.read(8_388_609)
    if len(value) > 8_388_608:
        return _http_json({"error": "media_too_large"}, 413)
    return _Response(value, 200, content_type)


def _http_media_range(body, header):
    import re

    if header is None:
        return 200, body, {"Accept-Ranges": "bytes"}
    size = len(body)
    match = re.fullmatch(r"bytes=([0-9]{0,18})-([0-9]{0,18})", header.strip())
    if match and size:
        first, last = match.groups()
        if first:
            start = int(first)
            end = min(int(last), size - 1) if last else size - 1
        elif last:
            start = max(0, size - int(last))
            end = size - 1
        else:
            start, end = 1, 0
        if 0 <= start <= end < size:
            return 206, body[start:end + 1], {"Accept-Ranges": "bytes",
                                              "Content-Range": f"bytes {start}-{end}/{size}"}
    return 416, b"", {"Accept-Ranges": "bytes", "Content-Range": f"bytes */{size}"}


def _http_route(app, method, path, handler):
    import re

    if not isinstance(app, _WebApp) or method not in _HTTP_METHODS or not isinstance(handler, _FunctionValue):
        raise TypeError("Expected a web app, an HTTP method, and a NexPro handler.")
    if not isinstance(path, str) or not path.startswith("/") or path.endswith("/") and path != "/":
        raise ValueError("Route paths start with / and have no trailing slash.")
    parts = path[1:].split("/") if path != "/" else []
    names = set()
    segments = []
    for part in parts:
        capture = re.fullmatch(r"{([A-Za-z_][A-Za-z0-9_]*)}", part)
        if capture:
            name = capture[1]
            if name in names:
                raise ValueError(f"Route parameter '{name}' is repeated.")
            names.add(name)
            segments.append((None, name))
        elif re.fullmatch(r"[A-Za-z0-9._~-]+", part):
            segments.append((part, None))
        else:
            raise ValueError("Invalid route segment.")
    signature = tuple(literal for literal, _ in segments)
    if any(route_method == method and tuple(literal for literal, _ in pattern) == signature
           for route_method, pattern, _ in app.routes):
        raise ValueError("A route with this method and shape already exists.")
    app.routes.append((method, segments, handler))
    app.routes.sort(key=lambda route: tuple(literal is not None for literal, _ in route[1]), reverse=True)


def _http_dispatch(app, method, target, value=None, form=None, cookie_header=None, uploads=None):
    from urllib.parse import parse_qs, unquote

    if not isinstance(app, _WebApp) or not isinstance(method, str) or not isinstance(target, str):
        raise TypeError("Expected a web app, method, and request target.")
    try:
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or parsed.fragment or not parsed.path.startswith("/"):
            return _http_json({"error": "invalid_target"}, 400)
        query = parse_qs(parsed.query, keep_blank_values=True, max_num_fields=200)
        path = [unquote(part, errors="strict") for part in parsed.path[1:].split("/")] if parsed.path != "/" else []
    except (ValueError, UnicodeError):
        return _http_json({"error": "invalid_target"}, 400)
    allowed = set()
    for route_method, segments, handler in app.routes:
        if len(path) != len(segments) or not all(value_part and (literal is None or value_part == literal)
                                                 for value_part, (literal, _) in zip(path, segments)):
            continue
        if route_method != method:
            allowed.add(route_method)
            continue
        captures = {name: item for item, (_, name) in zip(path, segments) if name is not None}
        result = handler({"method": method, "path": parsed.path, "params": captures, "query": query,
                          "json": value, "form": form or {},
                          "cookies": _request_cookies(cookie_header), "uploads": uploads or {}})
        return result if isinstance(result, _Response) else _http_json(result)
    if allowed:
        response = _http_json({"error": "method_not_allowed"}, 405)
        response.headers["Allow"] = ", ".join(sorted(allowed))
        return response
    return _http_json({"error": "not_found"}, 404)


def _http_response_data(response):
    if not isinstance(response, _Response):
        raise TypeError("Expected an HTTP response.")
    return {"status": response.status, "body": response.value, "headers": dict(response.headers),
            "content_type": response.content_type}


def _http_serve(app, port=8000):
    _require_network()
    import json
    import sys
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from socketserver import TCPServer
    from urllib.parse import parse_qs

    if not isinstance(app, _WebApp) or type(port) is not int or not 0 <= port <= 65535:
        raise ValueError("Expected a web app and a port from 0 to 65535.")

    class LoopbackServer(HTTPServer):
        def server_bind(self):
            TCPServer.server_bind(self)
            # HTTPServer's default bind performs a hostname lookup.
            self.server_name, self.server_port = self.server_address

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def setup(self):
            super().setup()
            self.connection.settimeout(10)

        def send_nexpro(self, response):
            status = response.status
            headers = response.headers
            try:
                if response.content_type.startswith("application/json"):
                    body = json.dumps(response.value, ensure_ascii=False, allow_nan=False).encode("utf-8")
                elif isinstance(response.value, bytes):
                    if "Content-Disposition" in headers:
                        body = response.value
                    else:
                        status, body, ranges = _http_media_range(response.value, self.headers.get("Range"))
                        headers = {**headers, **ranges}
                else:
                    body = response.value.encode("utf-8")
            except (ValueError, TypeError, UnicodeError):
                response = _http_json({"error": "invalid_response"}, 500)
                status, headers = response.status, response.headers
                body = b'{"error":"invalid_response"}'
            if status in (204, 205, 304):
                body = b""
            self.send_response(status)
            self.send_header("Content-Type", response.content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            for name, header in headers.items():
                self.send_header(name, header)
            self.end_headers()
            if body:
                self.wfile.write(body)

        def request_data(self):
            lengths = self.headers.get_all("Content-Length", [])
            if self.headers.get("Transfer-Encoding") or len(lengths) > 1:
                return _http_json({"error": "invalid_content_length"}, 400)
            raw_length = lengths[0] if lengths else "0"
            if not raw_length.isascii() or not raw_length.isdecimal() or len(raw_length) > 9:
                return _http_json({"error": "invalid_content_length"}, 400)
            length = int(raw_length)
            if length > _HTTP_LIMIT:
                return _http_json({"error": "body_too_large"}, 413)
            if length == 0:
                return None, None, None
            content_type = self.headers.get_content_type()
            if content_type not in ("application/json", "application/x-www-form-urlencoded", "multipart/form-data"):
                return _http_json({"error": "unsupported_media_type"}, 415)

            def invalid_constant(value):
                raise ValueError("Invalid JSON constant.")

            try:
                raw = self.rfile.read(length)
                if len(raw) != length:
                    raise ValueError("Incomplete request body.")
                if content_type == "multipart/form-data":
                    form, uploads = _parse_uploads(self.headers["Content-Type"], raw)
                    return None, form, uploads
                text = raw.decode("utf-8")
                if content_type == "application/json":
                    return json.loads(text, parse_constant=invalid_constant), None, None
                return None, parse_qs(text, keep_blank_values=True, max_num_fields=200), None
            except (ValueError, UnicodeError, OSError, RecursionError):
                return _http_json({"error": "invalid_body"}, 400)

        def handle_nexpro(self):
            port = self.server.server_port
            host = self.headers.get("Host", "").lower()
            allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
            if port == 80:
                allowed_hosts.update(("127.0.0.1", "localhost"))
            origin = self.headers.get("Origin")
            if host not in allowed_hosts or origin is not None and origin != f"http://{host}":
                self.send_nexpro(_http_json({"error": "forbidden_origin"}, 403))
                return
            body = self.request_data()
            if isinstance(body, _Response):
                self.send_nexpro(body)
                return
            try:
                value, form, uploads = body
                response = _http_dispatch(app, self.command, self.path, value, form,
                                          self.headers.get("Cookie"), uploads)
            except Exception as error:
                print(f"NexPro HTTP handler error: {error}", file=sys.stderr, flush=True)
                response = _http_json({"error": "internal_error"}, 500)
            self.send_nexpro(response)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_nexpro

    try:
        with LoopbackServer(("127.0.0.1", port), Handler) as server:
            print(f"NexPro HTTP listening on http://127.0.0.1:{server.server_port}", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                return
    except OSError as error:
        raise _CodedError("io_error", str(error)) from error


_SQL_API = {"execute": _sql_execute, "begin": _sql_begin, "commit": _sql_commit,
            "rollback": _sql_rollback, "close": _sql_close}

HOST_MODULES = {
    "std/file": {"open": _file_open, "read": _file_read, "read_line": _file_read_line,
                 "write": _file_write, "close": _file_close},
    "std/path": {"join": _path_join, "list": _path_list, "mkdir": _path_mkdir, "exists": _path_exists},
    "std/sqlite": {"connect": _sqlite_connect, **_SQL_API},
    "std/mysql": {"connect": _mysql_connect, **_SQL_API},
    "std/mongo": {"connect": _mongo_connect, "find": _mongo_find, "insert": _mongo_insert, "close": _mongo_close},
    "std/template": {"compile": _Template, "render": _template_render},
    "std/http": {"app": _WebApp, "route": _http_route, "dispatch": _http_dispatch, "json": _http_json,
                 "html": _http_html, "asset": _http_asset, "media": _http_media, "response_data": _http_response_data, "serve": _http_serve},
}


# File streams

class _BinaryFile(_TextFile):
    _nexpro_type = "binary_file"


@_io_error
def _open_stream(name, mode="r", encoding="utf-8", buffer_size=-1):
    if mode not in ("r", "w", "x", "a", "rb", "wb", "xb", "ab"):
        raise ValueError("Expected r, w, x, or a, optionally followed by b.")
    if type(buffer_size) is not int or buffer_size == 0 or buffer_size < -1:
        raise ValueError("Use the default buffer or a positive buffer size.")
    try:
        if mode.endswith("b"):
            return _BinaryFile(_host_path(name).open(mode, buffering=buffer_size))
        return _TextFile(_host_path(name).open(mode, encoding=encoding, buffering=buffer_size,
                                             newline=None if mode == "r" else ""))
    except LookupError as error:
        raise _CodedError("invalid_encoding", f"Unknown file encoding '{encoding}'.") from error


@_io_error
def _stream_read(handle, size=65536):
    stream = _file_stream(handle)
    if type(size) is not int or not 0 <= size <= 1_048_576:
        raise ValueError("Read size must be between zero and 1048576.")
    value = stream.read(size)
    return list(value) if isinstance(value, bytes) else value


def _bytes_from_list(value):
    if not isinstance(value, list) or any(type(item) is not int or not 0 <= item <= 255 for item in value):
        raise TypeError("Expected byte values from zero to 255.")
    return bytes(value)


@_io_error
def _stream_write(handle, value):
    data = _bytes_from_list(value) if isinstance(handle, _BinaryFile) else value
    if not isinstance(data, (str, bytes)) or (isinstance(data, bytes) and not isinstance(handle, _BinaryFile)):
        raise TypeError("Expected text for a text stream or a byte list for a binary stream.")
    return _file_stream(handle).write(data)


@_io_error
def _stream_flush(handle):
    _file_stream(handle).flush()


def _csv_file_validate_rows(name, schema):
    _host_path(name)
    schema = _csv_schema(schema)

    def validate():
        try:
            with _host_path(name).open(encoding="utf-8-sig", newline="") as source:
                yield from _csv_validation_events(source, schema)
        except OSError as error:
            raise _CodedError("io_error", str(error)) from error
        except UnicodeError as error:
            raise _CodedError("invalid_encoding", "CSV files must be UTF-8.") from error

    return _Iterator(validate())


HOST_MODULES["std/csv_file"] = {"validate_rows": _csv_file_validate_rows}


# Local tasks and synchronization

_TASK_CANCEL = ContextVar("nexpro_task_cancel", default=None)
_TASK_SIGNAL = Condition()


def _require_local_tasks():
    import sys

    if sys.platform == "emscripten":
        raise _CodedError("permission_denied", "Background workers are unavailable in the Playground.")


def _wait_seconds(seconds, maximum=120):
    if type(seconds) not in (int, float) or not 0 <= seconds <= maximum:
        raise ValueError(f"Timeout must be a number between zero and {maximum} seconds.")
    return seconds


def _callback(function):
    if not isinstance(function, _FunctionValue):
        raise TypeError("Expected a NexPro function.")
    return function


def _task_run(function, arguments=None):
    return _callback(function)(*_task_arguments(arguments))


def _task_arguments(arguments):
    if arguments is None:
        return []
    if not isinstance(arguments, list):
        raise TypeError("Task arguments must be a list.")
    return list(arguments)


class _WorkerPool:
    _nexpro_type = "worker_pool"

    def __init__(self, workers=2, capacity=32):
        _require_local_tasks()
        from concurrent.futures import ThreadPoolExecutor
        from threading import BoundedSemaphore, RLock

        if type(workers) is not int or type(capacity) is not int or not 1 <= workers <= 16 or not workers <= capacity <= 256:
            raise ValueError("Use 1–16 workers and a capacity between the worker count and 256.")
        self.executor = ThreadPoolExecutor(max_workers=workers, thread_name_prefix="nexpro")
        self.slots = BoundedSemaphore(capacity)
        self.guard = RLock()
        self.pending = set()
        self.closed = False


class _Task:
    _nexpro_type = "task"

    def __init__(self, future, cancelled):
        self.future = future
        self.cancelled = cancelled


def _task_start(pool, function, arguments=None):
    from contextvars import copy_context
    from threading import Event

    if not isinstance(pool, _WorkerPool):
        raise TypeError("Expected a worker pool.")
    function = _callback(function)
    arguments = _task_arguments(arguments)
    cancelled = Event()
    context = copy_context()

    def invoke():
        token = _TASK_CANCEL.set(cancelled)
        try:
            return function(*arguments)
        finally:
            _TASK_CANCEL.reset(token)

    def complete(_):
        with pool.guard:
            pool.pending.discard(cancelled)
            pool.slots.release()
        with _TASK_SIGNAL:
            _TASK_SIGNAL.notify_all()

    with pool.guard:
        if pool.closed:
            raise _CodedError("pool_closed", "The worker pool is closed.")
        if not pool.slots.acquire(blocking=False):
            raise _CodedError("pool_full", "The worker pool is at capacity.")
        try:
            future = pool.executor.submit(context.run, invoke)
        except RuntimeError as error:
            pool.slots.release()
            raise _CodedError("task_unavailable", str(error)) from error
        pool.pending.add(cancelled)
        future.add_done_callback(complete)
    return _Task(future, cancelled)


def _task_result(task, timeout=10):
    from concurrent.futures import CancelledError, TimeoutError

    if not isinstance(task, _Task):
        raise TypeError("Expected a task handle.")
    try:
        return task.future.result(timeout=_wait_seconds(timeout))
    except TimeoutError as error:
        raise _CodedError("task_timeout", "The task did not finish before the deadline.") from error
    except CancelledError as error:
        raise _CodedError("task_cancelled", "The task was cancelled before it started.") from error


def _task_cancel(task):
    if not isinstance(task, _Task):
        raise TypeError("Expected a task handle.")
    task.cancelled.set()
    return task.future.cancel()


def _task_cancelled():
    token = _TASK_CANCEL.get()
    return token is not None and token.is_set()


def _task_close(pool):
    if not isinstance(pool, _WorkerPool):
        raise TypeError("Expected a worker pool.")
    if _TASK_CANCEL.get() is not None:
        raise _CodedError("worker_shutdown", "Close worker pools from the main task.")
    with pool.guard:
        pool.closed = True
        for cancelled in pool.pending:
            cancelled.set()
    pool.executor.shutdown(wait=True, cancel_futures=True)


class _TaskChannel:
    _nexpro_type = "channel"

    def __init__(self, capacity=16):
        _require_local_tasks()
        from queue import Queue

        if type(capacity) is not int or not 1 <= capacity <= 1024:
            raise ValueError("Channel capacity must be between 1 and 1024.")
        self.queue = Queue(capacity)


def _channel_send(channel, value, timeout=5):
    import json
    from queue import Full

    if not isinstance(channel, _TaskChannel):
        raise TypeError("Expected a channel.")
    try:
        message = json.dumps(value, allow_nan=False, ensure_ascii=False)
        channel.queue.put(message, timeout=_wait_seconds(timeout))
    except Full as error:
        raise _CodedError("channel_timeout", "The channel is full.") from error


def _channel_receive(channel, timeout=5):
    import json
    from queue import Empty

    if not isinstance(channel, _TaskChannel):
        raise TypeError("Expected a channel.")
    try:
        return json.loads(channel.queue.get(timeout=_wait_seconds(timeout)))
    except Empty as error:
        raise _CodedError("channel_timeout", "The channel is empty.") from error


class _NexLock:
    _nexpro_type = "lock"

    def __init__(self, reentrant=False):
        _require_local_tasks()
        from threading import Lock, RLock

        if type(reentrant) is not bool:
            raise TypeError("A lock's reentrant option must be a boolean.")
        self.lock = RLock() if reentrant else Lock()


def _with_lock(lock, function, arguments=None, timeout=5):
    if not isinstance(lock, _NexLock):
        raise TypeError("Expected a lock.")
    function = _callback(function)
    arguments = _task_arguments(arguments)
    if not lock.lock.acquire(timeout=_wait_seconds(timeout)):
        raise _CodedError("lock_timeout", "Could not acquire the lock before the deadline.")
    try:
        return function(*arguments)
    finally:
        lock.lock.release()


HOST_MODULES["std/stream_file"] = {
    "open": _open_stream, "read": _stream_read, "write": _stream_write,
    "flush": _stream_flush, "close": _file_close,
}
HOST_MODULES["std/task"] = {
    "pool": _WorkerPool, "run": _task_run, "start": _task_start,
    "result": _task_result, "cancel": _task_cancel, "cancelled": _task_cancelled,
    "close": _task_close, "channel": _TaskChannel, "send": _channel_send, "receive": _channel_receive,
}
HOST_MODULES["std/sync"] = {"lock": _NexLock, "with_lock": _with_lock}


# Networking

def _net_errors(operation):
    @wraps(operation)
    def invoke(*args):
        _require_network()
        try:
            return operation(*args)
        except TimeoutError as error:
            raise _CodedError("network_timeout", "The network operation timed out.") from error
        except (OSError, EOFError) as error:
            raise _CodedError("network_error", str(error)) from error
    return invoke


def _url_parse(url):
    if not isinstance(url, str):
        raise TypeError("Expected a URL as text.")
    parts = urlsplit(url)
    return {"scheme": parts.scheme, "host": parts.hostname, "port": parts.port,
            "path": parts.path, "query": parts.query, "fragment": parts.fragment}


def _url_encode(text):
    from urllib.parse import quote

    if not isinstance(text, str):
        raise TypeError("Expected text to encode.")
    return quote(text, safe="")


@_net_errors
def _http_request(method, url, body=None, headers=None, timeout=5):
    from http.client import HTTPConnection, HTTPException, HTTPSConnection

    if not isinstance(method, str) or method not in ("GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"):
        raise ValueError("Use GET, HEAD, POST, PUT, PATCH, or DELETE.")
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or not parts.hostname or parts.username is not None:
        raise ValueError("Expected an HTTP or HTTPS URL without credentials.")
    if body is not None and not isinstance(body, str):
        raise TypeError("An HTTP request body must be text.")
    if headers is None:
        headers = {}
    if not isinstance(headers, dict) or any(not isinstance(key, str) or not isinstance(value, str)
                                            for key, value in headers.items()):
        raise TypeError("HTTP headers must be a dictionary of strings.")
    connection_class = HTTPSConnection if parts.scheme == "https" else HTTPConnection
    connection = connection_class(parts.hostname, parts.port, timeout=_wait_seconds(timeout))
    target = parts.path or "/"
    if parts.query:
        target += "?" + parts.query
    try:
        connection.request(method, target, None if body is None else body.encode("utf-8"), headers)
        with connection.getresponse() as response:
            data = response.read(1_048_577)
            if len(data) > 1_048_576:
                raise _CodedError("response_too_large", "HTTP responses are limited to one MiB.")
            return {"status": response.status, "headers": dict(response.getheaders()), "bytes": list(data)}
    except HTTPException as error:
        raise _CodedError("network_error", str(error)) from error
    finally:
        connection.close()


class _Socket:
    _nexpro_type = "socket"

    def __init__(self, socket, listening=False):
        from threading import Lock

        self.socket = socket
        self.listening = listening
        self.send_lock = Lock()
        self.receive_lock = Lock()


def _network_socket(handle, listening=False):
    if not isinstance(handle, _Socket) or handle.listening != listening:
        raise TypeError("Expected a listening socket." if listening else "Expected a connected socket.")
    return handle.socket


@_net_errors
def _tcp_connect(host, port, timeout=5):
    from socket import create_connection

    return _Socket(create_connection((host, port), timeout=_wait_seconds(timeout)))


@_net_errors
def _tcp_listen(port=0, timeout=5):
    from socket import AF_INET, SOCK_STREAM, socket

    server = socket(AF_INET, SOCK_STREAM)
    try:
        server.bind(("127.0.0.1", port))
        server.listen(16)
        server.settimeout(_wait_seconds(timeout))
    except (OSError, TypeError, ValueError, OverflowError):
        server.close()
        raise
    return _Socket(server, listening=True)


@_net_errors
def _tcp_accept(handle):
    server = _network_socket(handle, listening=True)
    with handle.receive_lock:
        client, _ = server.accept()
    client.settimeout(server.gettimeout())
    return _Socket(client)


@_net_errors
def _tcp_port(handle):
    return _network_socket(handle, listening=True).getsockname()[1]


@_net_errors
def _tcp_send(handle, message):
    stream = _network_socket(handle)
    if not isinstance(message, str):
        raise TypeError("A network message must be text.")
    data = message.encode("utf-8")
    if len(data) > 1_048_576:
        raise ValueError("Messages are limited to one MiB.")
    with handle.send_lock:
        try:
            stream.sendall(len(data).to_bytes(4, "big") + data)
        except OSError:
            stream.close()
            raise


def _read_socket(stream, count, allow_eof=False):
    data = bytearray()
    while len(data) < count:
        part = stream.recv(count - len(data))
        if not part:
            if allow_eof and not data:
                return None
            raise EOFError("The peer disconnected in the middle of a message.")
        data.extend(part)
    return data


@_net_errors
def _tcp_receive(handle):
    stream = _network_socket(handle)
    with handle.receive_lock:
        try:
            header = _read_socket(stream, 4, allow_eof=True)
            if header is None:
                return None
            count = int.from_bytes(header, "big")
            if count > 1_048_576:
                raise _CodedError("message_too_large", "Messages are limited to one MiB.")
            return _read_socket(stream, count).decode("utf-8")
        except (OSError, EOFError, ValueError):
            stream.close()
            raise


@_net_errors
def _tcp_close(handle):
    if not isinstance(handle, _Socket):
        raise TypeError("Expected a socket.")
    handle.socket.close()


HOST_MODULES["std/net"] = {
    "parse_url": _url_parse, "encode_url": _url_encode, "request": _http_request,
    "connect": _tcp_connect, "listen": _tcp_listen, "accept": _tcp_accept,
    "port": _tcp_port, "send": _tcp_send, "receive": _tcp_receive, "close": _tcp_close,
}


# NexPro Database Connectivity

def _ndbc_connect(driver, options=None):
    if driver == "sqlite":
        return _sqlite_connect(":memory:" if options is None else options)
    if driver == "mysql":
        return _mysql_connect(options)
    raise ValueError("Choose the sqlite or mysql NDBC driver.")


class _NdbcPool:
    _nexpro_type = "database_pool"

    def __init__(self, driver, options=None, capacity=4):
        from threading import current_thread

        if type(capacity) is not int or not 1 <= capacity <= 16:
            raise ValueError("Database pool capacity must be between 1 and 16.")
        if driver not in ("sqlite", "mysql"):
            raise ValueError("Choose the sqlite or mysql NDBC driver.")
        if driver == "sqlite" and options in (None, ":memory:") and capacity != 1:
            raise ValueError("An in-memory SQLite pool requires capacity 1.")
        # Resolve and validate the capability now. Capture only the connection
        # settings, so each subsequent checkout still needs the same grant.
        if driver == "sqlite":
            _host_path("." if options in (None, ":memory:") else options)
        else:
            _require_network()
        self.driver = driver
        self.options = dict(options) if isinstance(options, dict) else options
        self.capability = _HOST.get()
        self.capacity = capacity
        self.owner = current_thread()
        self.idle = []
        self.leased = set()
        self.closed = False


class _NdbcLease:
    _nexpro_type = "database_lease"

    def __init__(self, pool, database):
        self.pool = pool
        self.database = database
        self.closed = False
        self.cursors = set()


def _check_pool(pool):
    from threading import current_thread

    if not isinstance(pool, _NdbcPool):
        raise TypeError("Expected an NDBC connection pool.")
    if pool.owner is not current_thread():
        raise _CodedError("database_thread", "Use the pool from the thread that created it.")
    if pool.capability != _HOST.get():
        raise _CodedError("permission_denied", "Use the same host capabilities that created the pool.")


def _ndbc_acquire(pool):
    _check_pool(pool)
    if pool.closed:
        raise _CodedError("pool_closed", "The database pool is closed.")
    if len(pool.leased) == pool.capacity:
        raise _CodedError("pool_full", "The database pool is at capacity.")
    database = pool.idle.pop() if pool.idle else _ndbc_connect(pool.driver, pool.options)
    lease = _NdbcLease(pool, database)
    pool.leased.add(lease)
    return lease


def _ndbc_database(handle):
    if isinstance(handle, _NdbcLease):
        _check_pool(handle.pool)
        if handle.closed:
            raise _CodedError("database_closed", "The database lease has been released.")
        return handle.database
    if not isinstance(handle, _Database):
        raise TypeError("Expected an NDBC connection or lease.")
    return handle


def _ndbc_release(lease):
    if not isinstance(lease, _NdbcLease):
        raise TypeError("Expected an NDBC connection lease.")
    pool = lease.pool
    _check_pool(pool)
    if lease.closed:
        return
    try:
        for cursor in tuple(lease.cursors):
            _ndbc_cursor_close(cursor)
        _sql_rollback(lease.database)
    except (TypeError, ValueError):
        _sql_close(lease.database)
        raise
    else:
        pool.idle.append(lease.database)
    finally:
        lease.closed = True
        pool.leased.remove(lease)


def _ndbc_pool_close(pool):
    _check_pool(pool)
    if pool.leased:
        raise _CodedError("pool_in_use", "Release leased connections before closing the pool.")
    pool.closed = True
    while pool.idle:
        _sql_close(pool.idle.pop())


def _ndbc_translation(sql):
    # Common positional placeholders remain literal inside quotes and
    # comments, and percent signs are escaped for PyMySQL's interpolation.
    import re

    tokens = re.compile(r"""'(?:''|[^'])*'|"(?:""|[^"])*"|`(?:``|[^`])*`|--[^\r\n]*|/\*[\s\S]*?\*/|\?|['"`#]""")
    if "\\" in sql:
        raise ValueError("Use SQL parameters for values containing backslashes.")
    position = 0
    pieces = []
    for match in tokens.finditer(sql):
        text = match.group()
        if text in ("'", '"', "`", "#"):
            raise ValueError("Use portable SQL quoting and -- or /* */ comments.")
        pieces.append(sql[position:match.start()].replace("%", "%%"))
        pieces.append("%s" if text == "?" else text.replace("%", "%%"))
        position = match.end()
    pieces.append(sql[position:].replace("%", "%%"))
    return "".join(pieces)


def _ndbc_statement(database, sql, parameters):
    if not isinstance(sql, str) or (parameters is not None and not isinstance(parameters, list)):
        raise TypeError("Use SQL text and a list of positional parameters.")
    return _ndbc_translation(sql) if database.driver == "mysql" and parameters is not None else sql


def _ndbc_execute(handle, sql, parameters=None):
    database = _ndbc_database(handle)
    return _sql_execute(database, _ndbc_statement(database, sql, parameters), parameters)


class _NdbcCursor:
    _nexpro_type = "database_cursor"

    def __init__(self, handle, cursor):
        self.handle = handle
        self.cursor = cursor
        self.names = [column[0] for column in cursor.description]
        if len(self.names) != len(set(self.names)):
            raise _CodedError("database_error", "Use unique column labels in query results.")
        self.closed = False
        if isinstance(handle, _NdbcLease):
            handle.cursors.add(self)


def _ndbc_query(handle, sql, parameters=None):
    database = _ndbc_database(handle)
    sql = _ndbc_statement(database, sql, parameters)
    if parameters is not None and any(value is not None and type(value) not in (str, int, float, bool)
                                      for value in parameters):
        raise TypeError("SQL parameters must be text, a number, a boolean, or null.")
    cursor = database.connection.cursor()
    try:
        if parameters is None:
            cursor.execute(sql)
        else:
            cursor.execute(sql, parameters)
        if cursor.description is None:
            raise _CodedError("database_error", "A query cursor requires a result set.")
        return _NdbcCursor(handle, cursor)
    except database.errors as error:
        cursor.close()
        raise _CodedError("database_error", str(error)) from error
    except (TypeError, ValueError):
        cursor.close()
        raise


def _ndbc_checked_cursor(result):
    if not isinstance(result, _NdbcCursor):
        raise TypeError("Expected an NDBC result cursor.")
    if result.closed:
        raise _CodedError("database_closed", "The result cursor is closed.")
    return _ndbc_database(result.handle)


def _ndbc_next(result):
    database = _ndbc_checked_cursor(result)
    try:
        row = result.cursor.fetchone()
    except database.errors as error:
        raise _CodedError("database_error", str(error)) from error
    return None if row is None else dict(zip(result.names, row))


def _ndbc_columns(result):
    _ndbc_checked_cursor(result)
    return list(result.names)


def _ndbc_cursor_close(result):
    if isinstance(result, _NdbcCursor) and result.closed:
        return
    database = _ndbc_checked_cursor(result)
    try:
        result.cursor.close()
    except database.errors as error:
        raise _CodedError("database_error", str(error)) from error
    finally:
        result.closed = True
        if isinstance(result.handle, _NdbcLease):
            result.handle.cursors.discard(result)


def _ndbc_close(handle):
    if isinstance(handle, _NdbcLease):
        _ndbc_release(handle)
    else:
        _sql_close(_ndbc_database(handle))


HOST_MODULES["std/ndbc"] = {
    "connect": _ndbc_connect, "execute": _ndbc_execute, "query": _ndbc_query,
    "next": _ndbc_next, "columns": _ndbc_columns, "close_cursor": _ndbc_cursor_close,
    "begin": lambda handle: _sql_begin(_ndbc_database(handle)),
    "commit": lambda handle: _sql_commit(_ndbc_database(handle)),
    "rollback": lambda handle: _sql_rollback(_ndbc_database(handle)),
    "close": _ndbc_close, "pool": _NdbcPool, "acquire": _ndbc_acquire, "release": _ndbc_release,
    "close_pool": _ndbc_pool_close,
}


# Server application utilities

def _request_cookies(header):
    from http.cookies import CookieError, SimpleCookie

    if header is None:
        return {}
    if not isinstance(header, str) or len(header) > 8192:
        return {}
    values = SimpleCookie()
    try:
        values.load(header)
    except CookieError:
        return {}
    return {name: morsel.value for name, morsel in values.items()}


def _set_response_cookie(response, name, value, max_age=1800, secure=False):
    import re
    from http.cookies import SimpleCookie

    if (not isinstance(response, _Response) or not isinstance(name, str)
            or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", name)
            or not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{0,256}", value)
            or type(max_age) is not int or not 0 <= max_age <= 86400 or type(secure) is not bool):
        raise ValueError("Expected a response, cookie name, token, and valid cookie options.")
    jar = SimpleCookie()
    jar[name] = value
    cookie = jar[name]
    cookie["path"] = "/"
    cookie["max-age"] = max_age
    cookie["httponly"] = True
    cookie["samesite"] = "Strict"
    cookie["secure"] = secure
    response.headers["Set-Cookie"] = cookie.OutputString()
    response.headers["Cache-Control"] = "no-store"
    return response


class _SessionStore:
    _nexpro_type = "session_store"

    def __init__(self, seconds=1800, capacity=256):
        from threading import Lock

        if type(seconds) is not int or not 1 <= seconds <= 86400 or type(capacity) is not int or not 1 <= capacity <= 4096:
            raise ValueError("Invalid session lifetime or capacity.")
        self.seconds = seconds
        self.capacity = capacity
        self.tokens = {}
        self.lock = Lock()


def _session_store(store):
    if not isinstance(store, _SessionStore):
        raise TypeError("Expected a session store.")
    return store


def _session_create(store, value):
    import json
    from secrets import token_urlsafe
    from time import monotonic

    store = _session_store(store)
    data = json.dumps(value, allow_nan=False)
    if len(data.encode("utf-8")) > 8192:
        raise ValueError("Session data is limited to eight KiB.")
    token, csrf = token_urlsafe(32), token_urlsafe(32)
    with store.lock:
        now = monotonic()
        store.tokens = {key: entry for key, entry in store.tokens.items() if entry[0] > now}
        if len(store.tokens) >= store.capacity:
            raise _CodedError("session_capacity", "The session store is full.")
        store.tokens[token] = (now + store.seconds, csrf, data)
    return {"token": token, "csrf": csrf}


def _session_get(store, token):
    import json
    from time import monotonic

    store = _session_store(store)
    if not isinstance(token, str):
        return None
    with store.lock:
        entry = store.tokens.get(token)
        if entry is None:
            return None
        deadline, csrf, data = entry
        if deadline <= monotonic():
            store.tokens.pop(token)
            return None
    return {"csrf": csrf, "data": json.loads(data)}


def _session_remove(store, token):
    store = _session_store(store)
    if isinstance(token, str):
        with store.lock:
            store.tokens.pop(token, None)


def _session_verify(store, token, expected):
    from secrets import compare_digest

    session = _session_get(store, token)
    return bool(session and isinstance(expected, str) and expected.isascii()
                and compare_digest(session["csrf"], expected))


def _password_hash(password):
    from hashlib import pbkdf2_hmac
    from secrets import token_bytes

    if not isinstance(password, str) or not 1 <= len(password) <= 1024:
        raise ValueError("Expected a password of 1–1024 characters.")
    salt = token_bytes(16)
    digest = pbkdf2_hmac("sha256", password.encode(), salt, 600_000)
    return f"pbkdf2-sha256${salt.hex()}${digest.hex()}"


def _password_verify(password, encoded):
    import re
    from hashlib import pbkdf2_hmac
    from secrets import compare_digest

    if not isinstance(password, str) or not 1 <= len(password) <= 1024 or not isinstance(encoded, str):
        return False
    match = re.fullmatch(r"pbkdf2-sha256\$([0-9a-f]{32})\$([0-9a-f]{64})", encoded)
    if not match:
        return False
    salt, expected = match.groups()
    digest = pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 600_000)
    return compare_digest(digest, bytes.fromhex(expected))


class _Upload:
    _nexpro_type = "upload"

    def __init__(self, name, content_type, content):
        self.name = name
        self.content_type = content_type
        self.content = content


def _parse_uploads(content_type, raw):
    import re
    from email import policy
    from email.parser import BytesParser

    if not isinstance(content_type, str) or not content_type.isascii() or "\r" in content_type or "\n" in content_type:
        raise ValueError("Invalid multipart Content-Type.")
    message = BytesParser(policy=policy.default).parsebytes(
        b"Content-Type: " + content_type.encode("ascii") + b"\r\n\r\n" + raw,
    )
    if (message.get_content_type() != "multipart/form-data"
            or not message.is_multipart() or message.defects
            or not re.fullmatch(r"[A-Za-z0-9'()+_,./:=? -]{1,70}", message.get_boundary() or "")):
        raise ValueError("Invalid multipart body.")
    fields, uploads = {}, {}
    for index, part in enumerate(message.iter_parts()):
        if (index >= 32 or part.is_multipart() or part.defects
                or part.get_content_disposition() != "form-data"
                or part.get("Content-Transfer-Encoding") not in (None, "binary", "8bit")):
            raise ValueError("Invalid multipart part.")
        key = part.get_param("name", header="content-disposition")
        if not isinstance(key, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", key):
            raise ValueError("Invalid multipart field name.")
        value = part.get_payload(decode=True)
        if not isinstance(value, bytes):
            raise ValueError("Invalid multipart payload.")
        name = part.get_filename()
        if name is None:
            fields.setdefault(key, []).append(value.decode("utf-8"))
        else:
            uploads.setdefault(key, []).append(_Upload(name, part.get_content_type(), value))
    return fields, uploads


def _upload_info(handle):
    if not isinstance(handle, _Upload):
        raise TypeError("Expected an upload handle.")
    return {"name": handle.name, "content_type": handle.content_type, "size": len(handle.content)}


def _exclusive_bytes(path, content):
    # Publish a fully written file without replacing an existing destination.
    import os
    from tempfile import NamedTemporaryFile

    destination = _host_path(path)
    if (_HOST.get()[0] / path).is_symlink():
        raise FileExistsError(path)
    temporary = None
    try:
        with NamedTemporaryFile(dir=destination.parent, delete=False) as file:
            temporary = Path(file.name)
            file.write(content)
        os.link(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return len(content)


@_io_error
def _upload_save(handle, destination):
    _upload_info(handle)
    return _exclusive_bytes(destination, handle.content)


@_io_error
def _file_remove(name):
    _host_path(name)
    path = _HOST.get()[0] / name
    path.unlink()


@_io_error
def _download(url, destination, timeout=5):
    _host_path(destination)
    result = _http_request("GET", url, None, None, timeout)
    if result["status"] != 200:
        raise _CodedError("download_status", f"Expected HTTP 200, received {result['status']}.")
    return _exclusive_bytes(destination, bytes(result["bytes"]))


@_io_error
def _file_attachment(name, filename):
    import re

    if not isinstance(filename, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}", filename):
        raise ValueError("Use a simple download filename.")
    with _host_path(name).open("rb") as file:
        data = file.read(_HTTP_LIMIT + 1)
    if len(data) > _HTTP_LIMIT:
        return _http_json({"error": "attachment_too_large"}, 413)
    result = _Response(data, 200, "application/octet-stream")
    result.headers["Content-Disposition"] = f'attachment; filename="{filename}"'
    return result


HOST_MODULES["std/http"].update({"cookie": _set_response_cookie, "attachment": _file_attachment})
HOST_MODULES["std/stream_file"]["remove"] = _file_remove
HOST_MODULES["std/net"]["download"] = _download
HOST_MODULES["std/session"] = {
    "store": _SessionStore, "create": _session_create, "get": _session_get,
    "remove": _session_remove, "verify_csrf": _session_verify,
    "hash_password": _password_hash, "verify_password": _password_verify,
}
HOST_MODULES["std/upload"] = {"info": _upload_info, "save": _upload_save}


# Task composition

def _task_group(tasks):
    if not isinstance(tasks, list) or not tasks or len(tasks) > 256:
        raise ValueError("Expected between one and 256 tasks.")
    if any(not isinstance(task, _Task) for task in tasks):
        raise TypeError("Expected task handles.")
    return [task.future for task in tasks]


def _task_wait(futures, finished, timeout):
    timeout = _wait_seconds(timeout)
    with _TASK_SIGNAL:
        return _TASK_SIGNAL.wait_for(lambda: finished(future.done() for future in futures), timeout)


def _task_all(tasks, timeout=10):
    futures = _task_group(tasks)
    if not _task_wait(futures, all, timeout):
        raise _CodedError("task_timeout", "The task group did not finish before the deadline.")
    return [_task_result(task, 0) for task in tasks]


def _task_race(tasks, timeout=10):
    futures = _task_group(tasks)
    _task_wait(futures, any, timeout)
    for index, (task, future) in enumerate(zip(tasks, futures)):
        if future.done():
            return {"index": index, "value": _task_result(task, 0)}
    raise _CodedError("task_timeout", "No task finished before the deadline.")


def _task_after(pool, seconds, function, arguments=None):
    function = _callback(function)
    seconds = _wait_seconds(seconds)
    arguments = _task_arguments(arguments)

    def delayed(args, named):
        if _TASK_CANCEL.get().wait(seconds):
            raise _CodedError("task_cancelled", "The timer was cancelled.")
        return function(*args)

    return _task_start(pool, _FunctionValue("timer", delayed), arguments)


def _task_io(pool, function, arguments):
    def invoke(args, named):
        return function(*args)

    return _task_start(pool, _FunctionValue("task_io", invoke), arguments)


def _task_receive_socket(pool, socket):
    _require_network()
    _network_socket(socket)
    return _task_io(pool, _tcp_receive, [socket])


def _task_http(pool, method, url, body=None, headers=None, timeout=5):
    _require_network()
    return _task_io(pool, _http_request, [method, url, body, headers, timeout])


HOST_MODULES["std/task"].update({
    "after": _task_after, "all": _task_all, "race": _task_race,
    "receive_socket": _task_receive_socket, "http": _task_http,
})

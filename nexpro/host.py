"""Phase 2 standard modules and explicit host capabilities."""

from contextvars import ContextVar
from functools import wraps
from pathlib import Path, PureWindowsPath
from urllib.parse import urlsplit

from nexpro.standard import _CodedError, _FunctionValue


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


def _http_dispatch(app, method, target, value=None, form=None):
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
                          "json": value, "form": form or {}})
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
            try:
                if response.content_type.startswith("application/json"):
                    body = json.dumps(response.value, ensure_ascii=False, allow_nan=False).encode("utf-8")
                else:
                    body = response.value.encode("utf-8")
            except (ValueError, TypeError, UnicodeError):
                response = _http_json({"error": "invalid_response"}, 500)
                body = b'{"error":"invalid_response"}'
            if response.status in (204, 205, 304):
                body = b""
            self.send_response(response.status)
            self.send_header("Content-Type", response.content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            for name, header in response.headers.items():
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
                return None, None
            content_type = self.headers.get_content_type()
            if content_type not in ("application/json", "application/x-www-form-urlencoded"):
                return _http_json({"error": "unsupported_media_type"}, 415)

            def invalid_constant(value):
                raise ValueError("Invalid JSON constant.")

            try:
                raw = self.rfile.read(length)
                if len(raw) != length:
                    raise ValueError("Incomplete request body.")
                text = raw.decode("utf-8")
                if content_type == "application/json":
                    return json.loads(text, parse_constant=invalid_constant), None
                return None, parse_qs(text, keep_blank_values=True, max_num_fields=200)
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
                response = _http_dispatch(app, self.command, self.path, *body)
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
                 "html": _http_html, "response_data": _http_response_data, "serve": _http_serve},
}

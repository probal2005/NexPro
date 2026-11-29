"""Execution parity for local runtime modules."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from threading import Thread

import pytest

from nexpro.cli import main
from nexpro.host import _ndbc_translation


EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "application-runtime"


def twice(tmp_path, source, flags=(), args=(), stdin=""):
    compiled = tmp_path / "runtime.py"
    assert main(["check", "--types", str(source)]) == 0
    assert main(["compile", str(source), "-o", str(compiled)]) == 0
    commands = ([sys.executable, "-m", "nexpro.cli", "run", str(source)],
                [sys.executable, str(compiled)])
    outputs = []
    for command in commands:
        result = subprocess.run([*command, *flags, "--", *args], input=stdin, text=True,
                                encoding="utf-8", capture_output=True, timeout=25)
        assert result.returncode == 0, result.stderr
        outputs.append(result.stdout)
    assert outputs[0] == outputs[1]
    return outputs[0]


def program(tmp_path, source):
    path = tmp_path / "test.pa"
    path.write_text(source, encoding="utf-8")
    return path


def test_file_stream_and_permissions(tmp_path):
    source = program(tmp_path, '''import "std/stream_file" as files
try
    invalid = files.open("../secret", "r")
catch (error)
    say error["code"]
end
out = files.open("copy.bin", "wb")
try
    assert files.write(out, [0, 90, 255]) == 3
    files.flush(out)
finally
    files.close(out)
end
reader = files.open("copy.bin", "rb")
try
    assert files.read(reader, 2) == [0, 90]
    assert files.read(reader, 2) == [255]
    assert files.read(reader, 2) == []
finally
    files.close(reader)
end
''')
    assert twice(tmp_path, source, ["--io-root", str(tmp_path)]) == "permission_denied\n"
    assert (tmp_path / "copy.bin").read_bytes() == bytes([0, 90, 255])


def test_workers_lock_channels_and_cancellation(tmp_path):
    source = program(tmp_path, '''import "std/task" as worker
import "std/sync" as sync

count = 0

function increment_once()
    global count = count + 1
end

function advance(guard, iterations)
    for i in range(iterations)
        sync.with_lock(guard, increment_once)
    end
end

function await_cancel(channel)
    worker.receive(channel)
    return worker.cancelled()
end

function hold(entered, unblock)
    worker.send(entered, "locked")
    worker.receive(unblock)
end

function inside()
    pass
end

function hold_lock(guard, entered, unblock)
    sync.with_lock(guard, hold, [entered, unblock])
end

function cancellable(started, stop)
    worker.send(started, "ready")
    return await_cancel(stop)
end

guard = sync.lock(true)
pool = worker.pool(3)
try
    first = worker.start(pool, advance, [guard, 40])
    second = worker.start(pool, advance, [guard, 60])
    worker.result(first)
    worker.result(second)
    say count
    entered = worker.channel(1)
    unblock = worker.channel(1)
    waiting = worker.start(pool, hold_lock, [guard, entered, unblock])
    assert worker.receive(entered) == "locked"
    try
        sync.with_lock(guard, inside, [], 0)
    catch (error)
        say error["code"]
    finally
        worker.send(unblock, "release")
        worker.result(waiting)
    end
finally
    worker.close(pool)
end
pool = worker.pool(1)
try
    stop = worker.channel(1)
    started = worker.channel(1)
    job = worker.start(pool, cancellable, [started, stop])
    worker.receive(started)
    assert not worker.cancel(job)
    worker.send(stop, "release")
    say worker.result(job)
finally
    worker.close(pool)
end
''')
    assert twice(tmp_path, source) == "100\nlock_timeout\ntrue\n"


def test_snake_and_chat(tmp_path):
    snake = json.loads(twice(tmp_path, EXAMPLES / "snake.pa", stdin="right down down down\n"))
    assert snake["score"] == 3
    assert snake["status"] == "wall"
    assert twice(tmp_path, EXAMPLES / "chat.pa", ["--allow-network"]) == "First: Hello\nSecond: Hi\n"


def test_http_request_and_url_components(tmp_path):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"hi")

        def log_message(self, *_):
            pass

    source = program(tmp_path, '''import "std/system" as shell
import "std/net" as net
url = shell.args()[0]
assert net.parse_url(url)["path"] == "/report"
assert net.encode_url("a b") == "a%20b"
try
    response = net.request("GET", url)
    say response["status"]
    assert response["bytes"] == [104, 105]
catch (error)
    say error["code"]
end
''')
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            args = [f"http://127.0.0.1:{server.server_port}/report"]
            assert twice(tmp_path, source, args=args) == "permission_denied\n"
            assert twice(tmp_path, source, ["--allow-network"], args) == "200\n"
        finally:
            server.shutdown()
            thread.join()


def test_ndbc_reclaims_cursor_and_rolls_back_lease(tmp_path):
    source = program(tmp_path, '''import "std/ndbc" as db
pool = db.pool("sqlite", ":memory:", 1)
first = db.acquire(pool)
db.execute(first, "CREATE TABLE item (name TEXT)")
db.begin(first)
db.execute(first, "INSERT INTO item VALUES (?)", ["temporary"])
cursor = db.query(first, "SELECT name FROM item")
assert db.next(cursor)["name"] == "temporary"
try
    db.acquire(pool)
catch (error)
    say error["code"]
end
db.release(first)
try
    db.next(cursor)
catch (error)
    say error["code"]
end
second = db.acquire(pool)
say len(db.execute(second, "SELECT name FROM item"))
db.release(second)
db.close_pool(pool)
''')
    assert twice(tmp_path, source, ["--io-root", str(tmp_path)]) == "pool_full\ndatabase_closed\n0\n"
    assert twice(tmp_path, EXAMPLES / "orders.pa", ["--io-root", str(tmp_path)]) == "title\nNotebook\nnull\n"


def test_mysql_placeholder_translation_preserves_literals_and_comments():
    sql = "SELECT '?' AS q, ? AS value, '100%' AS label /* ? */"
    assert _ndbc_translation(sql) == "SELECT '?' AS q, %s AS value, '100%%' AS label /* ? */"


@pytest.mark.skipif(importlib.util.find_spec("cv2") is None or importlib.util.find_spec("PIL") is None,
                    reason="Vision extra is optional")
def test_face_adapter_local_image(tmp_path):
    from PIL import Image

    Image.new("RGB", (120, 120), "white").save(tmp_path / "blank.png")
    output = twice(tmp_path, EXAMPLES / "faces.pa", ["--io-root", str(tmp_path), "--allow-python"], ["blank.png"])
    assert json.loads(output) == []

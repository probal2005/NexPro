"""Advanced task, binary, locale and plugin contracts."""

from pathlib import Path
import queue
import socket
import subprocess
import sys
from threading import Thread

from nexpro.cli import main
from test_phase_two import serving


EXAMPLES = Path(__file__).resolve().parents[1] / "examples" / "advanced-runtime"
SERVER_APPS = EXAMPLES.parent / "server-apps"


def commands(source, compiled):
    assert main(["check", "--types", str(source)]) == 0
    assert main(["compile", str(source), "-o", str(compiled)]) == 0
    return ([sys.executable, "-u", "-m", "nexpro.cli", "run", str(source)],
            [sys.executable, "-u", "-I", "-S", str(compiled)])


def run_both(tmp_path, source, args=()):
    output = []
    for command in commands(source, tmp_path / "generated.py"):
        result = subprocess.run([*command, *args], capture_output=True, encoding="utf-8", timeout=15)
        assert result.returncode == 0, result.stderr
        output.append(result.stdout)
    assert output[0] == output[1]
    return output[0]


def test_binary_and_locale_exactness_in_both_modes(tmp_path):
    assert run_both(tmp_path, EXAMPLES / "binary-demo.pa") == (
        "9,007,199,254,740,993\n৯,০০,৭১,৯৯,২৫,৪৭,৪০,৯৯৩\n256\n"
    )
    source = tmp_path / "bounds.pa"
    source.write_text('''import "std/binary" as binary
bytes = binary.buffer([0, 0])
view = binary.view(bytes, "i16")
view[0] = -2
assert binary.bytes(bytes) == [255, 254]
try
    view[0] = 50000
catch (error)
    say view[0]
end
''', encoding="utf-8")
    assert run_both(tmp_path, source) == "-2\n"


def test_timers_events_and_cancellation_in_both_modes(tmp_path):
    source = tmp_path / "timers.pa"
    source.write_text('''import "std/task" as tasks
import "std/events" as events

function label(value: string) -> string
    return value
end

pool = tasks.pool(3)
try
    queued = tasks.after(pool, 10, label, ["slow"])
    first = tasks.after(pool, 0, label, ["first"])
    second = tasks.after(pool, 0, label, ["second"])
    winner = tasks.race([queued, first], 2)
    assert winner["index"] == 1 and winner["value"] == "first"
    assert tasks.all([second, first], 2) == ["second", "first"]
    try
        tasks.result(queued, 0)
    catch (error)
        say error["code"]
    end
    tasks.cancel(queued)
    try
        tasks.result(queued, 2)
    catch (error)
        say error["code"]
    end
finally
    tasks.close(pool)
end
emitter = events.new()
id = events.on(emitter, "notice", label)
events.on(emitter, "notice", |value| upper(value))
say events.emit(emitter, "notice", "hello")
assert events.off(emitter, id)
say events.emit(emitter, "notice", "hello")
''', encoding="utf-8")
    assert run_both(tmp_path, source) == "task_timeout\ntask_cancelled\n['hello', 'HELLO']\n['HELLO']\n"


def send_frame(peer, value):
    data = value.encode("utf-8")
    peer.sendall(len(data).to_bytes(4, "big") + data)


def receive_frame(stream):
    length = int.from_bytes(stream.read(4), "big")
    return stream.read(length).decode("utf-8")


def test_group_chat_broadcast_order_and_disconnect(tmp_path):
    for command in commands(EXAMPLES / "group-chat.pa", tmp_path / "chat.py"):
        process = subprocess.Popen([*command, "--allow-network", "--", "3"], text=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        lines = queue.Queue()
        reader = Thread(target=lambda: lines.put(process.stdout.readline()), daemon=True)
        reader.start()
        peers, streams = [], []
        try:
            line = lines.get(timeout=10).strip()
            assert line.startswith("Group chat listening on 127.0.0.1:"), line
            port = int(line.rsplit(":", 1)[-1])
            for _ in range(3):
                peer = socket.create_connection(("127.0.0.1", port), timeout=5)
                peers.append(peer)
                streams.append(peer.makefile("rb"))
            send_frame(peers[0], "Ada: first")
            assert [receive_frame(stream) for stream in streams] == ["1: Ada: first"] * 3
            send_frame(peers[1], "Mira: second")
            assert [receive_frame(stream) for stream in streams] == ["2: Mira: second"] * 3
            streams.pop(0).close()
            peers.pop(0).close()
            assert [receive_frame(stream) for stream in streams] == ["A participant left."] * 2
            send_frame(peers[0], "Mira: still here")
            assert [receive_frame(stream) for stream in streams] == ["3: Mira: still here"] * 2
            for stream, peer in zip(streams, peers):
                stream.close()
                peer.close()
            _, errors = process.communicate(timeout=10)
            assert process.returncode == 0, errors
        finally:
            for stream, peer in zip(streams, peers):
                stream.close()
                peer.close()
            if process.poll() is None:
                process.kill()
                process.communicate(timeout=10)
            reader.join(timeout=1)


def test_worker_http_preserves_host_grants(tmp_path):
    source = tmp_path / "request.pa"
    source.write_text('''import "std/task" as tasks
import "std/system" as system
pool = tasks.pool(1)
try
    work = tasks.http(pool, "GET", system.args()[0])
    say tasks.result(work)["status"]
finally
    tasks.close(pool)
end
''', encoding="utf-8")
    (tmp_path / "handout.pdf").write_bytes(b"%PDF-1.4\n")
    command = [sys.executable, "-m", "nexpro.cli", "run", str(SERVER_APPS / "pdf-download.pa")]
    with serving(command, tmp_path) as base:
        assert run_both(tmp_path, source, ["--allow-network", "--", base + "/handout"]) == "200\n"


def test_reports_and_plugin_dispatch(tmp_path):
    assert "RuntimeSection" in run_both(tmp_path, EXAMPLES / "doc-generator.pa")
    assert 'lang="bn-BD"' in run_both(tmp_path, EXAMPLES / "dashboard.pa")
    report = run_both(tmp_path, EXAMPLES / "tracker.pa", ["--io-root", str(EXAMPLES)])
    assert report.count("<tr>") == 9
    assert "103,802,702" in report and "Johns Hopkins University" in report


def test_worker_socket_and_public_plugin_access(tmp_path):
    source = tmp_path / "bounded.pa"
    source.write_text('''import "std/net" as net
import "std/task" as tasks
import "std/reflect" as reflect

interface Plugin
    method render() -> string
end
class Example implements Plugin
    function init(self)
        self._private = "secret"
        self.label = "public"
    end
    function render(self) -> string
        return self.label
    end
    function extra(self) -> string
        return "optional"
    end
end
plugin = Example()
assert reflect.describe(plugin)["fields"] == ["label"]
assert reflect.invoke(plugin, Plugin, "render") == "public"
try
    reflect.invoke(plugin, Plugin, "extra")
catch (error)
    say "interface restricted"
end

pool = tasks.pool(1)
server = net.listen()
client = net.connect("127.0.0.1", net.port(server))
peer = net.accept(server)
try
    pending = tasks.receive_socket(pool, peer)
    net.send(client, "hello")
    say tasks.result(pending)
finally
    net.close(client)
    net.close(peer)
    net.close(server)
    tasks.close(pool)
end
''', encoding="utf-8")
    assert run_both(tmp_path, source, ["--allow-network"]) == "interface restricted\nhello\n"

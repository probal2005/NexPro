<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Advanced runtime capstones

Use NexPro 13.0 or later. Run the following commands from the repository root.

## Reports and plugins

```sh
nexpro run examples/advanced-runtime/binary-demo.pa
nexpro run examples/advanced-runtime/dashboard.pa > dashboard.html
nexpro run examples/advanced-runtime/doc-generator.pa > documentation.html
nexpro run examples/advanced-runtime/tracker.pa --io-root examples/advanced-runtime > tracker.html
cp examples/advanced-runtime/reports.css .
```

Open the HTML in your browser. The dashboard uses the same exact integer,
decimal and date values in two locales. The documentation generator uses
the exported [PageSection contract](contract.pa) and [two plugins](sections.pa).
The tracker is a historical teaching example. See [dataset provenance](DATA.md).

## Group Chat

Start the loopback server, using a terminal to see its announced port.

```sh
nexpro run examples/advanced-runtime/group-chat.pa --allow-network -- 3
```

Open three other terminals. Substitute the announced port.

```sh
nexpro run examples/advanced-runtime/chat-client.pa --allow-network -- PORT 3 Ada "Hello from Ada"
nexpro run examples/advanced-runtime/chat-client.pa --allow-network -- PORT 3 Mira "Hello from Mira"
nexpro run examples/advanced-runtime/chat-client.pa --allow-network -- PORT 3 Riya "Hello from Riya"
```

The room waits for its configured participants, then broadcasts numbered
messages to them. Each client reads the configured number of messages and
disconnects. The server broadcasts a notice when a peer leaves and exits
after the last peer leaves. The demo uses a finite idle timeout.

To use standalone Python, run `nexpro compile SOURCE.pa -o program.py`
and then `python program.py` with the same runtime flags and arguments.

[Advanced runtime API](../../docs/advanced-runtime.md)

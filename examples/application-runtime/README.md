<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Local application runtime examples

These projects use NexPro 10.2.0 or later. Run the commands from the
repository root. For a compiled version, run `nexpro compile SOURCE.pa -o
program.py`, then use `python program.py` with the same flags and arguments
that followed the source path.

| Program | Demonstrates |
| --- | --- |
| [Text Editor](editor.pa) | Read Unicode text in blocks, replace a phrase and write a new file |
| [Snake](snake.pa) | Feed moves to a background game engine over a bounded channel |
| [Chat](chat.pa) | Two TCP clients exchange framed messages through a loopback server |
| [Orders](orders.pa) | Bound SQL parameters, a result cursor, commit, rollback and connection pooling |
| [Face Detection](faces.pa) | A locked package returns typed face rectangles from a local image |

```sh
nexpro run examples/application-runtime/editor.pa --io-root data -- notes.txt updated.txt draft final
printf 'right down down down\n' | nexpro run examples/application-runtime/snake.pa
nexpro run examples/application-runtime/chat.pa --allow-network
nexpro run examples/application-runtime/orders.pa --io-root .
nexpro run examples/application-runtime/faces.pa --io-root data --allow-python -- portrait.png
```

For the editor, create a `data` directory with `notes.txt`. The destination
must be new. For face detection, install the `vision` extra and put
`portrait.png` inside `data`. The Snake sample reports score 3 and a wall
collision. Chat prints two messages, and Orders prints `title`, `Notebook`
and `null` when it reaches the end of the cursor.

See the [application runtime reference](../../docs/application-runtime.md).

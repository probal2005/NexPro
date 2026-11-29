<p align="center">
  <img src="../../web/nexpro-icon.png" alt="NexPro language logo" width="72" height="72">
</p>

# Language foundations projects

Run these projects with NexPro 8.8 or later.

| Program | What it demonstrates | Expected result |
| --- | --- | --- |
| [Number Guessing](guess.pa) | Program arguments, decisions, loop control and input | With target 9 and guesses 8 then 9, prints Higher and Correct |
| [Tic-Tac-Toe](board.pa) | Typed fixed arrays, a two-dimensional board and legal moves | Displays a board with three X marks in the first row |
| [Banking example](bank.pa) | Typed interface, private state, polymorphism, superclass call and static formatting | Prints 102.00 |
| [Employee pipeline](employees.pa) | Record data, lambda filters, lazy mapping and custom sorting | Prints Fari, Nila |
| [Memory workload](memory.pa) | Recursion and a configurable collection size | Prints the selected collection size |

Use `nexpro check --types examples/language-foundations/bank.pa` to check
one program. Use `nexpro run examples/language-foundations/guess.pa -- 9`
to try the guessing game. Run `nexpro run examples/language-foundations/board.pa -- play` for a two-player match. Use `nexpro compile SOURCE.pa -o program.py`
to produce standalone Python. Pass program arguments to it after `--`.

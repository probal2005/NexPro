"""Run manifest cases with the same reporting in the CLI and Playground."""

from collections import deque
from contextlib import redirect_stdout
from io import StringIO

from nexpro.errors import NexProError
from nexpro.interpreter import Interpreter


def run_case(tree, case, output_factory=StringIO):
    """Return the failure report, or None when the case passes."""
    source = StringIO(case["input"], newline=None)
    output = output_factory()
    recent = deque(maxlen=8)
    error = None

    def read_input(prompt=""):
        print(prompt, end="")
        line = source.readline()
        if not line:
            raise EOFError("EOF when reading a line")
        return line.removesuffix("\n")

    try:
        with redirect_stdout(output):
            Interpreter(read_input=read_input, trace=recent.append).visit(tree)
    except NexProError as caught:
        error = str(caught)

    expected = case["expected"].replace("\r\n", "\n")
    actual = output.getvalue().replace("\r\n", "\n")
    if error is None and actual == expected:
        return None
    sections = [f"Expected: {expected!r}", f"Actual:   {actual!r}"]
    if error:
        sections.append(error)
    if recent:
        sections.extend(["Recent statements (oldest first):", *recent])
    return "\n".join(sections)

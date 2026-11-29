"""Measure NexPro interpreter example timing and Python allocations."""

import argparse
import contextlib
import io
import json
from pathlib import Path
from statistics import median
from time import perf_counter
import tracemalloc

from nexpro.cli import main as nexpro


def measure(source, arguments, sample_count):
    command = ["run", str(source), "--", *arguments]
    elapsed = []
    peaks = []
    for _ in range(sample_count):
        with contextlib.redirect_stdout(io.StringIO()):
            start = perf_counter()
            if nexpro(command):
                raise SystemExit(1)
            elapsed.append(perf_counter() - start)
            tracemalloc.start()
            try:
                if nexpro(command):
                    raise SystemExit(1)
                peaks.append(tracemalloc.get_traced_memory()[1])
            finally:
                tracemalloc.stop()
    return {"samples": sample_count, "median_seconds": median(elapsed),
            "median_peak_python_bytes": median(peaks)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    root = Path(__file__).resolve().parents[1]
    parser.add_argument("--source", type=Path, default=root / "examples/language-foundations/memory.pa")
    parser.add_argument("--samples", type=int, default=5)
    parser.add_argument("program_args", nargs="*")
    options = parser.parse_args()
    if options.samples < 1:
        parser.error("--samples must be positive")
    print(json.dumps(measure(options.source, options.program_args, options.samples), indent=2))


if __name__ == "__main__":
    main()

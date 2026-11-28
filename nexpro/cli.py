"""Command-line tools for running and compiling NexPro programs."""

import argparse
import json
import sys
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

from nexpro import __version__
from nexpro.compiler import compile_program
from nexpro.errors import NexProError, diagnostic
from nexpro.interpreter import Interpreter
from nexpro.loader import load_program as load_modules
from nexpro.project import MANIFEST, PackageGraph, find_project, init_project
from nexpro.standard import _configure_stdio


def load_program(path, output=None, project_root=None, graph=None, collected=None):
    if path.suffix != ".pa":
        raise NexProError("NexPro source files must end with '.pa'")
    root = project_root or path.parent.resolve()
    entry = (path.parent.resolve() / path.name).relative_to(root).as_posix()
    destination = output.resolve() if output is not None else None

    def read_source(name):
        source_root, source = graph.source_path(name) if graph is not None else (root, root / name)
        resolved = source.resolve()
        if not resolved.is_relative_to(source_root):
            raise OSError("Module must stay inside the entry file's directory")
        if destination is not None and (
            resolved == destination or (
                output.exists() and source.exists() and output.samefile(source)
            )
        ):
            raise OSError("Output path must differ from every source path")
        text = source.read_text(encoding="utf-8")
        if collected is not None:
            collected[name] = text
        return text

    def filename_for(name):
        if graph is not None:
            return str(graph.source_path(name)[1])
        if project_root is not None:
            return str(root / name)
        return str(path.parent / name)

    return load_modules(entry, read_source, filename_for=filename_for, packages=graph.imports if graph else None)


def run_file(filename, trace=None, project_root=None, graph=None):
    Interpreter(trace=trace).visit(load_program(Path(filename), project_root=project_root, graph=graph))


def check_sources(source, whole_project, json_output):
    errors = []
    fallback = source.absolute() if source else Path.cwd() / MANIFEST
    handled = (NexProError, OSError, UnicodeError, ValueError, RecursionError)
    try:
        project = find_project(source.parent if source else None)
        if project:
            fallback = project.root / MANIFEST
        if source is None and project is None:
            raise NexProError("Provide a .pa file or run inside a NexPro project")
        graph = PackageGraph(project) if project and project.dependencies else None
        primary = source.resolve() if source else project.entry
        paths = [primary]
        if whole_project and project:
            paths.extend([project.entry, *sorted(project.tests.rglob("test_*.pa"))])
        for path in dict.fromkeys(paths):
            try:
                load_program(path, project_root=project.root if project else None, graph=graph)
            except handled as error:
                errors.append((error, path))
    except handled as error:
        errors.append((error, fallback))

    unique = {}
    for error, path in errors:
        problem = diagnostic(error, path)
        unique.setdefault(json.dumps(problem), error)
    if json_output:
        print(json.dumps({"ok": not unique, "diagnostics": [json.loads(key) for key in unique]}))
    elif unique:
        for error in unique.values():
            print(error, file=sys.stderr)
    else:
        print("Syntax OK")
    return int(bool(unique))


def test_project():
    project = find_project()
    if project is None:
        raise NexProError("Run nexpro test inside a NexPro project")
    files = sorted(project.tests.rglob("test_*.pa"))
    if not files and not project.cases:
        raise NexProError(f"No test_*.pa files found in {project.tests}")
    graph = PackageGraph(project) if project.dependencies else None
    failures = 0
    for path in files:
        try:
            run_file(path, project_root=project.root, graph=graph)
        except (NexProError, OSError, UnicodeError, ValueError, RecursionError) as error:
            failures += 1
            print(f"FAIL {path.relative_to(project.root)}\n{error}", file=sys.stderr)
        else:
            print(f"PASS {path.relative_to(project.root)}")
    if project.cases:
        tree = load_program(project.entry, project_root=project.root, graph=graph)
        for case in project.cases:
            source = StringIO(case["input"], newline=None)
            output = StringIO()

            def read_input(prompt=""):
                print(prompt, end="")
                line = source.readline()
                if not line:
                    raise EOFError("EOF when reading a line")
                return line.removesuffix("\n")

            try:
                with redirect_stdout(output):
                    Interpreter(read_input=read_input).visit(tree)
            except NexProError as error:
                failures += 1
                print(f"FAIL {case['name']}\n{error}", file=sys.stderr)
                continue
            actual = output.getvalue().replace("\r\n", "\n")
            expected = case["expected"].replace("\r\n", "\n")
            if actual != expected:
                failures += 1
                print(f"FAIL {case['name']}\nExpected: {expected!r}\nActual:   {actual!r}", file=sys.stderr)
            else:
                print(f"PASS {case['name']}")

    print(f"{len(files) + len(project.cases) - failures} passed, {failures} failed")
    return int(failures > 0)


def bundle_project(project):
    graph = PackageGraph(project)
    collected = {}
    entry = project.entry.relative_to(project.root).as_posix()
    load_program(project.entry, project_root=project.root, graph=graph, collected=collected)
    packages = {
        scope: {name: path for name, path in links.items() if path in collected}
        for scope, links in graph.imports.items()
    }
    return {
        "source": collected.pop(entry), "modules": collected,
        "project": {"entry": entry, "packages": packages, "cases": project.cases},
    }


def main(argv=None):
    _configure_stdio()
    parser = argparse.ArgumentParser(prog="nexpro", description="NexPro language tools")
    parser.add_argument("--version", action="version", version=f"NexPro {__version__}")
    commands = parser.add_subparsers(dest="command")
    run = commands.add_parser("run", help="Run a NexPro program")
    run.add_argument("source", type=Path, nargs="?")
    run.add_argument("--trace", action="store_true", help="Print executed NexPro statements to stderr")
    check = commands.add_parser("check", help="Check syntax and imports without running")
    check.add_argument("source", type=Path, nargs="?")
    check.add_argument("--project", action="store_true", help="Also check the project entry and test files")
    check.add_argument("--json", action="store_true", help="Print machine-readable diagnostics")
    compiler = commands.add_parser("compile", help="Compile a NexPro program to Python")
    compiler.add_argument("source", type=Path, nargs="?")
    compiler.add_argument("-o", "--output", type=Path, help="Output path (default: SOURCE.py)")
    initialize = commands.add_parser("init", help="Create a NexPro project")
    initialize.add_argument("directory", type=Path, nargs="?", default=Path("."))
    commands.add_parser("bundle", help="Write a portable Playground project bundle as JSON")
    commands.add_parser("deps", help="Show the local dependency graph")
    commands.add_parser("test", help="Run a project's NexPro tests")
    commands.add_parser("version", help="Show the NexPro version")
    commands.add_parser("debug-adapter", help="Start the VS Code debug adapter")
    commands.add_parser("help", help="Show this help message")
    args = parser.parse_args(argv)

    if args.command in (None, "help"):
        parser.print_help()
        return 0
    if args.command == "version":
        print(f"NexPro {__version__}")
        return 0

    if args.command == "check":
        return check_sources(args.source, args.project, args.json)

    if args.command == "debug-adapter":
        from nexpro.debug_adapter import serve_debug_adapter
        def load_for_debug(path):
            project = find_project(path.parent)
            return load_program(
                path, project_root=project.root if project else None,
                graph=PackageGraph(project) if project and project.dependencies else None,
            )

        serve_debug_adapter(load_for_debug)
        return 0

    try:
        if args.command == "init":
            init_project(args.directory)
            print(f"Initialized NexPro project in {args.directory}")
            return 0
        if args.command == "test":
            return test_project()
        if args.command in ("deps", "bundle"):
            project = find_project()
            if not project:
                raise NexProError(f"Run nexpro {args.command} inside a NexPro project")
            if args.command == "bundle":
                print(json.dumps(bundle_project(project), ensure_ascii=False))
                return 0
            graph = PackageGraph(project)
            resolved = {
                scope: {name: graph.source_path(path)[1].as_posix() for name, path in links.items()}
                for scope, links in graph.imports.items()
            }
            print(json.dumps(resolved, indent=2))
            return 0
        project = find_project(args.source.parent if args.source is not None else None)
        graph = PackageGraph(project) if project and project.dependencies else None
        if args.source is None:
            if project is None:
                raise NexProError("Provide a .pa file or run inside a NexPro project")
            args.source = project.entry
        root = project.root if project else None
        if args.command == "run":
            trace = (lambda line: print(line, file=sys.stderr)) if args.trace else None
            run_file(args.source, trace=trace, project_root=root, graph=graph)
        else:
            output = args.output or args.source.with_suffix(".py")
            python_source = compile_program(load_program(args.source, output=output, project_root=root, graph=graph))
            output.write_text(python_source, encoding="utf-8")
    except (NexProError, OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 1
    except (ArithmeticError, TypeError, ValueError, RecursionError, IndexError, EOFError) as error:
        print(f"NexPro Runtime Error: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())

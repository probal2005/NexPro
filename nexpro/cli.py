"""Command-line tools for running and compiling NexPro programs."""

import argparse
import json
import sys
from pathlib import Path

from nexpro import __version__
from nexpro.compiler import compile_program
from nexpro.errors import NexProError, diagnostic
from nexpro.interpreter import Interpreter
from nexpro.host import configure_host, reset_host
from nexpro.loader import load_program as load_modules, package_scope
from nexpro.package_store import install, publish, write_lock
from nexpro.project import MANIFEST, PackageGraph, find_project, init_project
from nexpro.standard import _PROGRAM_ARGUMENTS, _configure_stdio
from nexpro.testing import run_case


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


def check_sources(source, whole_project, json_output, check_types=False):
    errors = []
    fallback = source.absolute() if source else Path.cwd() / MANIFEST
    handled = (NexProError, OSError, UnicodeError, ValueError, RecursionError)
    try:
        project = find_project(source.parent if source else None)
        if project:
            fallback = project.root / MANIFEST
        if source is None and project is None:
            raise NexProError("Provide a .pa file or run inside a NexPro project")
        graph = PackageGraph(project) if project else None
        primary = source.resolve() if source else project.entry
        paths = [primary]
        if whole_project and project:
            paths.extend([project.entry, *sorted(project.tests.rglob("test_*.pa"))])
        for path in dict.fromkeys(paths):
            try:
                tree = load_program(path, project_root=project.root if project else None, graph=graph)
                if check_types:
                    from nexpro.typecheck import check_program

                    errors.extend((error, path) for error in check_program(tree))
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
        print("Syntax and types OK" if check_types else "Syntax OK")
    return int(bool(unique))


def test_project():
    project = find_project()
    if project is None:
        raise NexProError("Run nexpro test inside a NexPro project")
    files = sorted(project.tests.rglob("test_*.pa"))
    if not files and not project.cases:
        raise NexProError(f"No test_*.pa files found in {project.tests}")
    graph = PackageGraph(project)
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
            failure = run_case(tree, case)
            if failure is not None:
                failures += 1
                print(f"FAIL {case['name']}\n{failure}", file=sys.stderr)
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
    run.add_argument("--io-root", type=Path, help="Grant file access inside an existing directory")
    run.add_argument("--allow-network", action="store_true", help="Enable database connections and loopback HTTP")
    run.add_argument("--allow-python", action="store_true", help="Enable optional scientific Python adapters")
    run.add_argument("--trace", action="store_true", help="Print executed NexPro statements to stderr")
    check = commands.add_parser("check", help="Check syntax and imports without running")
    check.add_argument("source", type=Path, nargs="?")
    check.add_argument("--project", action="store_true", help="Also check the project entry and test files")
    check.add_argument("--types", action="store_true", help="Check known and annotated types without running the program")
    check.add_argument("--json", action="store_true", help="Print machine-readable diagnostics")
    compiler = commands.add_parser("compile", help="Compile a NexPro program to Python")
    compiler.add_argument("source", type=Path, nargs="?")
    compiler.add_argument("-o", "--output", type=Path, help="Output path (default: SOURCE.py)")
    formatter = commands.add_parser("fmt", help="Normalize whitespace in a NexPro source file")
    formatter.add_argument("source", type=Path)
    format_mode = formatter.add_mutually_exclusive_group()
    format_mode.add_argument("--check", action="store_true", help="Exit 1 if formatting would change the file")
    format_mode.add_argument("--write", action="store_true", help="Write the formatted source back to the file")
    initialize = commands.add_parser("init", help="Create a NexPro project")
    initialize.add_argument("directory", type=Path, nargs="?", default=Path("."))
    commands.add_parser("lock", help="Write a dependency lock after reviewing resolved packages")
    package = commands.add_parser("package", help="Publish or install versioned source artifacts")
    package_commands = package.add_subparsers(dest="package_command", required=True)
    publish_command = package_commands.add_parser("publish")
    publish_command.add_argument("registry", type=Path)
    install_command = package_commands.add_parser("install")
    install_command.add_argument("registry", help="A local directory or HTTPS registry URL")
    install_command.add_argument("name")
    install_command.add_argument("version")
    install_command.add_argument("--sha256", help="Expected package artifact hash, required for HTTPS")
    commands.add_parser("bundle", help="Write a portable Playground project bundle as JSON")
    deps = commands.add_parser("deps", help="Show the local dependency graph and package versions")
    deps.add_argument("--paths", action="store_true", help="Print the original path-only dependency graph")
    commands.add_parser("test", help="Run a project's NexPro tests")
    commands.add_parser("version", help="Show the NexPro version")
    commands.add_parser("debug-adapter", help="Start the VS Code debug adapter")
    commands.add_parser("help", help="Show this help message")
    arguments = list(sys.argv[1:] if argv is None else argv)
    program_arguments = ()
    if arguments[:1] == ["run"] and "--" in arguments:
        separator = arguments.index("--")
        program_arguments = tuple(arguments[separator + 1:])
        arguments = arguments[:separator]
    args = parser.parse_args(arguments)

    if args.command in (None, "help"):
        parser.print_help()
        return 0
    if args.command == "version":
        print(f"NexPro {__version__}")
        return 0

    if args.command == "check":
        return check_sources(args.source, args.project, args.json, args.types)

    if args.command == "debug-adapter":
        from nexpro.debug_adapter import serve_debug_adapter
        def load_for_debug(path):
            project = find_project(path.parent)
            return load_program(
                path, project_root=project.root if project else None,
                graph=PackageGraph(project) if project else None,
            )

        serve_debug_adapter(load_for_debug)
        return 0

    try:
        if args.command == "fmt":
            from nexpro.formatter import format_source

            if args.source.suffix != ".pa":
                raise NexProError("NexPro source files must end with '.pa'")
            with args.source.open(encoding="utf-8", newline="") as stream:
                source = stream.read()
            # Keep a CRLF file in CRLF and preserve the contents of multiline strings.
            formatted = format_source(source, str(args.source))
            if args.check:
                if formatted != source:
                    print(f"Formatting needed: {args.source}", file=sys.stderr)
                    return 1
            elif args.write:
                if formatted != source:
                    args.source.write_bytes(formatted.encode("utf-8"))
            else:
                sys.stdout.write(formatted.replace("\r\n", "\n"))
            return 0
        if args.command == "init":
            init_project(args.directory)
            print(f"Initialized NexPro project in {args.directory}")
            return 0
        if args.command == "test":
            return test_project()
        if args.command in ("deps", "bundle", "lock", "package"):
            project = find_project()
            if not project:
                raise NexProError(f"Run nexpro {args.command} inside a NexPro project")
            if args.command == "lock":
                print(write_lock(project))
                return 0
            if args.command == "package":
                if args.package_command == "publish":
                    print(publish(project, args.registry))
                else:
                    print(install(project, args.registry, args.name, args.version, args.sha256))
                return 0
            if args.command == "bundle":
                print(json.dumps(bundle_project(project), ensure_ascii=False))
                return 0
            graph = PackageGraph(project)
            resolved = {}
            for scope, links in graph.imports.items():
                resolved[scope] = {}
                for name, path in links.items():
                    physical_path = graph.source_path(path)[1].as_posix()
                    requirement = graph.requirements[scope].get(name)
                    resolved[scope][name] = physical_path if args.paths else {
                        "path": physical_path,
                        "version": graph.versions[package_scope(path)],
                        "requires": requirement[0] if requirement else None,
                    }
            print(json.dumps(resolved, indent=2))
            return 0
        project = find_project(args.source.parent if args.source is not None else None)
        graph = PackageGraph(project) if project else None
        if args.source is None:
            if project is None:
                raise NexProError("Provide a .pa file or run inside a NexPro project")
            args.source = project.entry
        root = project.root if project else None
        if args.command == "run":
            trace = (lambda line: print(line, file=sys.stderr)) if args.trace else None
            token = configure_host(args.io_root, args.allow_network, args.allow_python)
            arguments_token = _PROGRAM_ARGUMENTS.set(program_arguments)
            try:
                run_file(args.source, trace=trace, project_root=root, graph=graph)
            finally:
                _PROGRAM_ARGUMENTS.reset(arguments_token)
                reset_host(token)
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

"""Parse an entry file and resolve its NexPro imports."""

from posixpath import dirname, isabs, join, normpath

from nexpro.ast import Class, ExceptionDeclaration, Export, Function, Interface, Import, Module, Program
from nexpro.host import HOST_MODULES
from nexpro.errors import ImportError, SourceError
from nexpro.lexer import Lexer
from nexpro.parser import Parser
from nexpro.standard import STANDARD_MODULES


def package_scope(path):
    if path.startswith("@pkg/"):
        return "/".join(path.split("/", 2)[:2])
    return ""


def load_program(entry, read_source, filename_for=str, packages=None):
    """Resolve legacy imports within each scope and retain isolated modules."""
    packages = packages or {}
    active = set()
    modules = {}
    parsed = {}
    exports = {}

    def load(path, source, loaded):
        active.add(path)
        statements = []
        filename = filename_for(path)
        try:
            if path not in parsed:
                source = source.replace("\r\n", "\n").replace("\r", "\n")
                try:
                    tree = Parser(Lexer(source, filename).tokenize(), filename).parse()
                except SourceError as error:
                    error.locate(source)
                    raise
                declarations = {node.name for node in tree.statements if isinstance(node, (Function, Class, Interface, ExceptionDeclaration))}
                visible = set()
                for node in tree.statements:
                    if isinstance(node, Export):
                        for name in node.names:
                            if name not in declarations or name in visible:
                                problem = "Unknown export" if name not in declarations else "Duplicate export"
                                hint = "Declare a local function or record with this name." if name not in declarations else "Export each name once."
                                error = ImportError(f"{problem} '{name}'", node.location[1], 1, filename, hint)
                                error.locate(source)
                                raise error
                            visible.add(name)
                if visible:
                    exports[path] = frozenset(visible)
                parsed[path] = (source, tree)
            source, tree = parsed[path]
            for node in tree.statements:
                if isinstance(node, Import):
                    statements.extend(load_import(path, source, node, loaded))
                elif not isinstance(node, Export):
                    statements.append(node)
        finally:
            active.remove(path)
        loaded.add(path)
        return statements

    def load_import(importer, source, node, loaded):
        module = node.path
        path = normpath(join(dirname(importer), module))

        def diagnostic(message, hint=None):
            error = ImportError(message, node.line, node.column, filename_for(importer), hint)
            error.locate(source)
            return error

        if module.startswith("std/"):
            if node.alias is None or (module not in STANDARD_MODULES and module not in HOST_MODULES):
                raise diagnostic("Use a known standard module with an alias")
            imported = Module(node.alias, module)
            imported.location = node.location
            return [imported]

        if module.startswith("pkg/"):
            name = module.removeprefix("pkg/")
            path = packages.get(package_scope(importer), {}).get(name)
            if path is None or node.alias is None:
                raise diagnostic(f"Use a declared local package with an alias: '{module}'")
        elif (
            not module.endswith(".pa") or isabs(module) or "\\" in module
            or ":" in module or "\0" in module or path.startswith("../") or package_scope(importer) != package_scope(path)
        ):
            raise diagnostic("Expected a relative .pa module path inside the entry directory")
        if path in active:
            raise diagnostic(f"Circular import of '{path}'")
        if node.alias is None and path in loaded:
            return []
        if node.alias is None or path not in modules:
            try:
                module_source = parsed[path][0] if path in parsed else read_source(path)
            except (OSError, UnicodeError) as error:
                message = error.strerror if isinstance(error, OSError) and error.strerror else str(error)
                raise diagnostic(f"Cannot read module '{path}': {message}",
                                 "Check the module filename and its path relative to this file.") from error
            if node.alias is None:
                statements = load(path, module_source, loaded)
                if path in exports:
                    raise diagnostic("A module with explicit exports must be imported with an alias",
                                     f'Use import "{module}" as module_name.')
                return statements
            modules[path] = load(path, module_source, set())
        imported = Module(node.alias, path)
        imported.location = node.location
        return [imported]

    program = Program(load(entry, read_source(entry), set()))
    program.modules = modules
    program.module_exports = exports
    return program

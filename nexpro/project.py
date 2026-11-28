"""NexPro project manifest and starter files."""

import json
import tomllib
from pathlib import Path

from nexpro.errors import NexProError
from nexpro.loader import package_scope


MANIFEST = "nexpro.toml"


class Project:
    def __init__(self, manifest):
        self.root = manifest.parent.resolve()
        try:
            document = tomllib.loads(manifest.read_text(encoding="utf-8"))
            config = document["project"]
            self.cases = []
            for name, case in document.get("cases", {}).items():
                provided = case.get("input", "")
                expected = case["stdout"]
                if not name.strip() or not isinstance(provided, str) or not isinstance(expected, str):
                    raise ValueError("Named cases require a name and text input and stdout")
                self.cases.append({"name": name, "input": provided, "expected": expected})
            self.dependencies = {}
            for name, location in document.get("dependencies", {}).items():
                relative = Path(location)
                if not name.replace("-", "_").isidentifier() or relative.is_absolute():
                    raise ValueError("Dependencies require a package name and a relative directory")
                self.dependencies[name] = (self.root / relative).resolve()
            self.entry = self._path(config["entry"])
            self.tests = self._path(config.get("tests", "tests"))
        except (AttributeError, TypeError, KeyError, ValueError, OSError) as error:
            raise NexProError(f"Invalid project manifest {manifest}: {error}") from error

    def _path(self, name):
        relative = Path(name)
        target = (self.root / relative).resolve()
        if relative.is_absolute() or not target.is_relative_to(self.root):
            raise ValueError("Project paths must stay inside the project directory")
        return target


def find_project(directory=None):
    current = (directory or Path.cwd()).resolve()
    for folder in (current, *current.parents):
        manifest = folder / MANIFEST
        if manifest.is_file():
            return Project(manifest)
    return None


def init_project(directory):
    directory.mkdir(parents=True, exist_ok=True)
    content = {
        directory / MANIFEST: (
            f"[project]\nname = {json.dumps(directory.resolve().name, ensure_ascii=False)}\n"
            'entry = "main.pa"\ntests = "tests"\n'
        ),
        directory / "main.pa": 'say "Hello NexPro!"\n',
    }
    created = []
    try:
        for path, source in content.items():
            with path.open("x", encoding="utf-8") as file:
                created.append(path)
                file.write(source)
    except OSError as error:
        for path in created:
            path.unlink(missing_ok=True)
        raise NexProError(f"Could not initialize {directory}: {error}") from error


class PackageGraph:
    """Resolve manifest-declared local packages and their source roots."""

    def __init__(self, project):
        self.roots = {}
        self.imports = {}
        self._scopes = {}
        self._visit(project, ())

    def _visit(self, project, active):
        if project.root in active:
            chain = " -> ".join(folder.name for folder in (*active, project.root))
            raise NexProError(f"Circular package dependency: {chain}")
        if project.root in self._scopes:
            return self._scopes[project.root]
        scope = "" if not self.roots else f"@pkg/{len(self.roots)}"
        self.roots[scope] = project.root
        self._scopes[project.root] = scope
        links = self.imports[scope] = {}
        for name, folder in project.dependencies.items():
            manifest = folder / MANIFEST
            if not manifest.is_file():
                raise NexProError(f"Missing local package '{name}': {manifest}")
            package = Project(manifest)
            child = self._visit(package, (*active, project.root))
            entry = package.entry.relative_to(package.root).as_posix()
            if not package.entry.is_file() or package.entry.suffix != ".pa":
                raise NexProError(f"Package '{name}' needs an existing .pa entry: {package.entry}")
            links[name] = f"{child}/{entry}" if child else entry
        return scope

    def source_path(self, name):
        scope = package_scope(name)
        relative = name[len(scope) + 1:] if scope else name
        root = self.roots[scope]
        return root, root / relative

"""NexPro project manifest and starter files."""

import json
import re
import tomllib
from operator import eq, ge, gt, le, lt
from pathlib import Path

from nexpro.errors import NexProError
from nexpro.loader import package_scope


MANIFEST = "nexpro.toml"


_RELEASE = r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)"
_VERSION_OPERATORS = {"": eq, "=": eq, "==": eq, ">=": ge, ">": gt, "<=": le, "<": lt}


def _release_tuple(text):
    return tuple(map(int, text.split(".")))


def _version_constraints(requirement):
    if not isinstance(requirement, str):
        raise ValueError("Package version constraints must be text")
    for clause in requirement.split(","):
        match = re.fullmatch(rf"(>=|<=|==|=|>|<)?\s*({_RELEASE})", clause.strip())
        if not match:
            raise ValueError(f"Invalid version constraint '{clause.strip()}'; use a release like 1.2.0 or >=1.2.0,<2.0.0")
        operator, version = match.groups()
        yield _VERSION_OPERATORS[operator or ""], _release_tuple(version)


class Project:
    def __init__(self, manifest):
        self.root = manifest.parent.resolve()
        try:
            document = tomllib.loads(manifest.read_text(encoding="utf-8"))
            config = document["project"]
            self.name = config.get("name")
            self.version = config.get("version")
            if "version" in config and (not isinstance(self.version, str) or not re.fullmatch(_RELEASE, self.version)):
                raise ValueError("project.version must be a release number like 1.2.0")
            self.cases = []
            for name, case in document.get("cases", {}).items():
                provided = case.get("input", "")
                expected = case["stdout"]
                if not name.strip() or not isinstance(provided, str) or not isinstance(expected, str):
                    raise ValueError("Named cases require a name and text input and stdout")
                self.cases.append({"name": name, "input": provided, "expected": expected})
            self.dependencies = {}
            self.requirements = {}
            for name, dependency in document.get("dependencies", {}).items():
                if isinstance(dependency, str):
                    location = dependency
                else:
                    if not isinstance(dependency, dict) or dependency.keys() - {"path", "version"}:
                        raise ValueError(f"Dependency '{name}' needs a relative path and an optional version")
                    location = dependency["path"]
                    if "version" in dependency:
                        requirement = dependency["version"]
                        self.requirements[name] = (requirement, tuple(_version_constraints(requirement)))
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

    def __init__(self, project, *, verify_lock=True):
        self.roots = {}
        self.imports = {}
        self.versions = {}
        self.requirements = {}
        self._scopes = {}
        self._visit(project, ())
        if verify_lock:
            from nexpro.package_store import check_lock

            check_lock(project, self)

    def _visit(self, project, active):
        if project.root in active:
            chain = " -> ".join(folder.name for folder in (*active, project.root))
            raise NexProError(f"Circular package dependency: {chain}")
        if project.root in self._scopes:
            return self._scopes[project.root]
        scope = "" if not self.roots else f"@pkg/{len(self.roots)}"
        self.roots[scope] = project.root
        self.versions[scope] = project.version
        self.requirements[scope] = project.requirements
        self._scopes[project.root] = scope
        links = self.imports[scope] = {}
        for name, folder in project.dependencies.items():
            manifest = folder / MANIFEST
            if not manifest.is_file():
                raise NexProError(f"Missing local package '{name}': {manifest}")
            package = Project(manifest)
            if name in project.requirements:
                requirement, constraints = project.requirements[name]
                version = _release_tuple(package.version) if package.version is not None else None
                if version is None or not all(compare(version, bound) for compare, bound in constraints):
                    found = package.version or "an unversioned package"
                    raise NexProError(
                        f"Package '{name}' in {project.root / MANIFEST} requires {requirement}; "
                        f"found {found} in {manifest}"
                    )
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

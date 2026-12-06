"""Dependency locks and versioned source artifacts for local and HTTPS registries."""

import hashlib
import json
import os
import re
import shutil
import tempfile
from pathlib import Path, PurePosixPath
from posixpath import relpath
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from nexpro.errors import NexProError
from nexpro.loader import package_scope
from nexpro.project import MANIFEST, PackageGraph, Project, _RELEASE


LOCK = "nexpro.lock"
_MAX_ARTIFACT = 16 * 1024 * 1024
_MAX_FILES = 2000


def _json_bytes(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")


def _sources(root):
    files = []
    for directory, folders, names in os.walk(root):
        folders[:] = sorted(name for name in folders if not name.startswith("."))
        for name in sorted(names):
            if not name.endswith(".pa"):
                continue
            path = Path(directory) / name
            if not path.is_file() or not path.resolve().is_relative_to(root):
                raise NexProError(f"Invalid package source path: {path}")
            files.append(path)
            if len(files) > _MAX_FILES:
                raise NexProError("A package can contain up to 2,000 source files.")
    return files


def _digest(root, line_endings="lf"):
    hashes = []
    for path in [root / MANIFEST, *_sources(root)]:
        data = path.read_bytes()
        if line_endings != "raw":
            data = data.replace(b"\r\n", b"\n")
            if line_endings == "crlf":
                data = data.replace(b"\n", b"\r\n")
        hashes.append((path.relative_to(root).as_posix(), hashlib.sha256(data).hexdigest()))
    return hashlib.sha256(_json_bytes(hashes)).hexdigest()


def lock_document(project, graph, *, format_version=2, line_endings="lf"):
    packages = {
        scope: {"path": Path(os.path.relpath(root, project.root)).as_posix(),
                "version": graph.versions[scope], "sha256": _digest(root, line_endings)}
        for scope, root in graph.roots.items() if scope
    }
    return {"format": format_version, "imports": graph.imports, "packages": packages}


def check_lock(project, graph):
    path = project.root / LOCK
    if not path.exists():
        return
    try:
        current = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise NexProError(f"Invalid {LOCK}; run nexpro lock after reviewing dependencies.") from error
    if current == lock_document(project, graph):
        return
    if isinstance(current, dict) and current.get("format") == 1:
        if any(current == lock_document(project, graph, format_version=1, line_endings=ending)
               for ending in ("raw", "lf", "crlf")):
            return
    raise NexProError(f"Dependency lock is stale: {path}. Review changes and run nexpro lock.")


def write_lock(project):
    document = lock_document(project, PackageGraph(project, verify_lock=False))
    path = project.root / LOCK
    with tempfile.NamedTemporaryFile(dir=project.root, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(_json_bytes(document))
            stream.close()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)
    return path


def _identity(name, version):
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", name):
        raise NexProError("A package name must start with a letter and use letters, digits, hyphens, or underscores.")
    if not isinstance(version, str) or not re.fullmatch(_RELEASE, version):
        raise NexProError("A package release needs a version such as 1.2.0.")
    return name, version


def _artifact_path(registry, name, version):
    _identity(name, version)
    return registry / name / f"{version}.nexpkg"


def _snapshot_manifest(project, links, folders, folder):
    quote = lambda value: json.dumps(value, ensure_ascii=False)
    lines = ["[project]", f"name = {quote(project.name or project.root.name)}",
             f"entry = {quote(project.entry.relative_to(project.root).as_posix())}",
             f"tests = {quote(project.tests.relative_to(project.root).as_posix())}"]
    if project.version:
        lines.append(f"version = {quote(project.version)}")
    if links:
        lines.extend(("", "[dependencies]"))
        for name, child in links.items():
            scope = package_scope(child)
            location = quote(relpath(folders[scope], folder))
            requirement = project.requirements.get(name)
            entry = "{path = " + location + ", version = " + quote(requirement[0]) + "}" if requirement else location
            lines.append(f"{quote(name)} = {entry}")
    for case in project.cases:
        lines.extend(("", f"[cases.{quote(case['name'])}]", f"input = {quote(case['input'])}",
                      f"stdout = {quote(case['expected'])}"))
    return "\n".join(lines) + "\n"


def publish(project, registry):
    name, version = _identity(project.name, project.version)
    graph = PackageGraph(project)
    if not project.entry.is_file() or project.entry.suffix != ".pa":
        raise NexProError("A package needs an existing .pa entry file.")
    folders = {scope: f"dependencies/{index}" if scope else "root"
               for index, scope in enumerate(graph.roots)}
    files = {}
    size = 0
    for scope, root in graph.roots.items():
        package = project if not scope else Project(root / MANIFEST)
        folder = folders[scope]
        files[f"{folder}/{MANIFEST}"] = _snapshot_manifest(package, graph.imports[scope], folders, folder)
        optional = [root / item for item in ("README.md", "LICENSE") if (root / item).is_file()]
        for path in [*_sources(root), *optional]:
            if not path.resolve().is_relative_to(root):
                raise NexProError(f"Package file leaves its root: {path}")
            size += path.stat().st_size
            if size > _MAX_ARTIFACT or len(files) >= _MAX_FILES:
                raise NexProError("Package artifact exceeds the file count or size limit.")
            files[f"{folder}/{path.relative_to(root).as_posix()}"] = path.read_text(encoding="utf-8")
    data = _json_bytes({"format": 1, "name": name, "version": version, "files": files})
    if len(data) > _MAX_ARTIFACT:
        raise NexProError("Package artifact exceeds 16 MiB.")
    path = _artifact_path(registry, name, version)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.close()
            try:
                os.link(temporary, path)
            except FileExistsError as error:
                raise NexProError(f"Package version is already published: {path}") from error
        finally:
            temporary.unlink(missing_ok=True)
    return path


class _RegistryRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, response, code, message, headers, new_url):
        if urlsplit(new_url).scheme != "https":
            raise NexProError("Package registry redirects must use HTTPS.")
        return super().redirect_request(request, response, code, message, headers, new_url)


def _artifact_bytes(registry, name, version, checksum):
    _identity(name, version)
    if checksum is not None and not re.fullmatch(r"[0-9a-fA-F]{64}", checksum):
        raise NexProError("A package SHA-256 must contain exactly 64 hexadecimal digits.")
    location = str(registry)
    if "://" in location:
        parsed = urlsplit(location)
        if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
                or parsed.query or parsed.fragment):
            raise NexProError("Provide an HTTPS registry URL without credentials, a query, or a fragment.")
        if checksum is None:
            raise NexProError("An HTTPS registry requires --sha256 with the trusted artifact hash.")
        url = f"{location.rstrip('/')}/{name}/{version}.nexpkg"
        source = build_opener(_RegistryRedirect()).open(url, timeout=15)
    else:
        source = _artifact_path(Path(registry), name, version).open("rb")
    with source:
        data = source.read(_MAX_ARTIFACT + 1)
    if len(data) > _MAX_ARTIFACT:
        raise NexProError("Package artifact exceeds 16 MiB.")
    if checksum is not None and hashlib.sha256(data).hexdigest() != checksum.lower():
        raise NexProError("Package artifact SHA-256 does not match the expected hash.")
    return data


def _artifact_files(data, name, version):
    document = json.loads(data.decode("utf-8"))
    if not isinstance(document, dict) or (document.get("format"), document.get("name"), document.get("version")) != (1, name, version):
        raise NexProError("Package artifact identity does not match the requested version.")
    files = document.get("files")
    if not isinstance(files, dict) or len(files) > _MAX_FILES or f"root/{MANIFEST}" not in files:
        raise NexProError("Invalid package file table.")
    for key, source in files.items():
        parts = key.split("/")
        path = PurePosixPath(key)
        is_scope = parts[0] == "root" or (
            parts[0] == "dependencies" and len(parts) >= 3 and parts[1].isascii() and parts[1].isdecimal()
        )
        if (not isinstance(source, str) or not is_scope or len(parts) < 2
                or any(not part or part.endswith((".", " ")) or re.fullmatch(
                    r"(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?", part
                ) for part in parts)
                or path.suffix != ".pa" and path.name not in (MANIFEST, "README.md", "LICENSE")
                or any(char in key for char in (":", "\\", "\0"))):
            raise NexProError("Invalid path or source in package artifact.")
    return files


def install(project, registry, name, version, checksum=None):
    data = _artifact_bytes(registry, name, version, checksum)
    files = _artifact_files(data, name, version)
    destination = project.root / ".nexpro" / "packages" / name / version
    if not destination.resolve().is_relative_to(project.root):
        raise NexProError("Package installation path leaves the project.")
    if destination.exists():
        raise NexProError(f"Package already installed: {destination}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(dir=destination.parent))
    try:
        for key, source in files.items():
            target = temporary.joinpath(*PurePosixPath(key).parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(source)
        for path in temporary.rglob(MANIFEST):
            declared = Project(path)
            if any(not dependency.is_relative_to(temporary) for dependency in declared.dependencies.values()):
                raise NexProError("Package dependency leaves its artifact.")
        installed = Project(temporary / "root" / MANIFEST)
        if installed.name != name or installed.version != version or not installed.entry.is_file() or installed.entry.suffix != ".pa":
            raise NexProError("Package manifest or entry does not match the artifact.")
        PackageGraph(installed, verify_lock=False)
        temporary.rename(destination)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    return (destination / "root").relative_to(project.root).as_posix()

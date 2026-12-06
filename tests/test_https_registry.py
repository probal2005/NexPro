from hashlib import sha256
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace

import pytest

from nexpro.errors import NexProError
from nexpro import package_store


def test_https_package_install_validates_hash_before_installing(tmp_path, monkeypatch):
    artifact = package_store._json_bytes({
        "format": 1, "name": "rules", "version": "1.0.0",
        "files": {
            "root/nexpro.toml": '[project]\nname = "rules"\nversion = "1.0.0"\nentry = "main.pa"\n',
            "root/main.pa": "say 5\n",
        },
    })

    def fetch(url, *, timeout):
        assert url == "https://packages.example/releases/rules/1.0.0.nexpkg"
        assert timeout == 15
        return BytesIO(artifact)

    registry = "https://packages.example/releases"
    monkeypatch.setattr(package_store, "build_opener", lambda *_: SimpleNamespace(open=fetch))
    project = SimpleNamespace(root=tmp_path)
    with pytest.raises(NexProError, match="requires --sha256"):
        package_store.install(project, registry, "rules", "1.0.0")
    with pytest.raises(NexProError, match="does not match"):
        package_store.install(project, registry, "rules", "1.0.0", "0" * 64)
    assert not (tmp_path / ".nexpro").exists()
    installed = package_store.install(project, registry, "rules", "1.0.0", sha256(artifact).hexdigest())
    assert (tmp_path / Path(installed) / "main.pa").read_text(encoding="utf-8") == "say 5\n"

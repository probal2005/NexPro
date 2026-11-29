"""Stylesheet construction and generated document parity."""

from pathlib import Path
import subprocess
import sys

import pytest

from nexpro.cli import main
from nexpro.standard import _CodedError
from nexpro.web_api import WEB_MODULES


CSS = WEB_MODULES["std/css"]
ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "examples/css-course/site.pa"


def test_css_render_preserves_order_and_nesting():
    rule = CSS["rule"]
    sheet = CSS["stylesheet"]([
        rule(".card", {"color": "var(--text)", "--text": "#123456"}, [
            rule("& > p", {"padding-inline": "clamp(1rem, 2vw, 2rem)"}),
        ]),
        CSS["supports"]("(display: grid)", [rule(".card", {"display": "grid"})]),
        CSS["media"]("(width >= 40rem)", [rule(".card", {"gap": 0})]),
        CSS["keyframes"]("arrive", [CSS["frame"]("50%", {"opacity": 0.5})]),
    ])
    assert sheet.index("color: var(--text);") < sheet.index("--text: #123456;")
    assert "  & > p {\n    padding-inline: clamp(1rem, 2vw, 2rem);" in sheet
    assert "@supports (display: grid)" in sheet and "@media (width >= 40rem)" in sheet
    assert "@keyframes arrive {\n  50% {\n    opacity: 0.5;" in sheet


@pytest.mark.parametrize("selector, props", [
    ("p { color: red", {}),
    ("p", {"color": "red; margin: 0"}),
    ("p", {"color": "var(--text"}),
    ("p", {"col or": "red"}),
    ("p", {"opacity": float("nan")}),
])
def test_css_rejects_invalid_components(selector, props):
    with pytest.raises(_CodedError, match="CSS"):
        CSS["rule"](selector, props)


def test_generated_course_interpreter_compiler_parity(tmp_path):
    compiled = tmp_path / "site.py"
    direct = tmp_path / "direct"
    standalone = tmp_path / "standalone"
    direct.mkdir()
    standalone.mkdir()
    assert main(["check", "--types", str(SITE)]) == 0
    assert main(["run", str(SITE), "--io-root", str(direct)]) == 0
    assert main(["compile", str(SITE), "-o", str(compiled)]) == 0
    result = subprocess.run([sys.executable, "-I", "-S", str(compiled), "--io-root", str(standalone)],
                            capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stderr
    assert len(list(direct.glob("*.html"))) == 14
    assert {p.name: p.read_bytes() for p in direct.iterdir()} == {
        p.name: p.read_bytes() for p in standalone.iterdir()
    }

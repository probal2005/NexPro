"""HTML generation, validation, and asset behavior in both execution modes."""

from pathlib import Path
import subprocess
import sys

import pytest

from nexpro.cli import main
from nexpro.host import _http_media_range
from nexpro.standard import _CodedError
from nexpro.web_api import _dom_on, _dom_request, _forms_validate, _html_element


WEB = Path(__file__).resolve().parents[1] / "examples" / "web-platform"


@pytest.mark.parametrize("value", ["javascript:alert(1)", "//external.invalid", "https://user@example.test", "https:\\example.test"])
def test_disallowed_markup_urls(value):
    with pytest.raises(_CodedError, match="URL"):
        _html_element("a", {"href": value}, "Invalid")


def test_html_markup_attributes_and_event_boundaries():
    with pytest.raises(_CodedError, match="Attribute"):
        _html_element("button", {"onclick": "alert(1)"}, "Invalid")
    with pytest.raises(_CodedError, match="sandbox"):
        _html_element("iframe", {"sandbox": "allow-scripts", "title": "Invalid"})
    with pytest.raises(ValueError, match="descriptive title"):
        _html_element("iframe", {"src": "notes.html"})
    with pytest.raises(ValueError, match="supported event"):
        _dom_on("mouseover", [])
    with pytest.raises(_CodedError, match="URL"):
        _dom_request("https://example.test/api", "#result")
    assert 'sandbox=""' in _html_element("iframe", {"src": "notes.html", "title": "Reference"}).markup
    assert 'rel="noopener noreferrer"' in _html_element("a", {"href": "/", "target": "_blank"}, "Link").markup


def test_form_fields_accept_typed_values_and_reject_range_and_duplicate_values():
    schema = {"name": {"required": True, "min": 2}, "seats": {"type": "integer", "min": 1, "max": 4},
              "confirmed": {"type": "boolean"}, "email": {"type": "email"}}
    result = _forms_validate({"name": "  Mira  ", "seats": "2", "confirmed": "on"}, schema)
    assert result == {"ok": True, "values": {"name": "Mira", "seats": 2, "confirmed": True}, "errors": {}}
    invalid = _forms_validate({"name": " ", "seats": "6", "confirmed": ["on", "on"], "email": "bad"}, schema)
    assert not invalid["ok"] and set(invalid["errors"]) == set(schema)


def test_media_ranges():
    data = b"0123456789"
    assert _http_media_range(data, None)[1] == data
    assert _http_media_range(data, "bytes=2-5") == (
        206, b"2345", {"Accept-Ranges": "bytes", "Content-Range": "bytes 2-5/10"})
    assert _http_media_range(data, "bytes=-2")[1] == b"89"
    assert _http_media_range(data, "bytes=10-")[0] == 416
    assert _http_media_range(data, "bytes=0-1,4-5")[0] == 416


def run(command, input_text=None):
    return subprocess.run(command, input=input_text, text=True, encoding="utf-8",
                          capture_output=True, timeout=15, check=True).stdout


def test_supplier_report_has_identical_safe_html_in_both_execution_modes(tmp_path):
    source = WEB / "report.pa"
    output = tmp_path / "report.py"
    assert main(["check", "--types", str(source)]) == 0
    assert main(["compile", str(source), "-o", str(output)]) == 0
    sample_dir = WEB.parent / "supplier-reconciliation"
    result = run([sys.executable, "-m", "nexpro.cli", "run", str(sample_dir / "main.pa")],
                 (sample_dir / "sample.json").read_text())
    report = run([sys.executable, "-m", "nexpro.cli", "run", str(source)], result)
    assert report == run([sys.executable, "-I", "-S", str(output)], result)
    assert '<meta charset="utf-8">' in report
    assert '<caption>Processed supplier records</caption>' in report
    assert 'scope="col"' in report and '<strong>2.75</strong>' in report
    assert report.count("<tr>") == 9
    unsafe = '{"accepted":["<script>alert(1)</script>"],"rejected":[],"unmatched":[],"exact_total":"0"}'
    generated = run([sys.executable, "-I", "-S", str(output)], unsafe)
    assert "<script>" not in generated
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in generated


def test_compiled_embeds_same_runtime_asset_without_an_adjacent_js_file(tmp_path):
    source = tmp_path / "asset.pa"
    source.write_text('import "std/dom" as dom\nsay dom.runtime()\n', encoding="utf-8")
    output = tmp_path / "asset.py"
    assert main(["compile", str(source), "-o", str(output)]) == 0
    assert run([sys.executable, "-m", "nexpro.cli", "run", str(source)]) == run([sys.executable, "-I", "-S", str(output)])

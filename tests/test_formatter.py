from nexpro.cli import main


def test_formatter_can_check_and_write_without_changing_literals(tmp_path):
    path = tmp_path / "main.pa"
    original = b'if true\r\n\tsay "line  \r\n\tinside"\r\n\tpass  \r\nend   '
    path.write_bytes(original)
    assert main(["fmt", "--check", str(path)]) == 1
    assert path.read_bytes() == original
    assert main(["fmt", "--write", str(path)]) == 0
    assert path.read_bytes() == b'if true\r\n\tsay "line  \r\n\tinside"\r\n    pass\r\nend\r\n'
    assert main(["fmt", "--check", str(path)]) == 0


def test_formatter_preserves_invalid_source_on_write(tmp_path):
    path = tmp_path / "main.pa"
    original = b'if true\n\tpass  \n'
    path.write_bytes(original)
    assert main(["fmt", "--write", str(path)]) == 1
    assert path.read_bytes() == original

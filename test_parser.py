from pathlib import Path

import pytest

from config_parser import ConfigError, read_pairs


def test_missing_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        read_pairs(str(tmp_path / "nope.txt"))


def test_valid_file(tmp_path: Path) -> None:
    cfg = tmp_path / "ok.txt"
    cfg.write_text("# comentario\n\nWIDTH=20\nHEIGHT = 15\n")
    assert read_pairs(str(cfg)) == {"WIDTH": "20", "HEIGHT": "15"}


def test_line_without_equals(tmp_path: Path) -> None:
    cfg = tmp_path / "bad.txt"
    cfg.write_text("WIDTH=20\nlixo\n")
    with pytest.raises(ConfigError) as info:
        read_pairs(str(cfg))
    assert "line 2" in str(info.value)


def test_comments_and_blank_lines_ignored(tmp_path: Path) -> None:
    cfg = tmp_path / "hash_or_empty.txt"
    cfg.write_text("# so comentario\n\n  \n# outro\n")
    assert read_pairs(str(cfg)) == {}


def test_duplicate_key(tmp_path: Path) -> None:
    cfg = tmp_path / "duplicate_key.txt"
    cfg.write_text("WIDTH=1\nWIDTH=2\n")
    with pytest.raises(ConfigError) as info:
        read_pairs(str(cfg))
    assert "line 2" in str(info.value)


def test_equal_within_value(tmp_path: Path) -> None:
    cfg = tmp_path / "equal_in_value.txt"
    cfg.write_text("OUTPUT_FILE=a=b.txt\n")
    assert read_pairs(str(cfg)) == {"OUTPUT_FILE": "a=b.txt"}


def test_on_windows(tmp_path: Path) -> None:
    cfg = tmp_path / "windows.txt"
    cfg.write_bytes(b"WIDTH=20\r\n")
    assert read_pairs(str(cfg)) == {"WIDTH": "20"}


def test_directory_instead_of_file(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        read_pairs(str(tmp_path))


def test_binary_file(tmp_path: Path) -> None:
    cfg = tmp_path / "bin.txt"
    cfg.write_bytes(b"\xff\xfe\x00\x80")
    with pytest.raises(ConfigError):
        read_pairs(str(cfg))

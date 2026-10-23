from pathlib import Path

import pytest

from app.config_parser import ConfigError, build_config, read_pairs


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


VALID = {
    "WIDTH": "20", "HEIGHT": "15", "ENTRY": "0,0", "EXIT": "19,14",
    "OUTPUT_FILE": "maze.txt", "PERFECT": "True",
}


def test_valid_config() -> None:
    cfg = build_config(VALID)
    assert (cfg.width, cfg.height) == (20, 15)
    assert cfg.exit_ == (19, 14)
    assert cfg.perfect is True
    assert cfg.seed is None


def test_missing_key_is_named() -> None:
    pairs = dict(VALID)
    del pairs["EXIT"]
    with pytest.raises(ConfigError) as info:
        build_config(pairs)
        assert "EXIT" in str(info.value)


@pytest.mark.parametrize("key, value", [
    ("WIDTH", "0"), ("WIDTH", "abc"), ("WIDTH", "1.5"), ("WIDTH", ""),
    ("WIDTH", "501"), ("HEIGHT", "-3"),
    ("ENTRY", "1"), ("ENTRY", "a,b"), ("ENTRY", "1,2,3"),
    ("ENTRY", "20,0"), ("EXIT", "0,15"), ("EXIT", "0,0"),
    ("PERFECT", "maybe"), ("OUTPUT_FILE", ""), ("SEED", "x"),
])
def test_invalid_values(key: str, value: str) -> None:
    with pytest.raises(ConfigError):
        build_config({**VALID, key: value})


def test_lowercase_keys_accepted(tmp_path: Path) -> None:
    cfg = tmp_path / "lower.txt"
    cfg.write_text("width=20\nHeight = 15\n")
    assert read_pairs(str(cfg)) == {"WIDTH": "20", "HEIGHT": "15"}


def test_duplicate_key_ignores_case(tmp_path: Path) -> None:
    cfg = tmp_path / "dup.txt"
    cfg.write_text("WIDTH=1\nwidth=2\n")
    with pytest.raises(ConfigError):
        read_pairs(str(cfg))

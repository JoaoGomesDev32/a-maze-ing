from pathlib import Path

import pytest

from app.output_writer import OutputError, write_output


def test_two_cells(tmp_path: Path) -> None:
    out = tmp_path / "maze.txt"
    grid = [[13, 7]]
    write_output(str(out), grid, (0, 0), (1, 0), "E")
    assert out.read_text() == "D7\n\n0,0\n1,0\nE\n"


def test_unwritable_path(tmp_path: Path) -> None:
    with pytest.raises(OutputError):
        write_output(
            str(tmp_path / "no" / "maze.txt"), [[15]], (0, 0), (0, 0), ""
        )

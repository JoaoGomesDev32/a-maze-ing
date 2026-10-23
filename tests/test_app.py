from pathlib import Path

import pytest

import a_maze_ing
from a_maze_ing import main, make_maze
from app.config_parser import Config


class FakeMaze:
    """Gerador falso, para testar a app sem o engine."""

    grid = [[13, 7]]
    pattern: set[tuple[int, int]] = set()

    def generate(self) -> None:
        """Não faz nada."""

    def solve(self) -> str:
        """Caminho fixo."""
        return "E"


def test_wrong_argument_count() -> None:
    assert main(["a_maze_ing.py"]) == 1


def test_missing_config(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["a_maze_ing.py", "nope.txt"]) == 1
    assert "cannot read" in capsys.readouterr().err


def test_menu_and_output(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    out = tmp_path / "o.txt"
    cfg = tmp_path / "c.txt"
    cfg.write_text(
        f"WIDTH=2\nHEIGHT=1\nENTRY=0,0\nEXIT=1,0\n"
        f"OUTPUT_FILE={out}\nPERFECT=True\n"
    )
    monkeypatch.setattr(a_maze_ing, "make_maze",
                        lambda config, seed: FakeMaze())
    answers = iter(["2", "3", "9", "4"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    assert main(["a_maze_ing.py", str(cfg)]) == 0
    assert out.read_text() == "D7\n\n0,0\n1,0\nE\n"


def test_regenerate_calls_make_maze_again(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    out = tmp_path / "o.txt"
    cfg = tmp_path / "c.txt"
    cfg.write_text(
        f"WIDTH=2\nHEIGHT=1\nENTRY=0,0\nEXIT=1,0\n"
        f"OUTPUT_FILE={out}\nPERFECT=True\n"
    )
    seeds: list[int | None] = []

    def fake_make(config: Config, seed: int | None) -> FakeMaze:
        seeds.append(seed)
        return FakeMaze()

    monkeypatch.setattr(a_maze_ing, "make_maze", fake_make)
    answers = iter(["1", "4"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    assert main(["a_maze_ing.py", str(cfg)]) == 0
    assert len(seeds) == 2
    assert seeds[0] is None
    assert isinstance(seeds[1], int)


def make_config(perfect: bool) -> Config:
    """Config 20x15 sem arquivos envolvidos, só para testar a ponte."""
    return Config(width=20, height=15, entry=(0, 0), exit_=(19, 14),
                  output_file="unused.txt", perfect=perfect, seed=1)


def count_passages(grid: list[list[int]]) -> int:
    """Conta passagens abertas (só E e S, para contar cada uma uma vez)."""
    return sum((not cell & 2) + (not cell & 4)
               for row in grid for cell in row)


def test_bridge_passes_perfect_flag() -> None:
    perfect = make_maze(make_config(True), 1)
    playable = make_maze(make_config(False), 1)
    free = 20 * 15 - len(perfect.pattern)
    assert count_passages(perfect.grid) == free - 1
    assert count_passages(playable.grid) > free - 1


def test_regenerate_error_keeps_running(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
        capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "o.txt"
    cfg = tmp_path / "c.txt"
    cfg.write_text(
        f"WIDTH=2\nHEIGHT=1\nENTRY=0,0\nEXIT=1,0\n"
        f"OUTPUT_FILE={out}\nPERFECT=True\n"
    )
    calls: list[int | None] = []

    def fake_make(config: Config, seed: int | None) -> FakeMaze:
        calls.append(seed)
        if len(calls) == 2:
            raise ValueError("maze too small for Pac-Man mode")
        return FakeMaze()

    monkeypatch.setattr(a_maze_ing, "make_maze", fake_make)
    answers = iter(["1", "4"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    assert main(["a_maze_ing.py", str(cfg)]) == 0
    assert "too small" in capsys.readouterr().err
    assert len(calls) == 2


def test_output_file_path_walks_from_entry_to_exit(
        monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    out = tmp_path / "maze.txt"
    cfg = tmp_path / "c.txt"
    cfg.write_text(
        f"WIDTH=20\nHEIGHT=15\nENTRY=0,0\nEXIT=19,14\n"
        f"OUTPUT_FILE={out}\nPERFECT=False\nSEED=3\n"
    )
    monkeypatch.setattr("builtins.input", lambda prompt="": "4")
    assert main(["a_maze_ing.py", str(cfg)]) == 0
    lines = out.read_text().split("\n")
    grid = [[int(c, 16) for c in row] for row in lines[:15]]
    x, y = map(int, lines[16].split(","))
    end_x, end_y = map(int, lines[17].split(","))
    moves = {"N": (1, 0, -1), "E": (2, 1, 0), "S": (4, 0, 1), "W": (8, -1, 0)}
    for letter in lines[18]:
        bit, dx, dy = moves[letter]
        assert not grid[y][x] & bit
        x, y = x + dx, y + dy
    assert (x, y) == (end_x, end_y)

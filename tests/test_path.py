from app.display import build_canvas
from mazegen.generator import DIRS, LETTERS, MazeGenerator

ENTRY = (0, 0)
EXIT = (19, 14)
BY_LETTER = {letter: bit for bit, letter in LETTERS.items()}


def make_solved() -> tuple[MazeGenerator, str]:
    """Gera um labirinto perfeito 20x15 e o caminho de ENTRY a EXIT."""
    gen = MazeGenerator(20, 15, perfect=True, seed=42)
    gen.generate()
    return gen, gen.solve(ENTRY, EXIT)


def test_solution_goes_through_open_walls() -> None:
    gen, path = make_solved()
    x, y = ENTRY
    for letter in path:
        bit = BY_LETTER[letter]
        assert not gen.grid[y][x] & bit
        dx, dy = DIRS[bit]
        x, y = x + dx, y + dy
    assert (x, y) == EXIT


def test_path_is_drawn_only_on_corridors() -> None:
    gen, path = make_solved()
    plain = build_canvas(gen.grid, ENTRY, EXIT, path, False, gen.pattern)
    marked = build_canvas(gen.grid, ENTRY, EXIT, path, True, gen.pattern)
    dots = 0
    for row_plain, row_marked in zip(plain, marked):
        for before, after in zip(row_plain, row_marked):
            if after == ".":
                dots += 1
                assert before == " "
    assert dots == 2 * len(path) - 1

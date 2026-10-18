import pytest

from mazegen.generator import E, MazeGenerator, N, S, W

Grid = list[list[int]]


def make_gen(width: int, height: int, seed: int = 1) -> MazeGenerator:
    """Gera um labirinto e devolve o grid."""
    gen = MazeGenerator(width, height, seed=seed)
    gen.generate()
    return gen


def count_passages(grid: Grid) -> int:
    """Conta paredes abertas (cada passagem uma vez: só E e S)."""
    return sum(
        (not cell & E) + (not cell & S)
        for row in grid for cell in row
    )


def block_is_open(grid: Grid, x: int, y: int) -> bool:
    """True se o bloco 3x3 com canto em (x, y) não tem parede interna."""
    for j in range(3):
        for i in range(3):
            cell = grid[y + j][x + i]
            if i < 2 and cell & E:
                return False
            if j < 2 and cell & S:
                return False
    return True


def has_open_3x3(grid: Grid) -> bool:
    """True se existe algum bloco 3x3 totalmente aberto."""
    height, width = len(grid), len(grid[0])
    return any(
        block_is_open(grid, x, y)
        for y in range(height - 2)
        for x in range(width - 2)
    )


def test_open_3x3_helper() -> None:
    assert has_open_3x3([[0] * 3 for _ in range(3)])
    assert not has_open_3x3([[15] * 3 for _ in range(3)])


SIZES = [(1, 1), (2, 2), (10, 8), (25, 25)]


@pytest.mark.parametrize("width, height", SIZES)
def test_perfect_has_n_minus_1_passages(width: int, height: int) -> None:
    gen = make_gen(width, height)
    free = width * height - len(gen.pattern)
    assert count_passages(gen.grid) == free - 1


def test_same_seed_same_maze() -> None:
    assert make_gen(10, 8, seed=7).grid == make_gen(10, 8, seed=7).grid


@pytest.mark.parametrize("width, height", SIZES)
def test_walls_coherent_and_borders_closed(width: int, height: int) -> None:
    grid = make_gen(width, height).grid
    for y in range(height):
        for x in range(width):
            cell = grid[y][x]
            if x + 1 < width:
                assert bool(cell & E) == bool(grid[y][x + 1] & W)
            if y + 1 < height:
                assert bool(cell & S) == bool(grid[y + 1][x] & N)
    for x in range(width):
        assert grid[0][x] & N
        assert grid[height - 1][x] & S
    for y in range(height):
        assert grid[y][0] & W
        assert grid[y][width - 1] & E


def test_generate_twice_stays_perfect() -> None:
    gen = make_gen(10, 8)
    gen.generate()
    free = 10 * 8 - len(gen.pattern)
    assert count_passages(gen.grid) == free - 1


def test_pattern_fits_from_9x7() -> None:
    assert len(make_gen(9, 7).pattern) == 20
    assert make_gen(8, 7).pattern == set()
    assert make_gen(9, 6).pattern == set()


def test_pattern_cells_are_fully_closed() -> None:
    gen = make_gen(20, 15)
    assert gen.pattern
    assert all(gen.grid[y][x] == 15 for x, y in gen.pattern)


def test_non_perfect_has_no_open_3x3() -> None:
    for seed in range(1, 21):
        gen = MazeGenerator(20, 15, perfect=False, seed=seed)
        gen.generate()
        assert not has_open_3x3(gen.grid)

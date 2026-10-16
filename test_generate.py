import pytest

from mazegen.generator import E, MazeGenerator, N, S, W

Grid = list[list[int]]


def make_grid(width: int, height: int, seed: int = 1) -> Grid:
    """Gera um labirinto e devolve o grid."""
    gen = MazeGenerator(width, height, seed=seed)
    gen.generate()
    return gen.grid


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
    grid = make_grid(width, height)
    assert count_passages(grid) == width * height - 1


def test_same_seed_same_maze() -> None:
    assert make_grid(10, 8, seed=7) == make_grid(10, 8, seed=7)


@pytest.mark.parametrize("width, height", SIZES)
def test_walls_coherent_and_borders_closed(width: int, height: int) -> None:
    grid = make_grid(width, height)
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
    gen = MazeGenerator(10, 8, seed=1)
    gen.generate()
    gen.generate()
    assert count_passages(gen.grid) == 10 * 8 - 1

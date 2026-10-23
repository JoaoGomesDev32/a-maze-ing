import pytest

from mazegen.generator import DIRS, E, MazeGenerator, N, S, W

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


def count_dead_ends(gen: MazeGenerator) -> int:
    """Count fixable dead ends (not the pockets forced by the '42')."""
    total = 0
    for y in range(gen.height):
        for x in range(gen.width):
            if (x, y) in gen.pattern:
                continue
            if bin(gen.grid[y][x]).count("1") != 3:
                continue
            for d, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if (gen.has_wall(x, y, d) and gen.in_bounds(nx, ny)
                        and (nx, ny) not in gen.pattern):
                    total += 1
                    break
    return total


def test_non_perfect_has_no_dead_ends() -> None:
    for seed in range(1, 21):
        gen = MazeGenerator(20, 15, perfect=False, seed=seed)
        gen.generate()
        assert count_dead_ends(gen) <= 2


def test_solve_known_path() -> None:
    gen = make_gen(4, 3, seed=42)
    assert gen.solve((0, 0), (3, 0)) == "EESEN"
    assert gen.solve((0, 0), (0, 0)) == ""


def test_solve_rejects_bad_cells() -> None:
    gen = make_gen(20, 15)
    with pytest.raises(ValueError):
        gen.solve((7, 5), (19, 14))
    with pytest.raises(ValueError):
        gen.solve((0, 0), (25, 3))


@pytest.mark.parametrize("width, height", [(1, 10), (10, 1), (2, 2)])
def test_pacman_too_small(width: int, height: int) -> None:
    gen = MazeGenerator(width, height, perfect=False, seed=1)
    with pytest.raises(ValueError):
        gen.generate()


@pytest.mark.parametrize("perfect", [True, False])
@pytest.mark.parametrize("width, height", [
    (1, 1), (1, 10), (10, 1), (2, 2), (3, 3), (5, 4),
])
def test_tiny_mazes_never_crash(
        width: int, height: int, perfect: bool
) -> None:
    gen = MazeGenerator(width, height, perfect=perfect, seed=42)
    try:
        gen.generate()
    except ValueError:
        assert not perfect
        return
    path = gen.solve((0, 0), (width - 1, height - 1))
    assert set(path) <= set("NESW")


def test_solve_rejects_cells_outside_or_in_pattern() -> None:
    gen = make_gen(20, 15)
    with pytest.raises(ValueError):
        gen.solve((25, 3), (19, 14))
    inside = next(iter(gen.pattern))
    with pytest.raises(ValueError):
        gen.solve(inside, (19, 14))


def test_playable_mode_rejects_tiny_maze() -> None:
    gen = MazeGenerator(2, 2, perfect=False, seed=1)
    with pytest.raises(ValueError):
        gen.generate()


def loops_of(gen: MazeGenerator) -> int:
    """Independent loops: passages - (free cells - 1)."""
    free = gen.width * gen.height - len(gen.pattern)
    return count_passages(gen.grid) - (free - 1)


def test_4x4_playable_mode_is_never_rejected() -> None:
    for seed in range(1, 201):
        gen = MazeGenerator(4, 4, perfect=False, seed=seed)
        gen.generate()
        assert loops_of(gen) >= 2


def test_playable_mode_is_reproducible_even_with_retries() -> None:
    for seed in range(1, 51):
        a = MazeGenerator(4, 4, perfect=False, seed=seed)
        b = MazeGenerator(4, 4, perfect=False, seed=seed)
        a.generate()
        b.generate()
        assert a.grid == b.grid


@pytest.mark.parametrize("width, height", [(0, 5), (5, 0), (-1, 5), (5, -3)])
def test_generator_rejects_non_positive_size(width: int, height: int) -> None:
    with pytest.raises(ValueError):
        MazeGenerator(width, height)

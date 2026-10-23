import random
from collections import deque

N, E, S, W = 1, 2, 4, 8

DIRS: dict[int, tuple[int, int]] = {
    N: (0, -1), E: (1, 0), S: (0, 1), W: (-1, 0)
}
OPPOSITE: dict[int, int] = {N: S, S: N, E: W, W: E}
LETTERS: dict[int, str] = {N: "N", E: "E", S: "S", W: "W"}
PATTERN_42: list[str] = [
    "#.#.###",
    "#.#...#",
    "###.###",
    "..#.#..",
    "..#.###",
]


MAX_ATTEMPTS = 10


class MazeGenerator:
    """Generate a maze"""

    def __init__(self, width: int, height: int,
                 perfect: bool = True,
                 seed: int | None = None) -> None:
        if width < 1 or height < 1:
            raise ValueError("width and height must be at least 1")
        self.width = width
        self.height = height
        self.perfect = perfect
        self.rng = random.Random(seed)
        self.grid: list[list[int]] = [
            [15] * width for _ in range(height)
        ]
        self.pattern: set[tuple[int, int]] = set()

    def in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) is inside the maze"""
        return 0 <= x < self.width and 0 <= y < self.height

    def has_wall(self, x: int, y: int, d: int) -> bool:
        """Return True if cell (x, y) has a closed wall in direction d"""
        return bool(self.grid[y][x] & d)

    def remove_wall(self, x: int, y: int, d: int) -> None:
        """Open the wall of cell (x, y) in direction d, on both sides"""

        dx, dy = DIRS[d]
        nx, ny = x + dx, y + dy
        if not self.in_bounds(nx, ny):
            return
        self.grid[y][x] &= ~d
        self.grid[ny][nx] &= ~OPPOSITE[d]

    def add_wall(self, x: int, y: int, d: int) -> None:
        """Close the wall of cell (x, y) in direction of d, on both sides"""
        dx, dy = DIRS[d]
        nx, ny = x + dx, y + dy
        if not self.in_bounds(nx, ny):
            return
        self.grid[y][x] |= d
        self.grid[ny][nx] |= OPPOSITE[d]

    def _is_dead_end(self, x: int, y: int) -> bool:
        """Return True if (x, y) is a dead end outside the '42 pattern"""
        if (x, y) in self.pattern:
            return False
        open_walls = 4 - bin(self.grid[y][x]).count("1")
        return open_walls == 1

    def _block_open(self, bx: int, by: int) -> bool:
        """Return True if the 3x3 block with top left (bx, by) has no inner
        wall"""
        for y in range(by, by + 3):
            for x in range(bx, bx + 3):
                if not self.in_bounds(x, y):
                    return False
                if x < bx + 2 and self.has_wall(x, y, E):
                    return False
                if y < by + 2 and self.has_wall(x, y, S):
                    return False
        return True

    def _creates_open_area(self, x: int, y: int) -> bool:
        """Return True if any 3x3 block containing (x, y) is fully open"""
        for by in range(y - 2, y + 1):
            for bx in range(x - 2, x + 1):
                if self._block_open(bx, by):
                    return True
        return False

    def _pattern_cells(self) -> set[tuple[int, int]]:
        """Return the (x, y) cells of the '42' pattern.
        Returns an empty set if the maze is too small to fit it."""

        p_w = len(PATTERN_42[0])
        p_h = len(PATTERN_42)
        ox = self.width // 2 - p_w // 2
        oy = self.height // 2 - p_h // 2
        if (ox < 1 or oy < 1
                or ox + p_w > self.width - 1
                or oy + p_h > self.height - 1):
            return set()
        cells: set[tuple[int, int]] = set()
        for row, line in enumerate(PATTERN_42):
            for col, char in enumerate(line):
                if char == "#":
                    cells.add((ox + col, oy + row))
        return cells

    def _carve(self) -> None:
        """Reset the grid and carve a perfect maze with an iterative DFS"""
        self.grid = [[15] * self.width for _ in range(self.height)]
        self.pattern = self._pattern_cells()
        start = (0, 0)
        visited: set[tuple[int, int]] = {start} | self.pattern
        stack: list[tuple[int, int]] = [start]
        while stack:
            x, y = stack[-1]
            options: list[tuple[int, int, int]] = []
            for d, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if self.in_bounds(nx, ny) and (nx, ny) not in visited:
                    options.append((d, nx, ny))
            if not options:
                stack.pop()
                continue
            d, nx, ny = self.rng.choice(options)
            self.remove_wall(x, y, d)
            visited.add((nx, ny))
            stack.append((nx, ny))

    def generate(self) -> None:
        """Create a maze: a perfect one, or a braided Pac-Man board.

        In Pac-Man mode several attempts are made, all drawn from the same
        seeded generator (so the result is still reproducible), until the
        board has at least two loops.
        """
        if self.perfect:
            self._carve()
            return
        for _ in range(MAX_ATTEMPTS):
            self._carve()
            self.braid()
            if self._count_loops() >= 2:
                return
        raise ValueError("maze too small for Pac-Man mode")

    def braid(self) -> None:
        """Open extra walls to remove dead ends and create loops"""
        dead_ends = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self._is_dead_end(x, y)
        ]
        self.rng.shuffle(dead_ends)
        for x, y in dead_ends:
            if not self._is_dead_end(x, y):
                continue
            options: list[tuple[int, int, int]] = []
            for d, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if (self.in_bounds(nx, ny) and self.has_wall(x, y, d)
                        and (nx, ny) not in self.pattern):
                    options.append((d, nx, ny))
            self.rng.shuffle(options)
            options.sort(key=lambda o: not self._is_dead_end(o[1], o[2]))
            for d, nx, ny in options:
                self.remove_wall(x, y, d)
                if self._creates_open_area(x, y):
                    self.add_wall(x, y, d)
                else:
                    break

    def _count_loops(self) -> int:
        """Return the number of independent loops in the maze"""
        open_walls = sum(
            4 - bin(cell).count("1") for row in self.grid for cell in row
        )
        cells = self.width * self.height - len(self.pattern)
        return open_walls // 2 - (cells - 1)

    def solve(self, start: tuple[int, int], end: tuple[int, int]) -> str:
        """Return the shortest path from start to end as N/E/S/W letters.
        Args:
            start: Starting cell (x, y)
            end: Target cell (x, y)

        Returns:
            The path as a string of N/E/S/W letters

        Raises:
            ValueError: If start or end is outside the maze or inside the '42'
            pattern
            """
        for cell in (start, end):
            if not self.in_bounds(cell[0], cell[1]):
                raise ValueError(f"{cell} is outside the maze")
            if cell in self.pattern:
                raise ValueError(f"{cell} is inside the '42' pattern")
        parent: dict[tuple[int, int], tuple[tuple[int, int], int]] = {}
        seen: set[tuple[int, int]] = {start}
        queue: deque[tuple[int, int]] = deque([start])
        while queue:
            x, y = queue.popleft()
            if (x, y) == end:
                break
            for d, (dx, dy) in DIRS.items():
                nx, ny = x + dx, y + dy
                if self.has_wall(x, y, d) or (nx, ny) in seen:
                    continue
                seen.add((nx, ny))
                parent[(nx, ny)] = ((x, y), d)
                queue.append((nx, ny))
        if end not in seen:
            return ""
        path: list[str] = []
        cell = end
        while cell != start:
            prev, d = parent[cell]
            path.append(LETTERS[d])
            cell = prev
        path.reverse()
        return "".join(path)

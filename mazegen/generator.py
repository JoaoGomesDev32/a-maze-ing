import random
from collections import deque

N, E, S, W = 1, 2, 4, 8

DIRS: dict[int, tuple[int, int]] = {
    N: (0, -1), E: (1, 0), S: (0, 1), W: (-1, 0)
}
OPPOSITE: dict[int, int] = {N: S, S: N, E: W, W: E}


class MazeGenerator:
    """Generate a maze"""

    def __init__(self, width: int, height: int,
                 seed: int | None = None) -> None:
        self.width = width
        self.height = height
        self.rng = random.Random(seed)
        self.grid: list[list[int]] = [
            [15] * width for _ in range(height)
        ]

    def in_bounds(self, x: int, y: int) -> bool:
        """Return True if (x, y) is inside the maze"""
        return 0 <= x < self.width and 0 <= y < self.height

    def remove_wall(self, x: int, y: int, d: int) -> None:
        """Open the wall of cell (x, y) in direction d, on both sides"""

        dx, dy = DIRS[d]
        nx, ny = x + dx, y + dy
        if not self.in_bounds(nx, ny):
            return
        self.grid[y][x] &= ~d
        self.grid[ny][nx] &= ~OPPOSITE[d]

    def generate(self) -> None:
        """Create a perfect maze with an iterative DFS"""
        start = (0, 0)
        visited: set[tuple[int, int]] = {start}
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


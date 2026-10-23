# mazegen

Reusable maze generator. Standard library only, Python 3.10+.

## Install

    pip install mazegen-1.0.0-py3-none-any.whl

## Basic usage

    from mazegen import MazeGenerator

    maze = MazeGenerator(20, 15)          # 20x15, random each run
    maze.generate()
    path = maze.solve((0, 0), (19, 14))   # e.g. "ESSEN..."

## Custom parameters

    maze = MazeGenerator(
        30, 20,           # width, height (in cells)
        perfect=False,    # True: perfect maze, False: Pac-Man board
        seed=42,          # same seed -> same maze; None -> random
    )
    maze.generate()

Calling `generate()` again builds a new maze from scratch; the sequence of
mazes is still reproducible from the seed.

## Accessing the structure and a solution

- `maze.grid[y][x]`: one integer (0-15) per cell. Bit 0 = North, 1 = East,
  2 = South, 3 = West; `1` means the wall is closed
  (`from mazegen.generator import N, E, S, W`).
- `maze.pattern`: set of `(x, y)` cells of the "42" (empty if it does not fit).
- `maze.has_wall(x, y, d)`: `True` if the cell has a wall in direction `d`.
- `maze.solve(start, end)`: shortest path as a string of `N`, `E`, `S`, `W`
  (`""` if `start == end`).

## Errors

- `MazeGenerator(...)` raises `ValueError` if `width` or `height` is less
  than 1.
- `generate()` raises `ValueError` if `perfect=False` and no attempt (up to
  10, all reproducible from the seed) gives at least two loops, for example
  in a 2x2 maze.
- `solve()` raises `ValueError` if a cell is outside the maze or inside
  the "42".

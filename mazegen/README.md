# mazegen

Reusable maze generator. Standard library only, Python 3.10+.

## Install

    pip install mazegen-1.0.0-py3-none-any.whl

## Basic usage

    from mazegen import MazeGenerator

    maze = MazeGenerator(20, 15, perfect=True, seed=42)
    maze.generate()
    path = maze.solve((0, 0), (19, 14))

## Parameters

- `width`, `height`: size in cells.
- `perfect`: `True` builds a perfect maze (one path between any two cells);
  `False` builds a playable board with loops and no dead ends.
- `seed`: same seed on a new instance gives the same maze.

## Result

- `maze.grid[y][x]`: one integer per cell. Bit 0 = North, 1 = East,
  2 = South, 3 = West; `1` means the wall is closed.
- `maze.pattern`: set of `(x, y)` cells of the "42" (empty if it does not fit).
- `maze.solve(start, end)`: shortest path as a string of `N`, `E`, `S`, `W`.
  Raises `ValueError` if a cell is outside the maze or inside the "42".

## Notes

- `generate()` can be called again; it rebuilds the grid from scratch.
- With `perfect=False`, `generate()` raises `ValueError` if the maze is too
  small to have at least 2 loops.
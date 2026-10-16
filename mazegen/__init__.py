from .generator import MazeGenerator

def __init__(self, width: int, height: int,
              seed: int | None = None) -> None:
    self.width = width
    self.height = height
    self.rng = random.Random(seed)
    self.grid: list[list[int]] = [
        [15] * width for _ in range(height)
    ]
    


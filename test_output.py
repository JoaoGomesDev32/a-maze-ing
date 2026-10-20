from mazegen import MazeGenerator
from output_writer import write_output

W, H, = 1, 10
PERFECT = False

m = MazeGenerator(W, H, perfect=PERFECT, seed=42)
m.generate()
entry = (0, 0)
exit_ = (W - 1, H - 1)
path = m.solve(entry, exit_)
write_output("maze.txt", m.grid, entry, exit_, path)
print("written, path length:", len(path))



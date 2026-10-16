from mazegen import MazeGenerator
from output_writer import write_output

m = MazeGenerator(20, 15, perfect=True, seed=123)
m.generate()
entry = (0, 0)
exit_ = (19, 14)
path = m.solve(entry, exit_)
write_output("maze.txt", m.grid, entry, exit_, path)
print("written, path length:", len(path))



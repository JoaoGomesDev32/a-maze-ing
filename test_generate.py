from mazegen import MazeGenerator

m = MazeGenerator(20, 15, seed=42)
m.generate()
for row in m.grid:
    print("".join(format(cell, "x") for cell in row))

open_walls = sum(4 - bin(cell).count("1") for row in m.grid for cell in row)
print("passages:", open_walls // 2)
print(m.solve((0, 0), (3, 0)))
print(m.solve((0, 0), (3, 2)))
print(repr(m.solve((0, 0), (0, 0))))
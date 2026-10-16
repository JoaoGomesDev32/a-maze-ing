from mazegen import MazeGenerator

m = MazeGenerator(20, 15, seed=42)
m.generate()

for entry in [(0, 0), (7, 5), (25, 3)]:
    try:
        print(entry, "->", m.solve(entry, (19, 14))[:10], "...")
    except ValueError as error:
        print(entry, "-> Error:", error)
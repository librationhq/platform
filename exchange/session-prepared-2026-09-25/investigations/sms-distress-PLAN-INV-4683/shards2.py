import pathlib, sys
T = pathlib.Path(sys.argv[1]) / "packages/spine/tests"
HEAVY = ("test_pipeline", "test_workorder", "test_console", "test_damper", "test_confession")
mods = sorted(p.stem for p in T.glob("test*.py"))
heavy = sorted((m for m in HEAVY if m in mods), key=lambda m: (-(T / f"{m}.py").stat().st_size, m))
rest = sorted(set(mods) - set(heavy))
sh = [[] for _ in range(6)]
for i, m in enumerate(heavy + rest):
    sh[i % 6].append(m)
for i, s in enumerate(sh, 1):
    print(i, " ".join(x.replace("test_", "") for x in s))
print("last:", rest[-1], "next index shard:", len(heavy + rest) % 6 + 1)

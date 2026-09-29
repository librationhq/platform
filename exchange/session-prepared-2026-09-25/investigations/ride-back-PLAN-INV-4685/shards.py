import pathlib, sys
W2 = pathlib.Path(sys.argv[1])
TESTS = W2 / "packages/spine/tests"
HEAVY = ("test_pipeline", "test_workorder", "test_console", "test_damper", "test_confession")
def mods(extra=()):
    m = sorted(p.stem for p in TESTS.glob("test*.py")) + list(extra)
    return sorted(set(m))
def partition(modules, n=6):
    heavy = sorted((m for m in HEAVY if m in modules), key=lambda m: (-(TESTS / f"{m}.py").stat().st_size, m))
    rest = sorted(set(modules) - set(heavy))
    shards = [[] for _ in range(n)]
    for i, module in enumerate(heavy + rest):
        shards[i % n].append(module)
    return shards
def where(shards, name):
    for i, s in enumerate(shards):
        if name in s: return i + 1
base = mods()
print("modules:", len(base))
s = partition(base)
for name in ("test_governed_handoff", "test_verification", "test_living_loop", "test_notice_page", "test_journey_5_verifier_establishes"):
    print(name, "shard", where(s, name))
for cand in (["test_ride_back"], ["test_ride_back", "test_journey_6_reporter_asked"], ["test_ride_back", "test_ride_back_story"]):
    s2 = partition(mods(cand))
    moved = sum(1 for m in base if where(s, m) != where(s2, m))
    print(cand, [where(s2, c) for c in cand], "modules that change shard:", moved, "governed_handoff ->", where(s2, "test_governed_handoff"))

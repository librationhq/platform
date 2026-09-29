import sys
names = [l.strip() for l in open(sys.argv[1]) if l.strip()]
# HEAVY sizes: heavy modules are unchanged by Cut C; order them by W2 file size
import pathlib
TESTS = pathlib.Path(sys.argv[2]) / "packages/spine/tests"
HEAVY = ("test_pipeline", "test_workorder", "test_console", "test_damper", "test_confession")
def partition(modules, n=6):
    heavy = sorted((m for m in HEAVY if m in modules), key=lambda m: (-(TESTS / f"{m}.py").stat().st_size, m))
    rest = sorted(set(modules) - set(heavy))
    shards = [[] for _ in range(n)]
    for i, m in enumerate(heavy + rest):
        shards[i % n].append(m)
    return shards
def where(s, x):
    for i, sh in enumerate(s):
        if x in sh: return i + 1
s = partition(names)
print("CutC modules", len(names), "governed_handoff", where(s, "test_governed_handoff"), "races", where(s, "test_governed_handoff_races"))
for cand in (["test_ride_back"], ["test_ride_back", "test_ride_back_story"], ["test_ride_back", "test_journey_6_the_reporter_is_asked"]):
    s2 = partition(sorted(set(names + cand)))
    print(cand, [where(s2, c) for c in cand], "moved:", sum(1 for m in names if where(s, m) != where(s2, m)), "gh:", where(s2, "test_governed_handoff"), "races:", where(s2, "test_governed_handoff_races"))
    for i, sh in enumerate(s2):
        print("  shard", i+1, len(sh))

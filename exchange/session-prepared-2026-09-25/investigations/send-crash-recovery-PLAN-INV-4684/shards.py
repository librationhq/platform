import pathlib, sys
W2 = pathlib.Path(sys.argv[1])
TESTS = W2 / "packages/spine/tests"
HEAVY = ("test_pipeline", "test_workorder", "test_console", "test_damper", "test_confession")
def partition(modules, n, sizes):
    heavy = sorted((m for m in HEAVY if m in modules), key=lambda m: (-sizes[m], m))
    rest = sorted(set(modules) - set(heavy))
    shards = [[] for _ in range(n)]
    for i, m in enumerate(heavy + rest):
        shards[i % n].append(m)
    return shards
mods = sorted(p.stem for p in TESTS.glob("test*.py"))
sizes = {m: (TESTS / f"{m}.py").stat().st_size for m in mods}
for label, extra in (("W2 as is", None), ("with test_send_crash_recovery", "test_send_crash_recovery")):
    ms = list(mods) + ([extra] if extra else [])
    sz = dict(sizes); 
    if extra: sz[extra] = 0
    sh = partition(ms, 6, sz)
    print(label, "modules:", len(ms))
    for k, s in enumerate(sh, 1):
        flags = [m for m in s if m in ("test_governed_handoff", "test_governed_handoff_races", "test_send_crash_recovery", "test_journey_4_maintainer_recovers", "test_living_loop")]
        print(f"  shard {k}: {len(s)} modules; watched: {flags}")
a = partition(mods, 6, sizes)
ms = mods + ["test_send_crash_recovery"]; sz = dict(sizes); sz["test_send_crash_recovery"] = 0
b = partition(ms, 6, sz)
home_a = {m: k for k, s in enumerate(a, 1) for m in s}
home_b = {m: k for k, s in enumerate(b, 1) for m in s}
moved = sorted(m for m in mods if home_a[m] != home_b[m])
print("modules whose shard changes:", len(moved))
for k in range(1, 7):
    ins = [m for m in moved if home_b[m] == k]
    outs = [m for m in moved if home_a[m] == k]
    print(f"  shard {k}: gains {ins} loses {outs}")

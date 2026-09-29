import importlib.util, sys, pathlib
W2 = pathlib.Path("/Users/deepankerseth/.codex/worktrees/platform-landing/Libration AI Platform")
spec = importlib.util.spec_from_file_location("ss", W2 / "evals" / "statespec_shards.py")
ss = importlib.util.module_from_spec(spec); spec.loader.exec_module(ss)
mods = ss.discover()
def where(mods, label):
    sh = ss.partition(mods, 6)
    print(label, "modules:", len(mods))
    for i, s in enumerate(sh, 1):
        marks = [m for m in s if m in ("test_governed_handoff", "test_governed_handoff_races", "test_overlay_release", "test_stranger") or m.startswith("test_handoff")]
        print(f"  shard {i}: {len(s)} modules; of interest: {marks}")
    return sh
base = where(mods, "W2 tip")
with4691 = sorted(set(mods) | {"test_overlay_release"})
s1 = where(with4691, "W2 + test_overlay_release (4691)")
for name in ("test_handoff_amendment", "test_governed_handoff_seam", "test_seam_restoration"):
    s2 = where(sorted(set(with4691) | {name}), f"+ new module {name}")
    moved = sum(1 for i in range(6) for m in s1[i] if m not in s2[i])
    print("   modules that change shard vs 4691 tip:", moved)

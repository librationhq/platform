import pathlib, sys
T = pathlib.Path(sys.argv[1]) / "packages/spine/tests"
HEAVY = ("test_pipeline", "test_workorder", "test_console", "test_damper", "test_confession")
mods = sorted(p.stem for p in T.glob("test*.py"))
extra = sys.argv[2:]
mods = sorted(set(mods) | set(extra))
def part(mods, n=6):
    heavy = sorted((m for m in HEAVY if m in mods), key=lambda m: (-(T / f"{m}.py").stat().st_size, m))
    rest = sorted(set(mods) - set(heavy))
    sh = [[] for _ in range(n)]
    for i, m in enumerate(heavy + rest):
        sh[i % n].append(m)
    return sh
sh = part(mods)
print("modules", len(mods))
for i, s in enumerate(sh, 1):
    marks = [m for m in s if m in ("test_governed_handoff", "test_governed_handoff_races", "test_journey_1_member_reports", "test_living_loop", "test_sms_help", "test_deflection_channel") or m in extra]
    print(i, len(s), marks)

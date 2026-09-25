# JP-4 driver: CI's own 6-shard partition, each module run SERIALLY as its own
# `python3 -m unittest` process under ONE private worker (container
# spine-intake-test-pg-9404, port 14905). Exit status read from returncode.
import os, re, subprocess, sys, time, json, pathlib
W = "/Users/deepankerseth/Work/.libration-platform-worktrees/jp-4"
OUT = pathlib.Path(sys.argv[1])
ORDER = sys.argv[2:]  # optional explicit module order
sys.path.insert(0, W + "/evals")
import statespec_shards as ss  # import only; main() not called, no lock taken
mods = ss.discover()
shards = ss.partition(mods, 6)
assert not ss.check_complete(mods, shards)
shard_of = {m: i for i, s in enumerate(shards, 1) for m in s}
(OUT / "partition.json").write_text(json.dumps({"n_modules": len(mods), "shards": shards}, indent=1))
order = list(ORDER) + [m for s in shards for m in s if m not in ORDER]
assert sorted(order) == sorted(mods), "order must be exactly the suite"
env = dict(os.environ, SPINE_TEST_WORKER="9404", PYTHONDONTWRITEBYTECODE="1")
res = OUT / "results.tsv"
t0 = time.time()
for m in order:
    s = time.time()
    p = subprocess.run([sys.executable, "-B", "-m", "unittest", f"packages.spine.tests.{m}"],
                       cwd=W, env=env, capture_output=True, text=True)
    dt = time.time() - s
    (OUT / f"{m}.log").write_text(p.stdout + p.stderr)
    txt = p.stdout + p.stderr
    ran = re.findall(r"^Ran \d+ tests? in [\d.]+s", txt, re.M)
    fin = re.findall(r"^(OK.*|FAILED.*)$", txt, re.M)
    with res.open("a") as fh:
        fh.write(f"{m}\tshard{shard_of.get(m)}\trc={p.returncode}\t{ran[-1] if ran else 'NO-RAN-LINE'}\t{fin[-1] if fin else 'NO-VERDICT-LINE'}\t{dt:.1f}s\n")
with res.open("a") as fh:
    fh.write(f"#DONE total_wall={time.time()-t0:.1f}s modules={len(order)}\n")

#!/usr/bin/env python3
"""Re-seat the Vision, contract and floors pins from the FINAL bytes at every live site, and
bind evals/check_pins.py's post-act sha256 in D-078 (the append-only circularity ledger).

Run AFTER every edit is final and BEFORE committing, from the worktree's top level. The order
takes each digest only after everything it covers is final:
  1. VISION   = sha256(1_Vision.md); FLOORS = sha256(exchange/MERGED_FLOORS_PROPOSAL.md)
  2. CAMPAIGN_CONTRACT.md: the START MANIFEST's `1_Vision.md` row -> VISION (the contract covers it)
  3. CONTRACT = sha256(CAMPAIGN_CONTRACT.md)
  4. evals/check_pins.py: VISION_SHA256, CONTRACT_SHA256 and FLOORS_SHA256
  5. tools/session.py: VISION_SHA_PREFIX
  6. 3_Engineering.md §18's covenant file pin (re-pinned, dated, the prior pin kept in the
     row's own history: the same bytes vault-mirror.py writes into the master's row);
     AGENTS.md and CLAUDE.md INITIATE step 1 (the mirrored pair: one identical edit);
     exchange/THE_HANDOFF.md §9.1
  7. POST     = sha256(evals/check_pins.py)
  8. DECISIONS.md: the post-act block inside D-078, just before D-079
The seven Vision sites are every LIVE pin `git grep -n 19c6fc0a origin/main` finds; its other
hits are history (D-078's earlier blocks, changelog rows, the freeze snapshot, dated records,
evidence) and are never rewritten. The floors digest has one LIVE site, FLOORS_SHA256:
`git grep -n 7b3892ba origin/main` finds it and history only (D-078's v1.20 block, the freeze
snapshot, dated evidence maps). The contract's START MANIFEST floors row names the constant,
not its value, so the contract's digest does not wait on the floors; it refuses if that changes.

Every anchor is counted in memory before the first byte is written; any count other than 1
refuses and writes nothing. Idempotent: with nothing changed it writes nothing. Run again after
a later edit, it moves every site from the value in force to the new final bytes and updates
the four digests in its own (uncommitted) D-078 block.
"""
from __future__ import annotations
import datetime, hashlib, pathlib, re, sys

ROOT = pathlib.Path.cwd()
ENACTED = "2026-09-24"  # the §18 row's re-pin date; vault-mirror.py writes the same row into the master
MARK = "the 2026-09-24 enactment's post-act pins"
D079 = "\n---\n\n## D-079 "
FLOORS = "exchange/MERGED_FLOORS_PROPOSAL.md"
WRITES = ["CAMPAIGN_CONTRACT.md", "evals/check_pins.py", "tools/session.py", "3_Engineering.md",
          "AGENTS.md", "CLAUDE.md", "exchange/THE_HANDOFF.md", "DECISIONS.md"]

def die(m): print("REFUSED:", m); sys.exit(2)
if not (ROOT / ".git").exists(): die("run this from the worktree's top level")
for p in WRITES + ["1_Vision.md", FLOORS]:
    if not (ROOT / p).is_file(): die(f"{p}: not a file here")

before = {p: (ROOT / p).read_bytes().decode("utf-8") for p in WRITES}
now = dict(before)                     # every edit happens here, in memory, first
def sub(p, old, new):
    n = now[p].count(old)
    if n != 1: die(f"{p}: the anchor should occur exactly once and occurs {n}×:\n  {old[:160]!r}")
    now[p] = now[p].replace(old, new)
def sha(p): return hashlib.sha256(now[p].encode("utf-8")).hexdigest()
def pin(name):
    m = re.findall(rf'^{name} = "([0-9a-f]{{64}})"$', now["evals/check_pins.py"], re.M)
    if len(m) != 1: die(f"evals/check_pins.py: {name} should be assigned exactly once; found {len(m)}")
    return m[0]

cur_vis, cur_con, cur_flo = pin("VISION_SHA256"), pin("CONTRACT_SHA256"), pin("FLOORS_SHA256")  # in force here
marks = before["DECISIONS.md"].count(MARK)
if marks > 1: die(f"DECISIONS.md carries this enactment's post-act block {marks}×; keep one")
rerun = marks == 1

# 1. the covenant's and the floors' digests, from their final bytes
vis = hashlib.sha256((ROOT / "1_Vision.md").read_bytes()).hexdigest()
flo = hashlib.sha256((ROOT / FLOORS).read_bytes()).hexdigest()
if not rerun and vis == cur_vis: die("1_Vision.md still has the pinned bytes; run apply_drafts.py (act 6) first")
if not rerun and flo == cur_flo: die(f"{FLOORS} still has the pinned bytes; run apply_drafts.py (act 11) first")
if cur_flo[:8] in now["CAMPAIGN_CONTRACT.md"]:
    die("CAMPAIGN_CONTRACT.md now carries the floors digest, so it must be re-seated before CONTRACT; this script does not")

# 2. the contract's START MANIFEST row, BEFORE the contract's digest is taken
sub("CAMPAIGN_CONTRACT.md", f"| `1_Vision.md` | `VISION_SHA256` in `evals/check_pins.py` — `{cur_vis[:8]}…` |",
                            f"| `1_Vision.md` | `VISION_SHA256` in `evals/check_pins.py` — `{vis[:8]}…` |")
# 3. the contract's digest
con = sha("CAMPAIGN_CONTRACT.md")
# 4. the enforcement root's three constants
sub("evals/check_pins.py", f'VISION_SHA256 = "{cur_vis}"', f'VISION_SHA256 = "{vis}"')
sub("evals/check_pins.py", f'CONTRACT_SHA256 = "{cur_con}"', f'CONTRACT_SHA256 = "{con}"')
#    and the contract ladder's comment, which labelled "this value" v1.21's (door 4492, A5)
sub("evals/check_pins.py",
    "# History: bb8b5149… (D-077 seating) → f508e55a… (v1.20, D-078) → this value\n"
    "# (v1.21, 2026-08-19: the oracle-core row moves from a relation to the §22\n"
    "# constant below, FO-1 order 4). Post-act shas recorded in the append-only D-078.",
    f"# History: bb8b5149… (D-077 seating) → f508e55a… (v1.20, D-078) → {cur_con[:8]}…\n"
    "# (v1.21, 2026-08-19: the oracle-core row moves from a relation to the §22\n"
    "# constant below, FO-1 order 4) → this value (Amendment 2, the software buildout\n"
    "# sequence, 2026-09-24, ruling 66). Post-act shas recorded in the append-only D-078.")
sub("evals/check_pins.py", f'FLOORS_SHA256 = "{cur_flo}"', f'FLOORS_SHA256 = "{flo}"')
# 5. the session tool's prefix (`session.py verify` reads it)
sub("tools/session.py", f'VISION_SHA_PREFIX = "{cur_vis[:16]}"', f'VISION_SHA_PREFIX = "{vis[:16]}"')
# 6. the four other files
HIST = "`8bf3546d…` A2 2026-07-29 · `8dff0fc1…` A1 2026-07-08)"
if rerun:   # already re-pinned and dated: only the digest moves
    sub("3_Engineering.md", f"pinned sha256 `{cur_vis}` (whole file, post-Amendment-4 text;",
                            f"pinned sha256 `{vis}` (whole file, post-Amendment-4 text;")
else:
    sub("3_Engineering.md",
        f"pinned sha256 `{cur_vis}` (whole file, post-Amendment-3 text; re-pinned 2026-07-30 at Vision "
        f"Amendment 3 — prior pins {HIST}",
        f"pinned sha256 `{vis}` (whole file, post-Amendment-4 text; re-pinned {ENACTED} at Vision "
        f"Amendment 4, the co-keeper's seat — prior pins `{cur_vis[:8]}…` A3 2026-07-30 · {HIST}")
for p in ("AGENTS.md", "CLAUDE.md"):   # the mirrored pair: the identical edit in both
    sub(p, f"`shasum -a 256 1_Vision.md` must begin `{cur_vis[:16]}`.",
           f"`shasum -a 256 1_Vision.md` must begin `{vis[:16]}`.")
sub("exchange/THE_HANDOFF.md", f"vision's sha must begin `{cur_vis[:16]}`.", f"vision's sha must begin `{vis[:16]}`.")
# 7. the enforcement root's post-act digest
post = sha("evals/check_pins.py")
# 8. D-078
d = now["DECISIONS.md"]
if rerun:
    i = d.index(MARK); j = d.find(D079, i)
    if j < 0: die("DECISIONS.md: D-079 does not follow this enactment's post-act block")
    old_post = re.findall(r"`evals/check_pins\.py` \(the enforcement root, post-act\): sha256 `([0-9a-f]{64})`", d[i:j])
    if len(old_post) != 1: die("DECISIONS.md: this enactment's block should name check_pins.py's post-act sha256 once")
    blk = d[i:j]
    for old, new in ((cur_con, con), (cur_vis, vis), (cur_flo, flo), (old_post[0], post)):
        if blk.count(old) != 1: die(f"DECISIONS.md: {old[:16]}… should occur once in this enactment's block")
        blk = blk.replace(old, new)
    now["DECISIONS.md"] = d[:i] + blk + d[j:]
else:
    if d.count(D079) != 1: die(f"DECISIONS.md: the D-079 heading should occur once after a rule; found {d.count(D079)}")
    today = datetime.date.today().isoformat()
    block = f"""
**APPENDED {today} — {MARK} (the same circularity
ledger, third entry).** The founder's own commit of {today} enacts Amendment 2 of the
contract (the software buildout sequence, answer 30 of 2026-09-14, ruling 66 of
2026-09-24), the fourth amendment of the covenant (the co-keeper's seat, answer 36,
ruling 87) and his amendment of the floors' law 4 for Phase 1 (floors law 7, ruling 96),
executed by the accountable hand under his supervised exception, ruling 98 of 2026-09-24,
the words adopted by him. The lines above stand unedited; these are the new values:
- `CAMPAIGN_CONTRACT.md` (amended — Amendment 2, and its START MANIFEST's `1_Vision.md` row): sha256 `{con}` (prior: `{cur_con[:8]}…`, v1.21 above) — pinned as CONTRACT_SHA256.
- `1_Vision.md` (amended — the fourth amendment): sha256 `{vis}` (prior: `{cur_vis[:8]}…`) — pinned as VISION_SHA256, and re-seated in this same act at all seven live sites that carry the Vision pin: `evals/check_pins.py` (VISION_SHA256), `tools/session.py` (VISION_SHA_PREFIX), `3_Engineering.md` §18 (the covenant file pin, re-pinned dated, the prior kept in its history), `CAMPAIGN_CONTRACT.md` (the START MANIFEST row), `AGENTS.md` and `CLAUDE.md` (INITIATE step 1, the mirrored pair) and `exchange/THE_HANDOFF.md` (§9.1). The rows that record the prior value as history are not rewritten.
- `{FLOORS}` (amended — law 4 for Phase 1, recorded under its law 7; no floor number changes): sha256 `{flo}` (prior: `{cur_flo[:8]}…`, v1.20 above) — pinned as FLOORS_SHA256, re-seated in this same act at its one live site, `evals/check_pins.py`; the contract's START MANIFEST floors row names the constant, not its value. The rows that record the prior value as history are not rewritten.
- `evals/check_pins.py` (the enforcement root, post-act): sha256 `{post}`.
"""
    now["DECISIONS.md"] = d.replace(D079, block + D079)

changed = [p for p in WRITES if now[p] != before[p]]
if not changed:
    print("nothing to do: every pin site already carries the final bytes' digests"); sys.exit(0)
for p in changed: (ROOT / p).write_bytes(now[p].encode("utf-8"))
print(("re-seated again after a later edit" if rerun else "re-seated") + f": {cur_vis[:8]}… -> {vis[:8]}… (Vision), "
      f"{cur_con[:8]}… -> {con[:8]}… (contract), {cur_flo[:8]}… -> {flo[:8]}… (floors); "
      f"wrote {len(changed)} file(s): " + ", ".join(changed))
print("VISION_SHA256  ", vis); print("CONTRACT_SHA256", con); print("FLOORS_SHA256  ", flo); print("check_pins.py  ", post)

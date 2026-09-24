#!/usr/bin/env python3
"""The vault acts after the founder's enacting commit has merged — run by the FOUNDER, never by a hand.

The hand never writes in the vault (ruling 68); this script exists so that the founder's
mirror is one guarded command instead of five hand edits. It refuses on any drift, prints
every change it makes, and commits nothing: he reads `git diff` in the vault and commits.

    python3 vault-mirror.py <platform checkout at the MERGED main> [--vault <vault git root>] [--place-declaration]

What it does, in order, each step verified before it writes:
  1. VISION MIRROR (E4.1): the master `1_Truth/1_Vision.md` must equal the PRIOR platform
     Vision (sha 19c6fc0a…) and the platform's Vision must equal the NEW pin in the
     platform's `evals/check_pins.py`; then the platform file is copied over the master,
     byte for byte.
  2. COVENANT PIN ROW: the master `1_Truth/3_Engineering.md` §18 covenant-file pin row is
     re-pinned, dated, with the prior pin kept in the row's own history, exactly as the row's
     words prescribe ("Re-pinned here, dated, at each ratified amendment").
  3. THE PIN CEREMONY'S CONSTANT: `1_Truth/hooks/verify-pins.sh` VISION_SHA is moved to the
     new pin with the prior kept in its comment ("update ONLY alongside a ratified
     amendment's re-pin").
  4. THE §22 SEAL ROW (act 10): printed for him from the platform's `3_Engineering.md`
     (the row carrying the new seal `ae2e290f…`), together with the note that the master's
     template block gaining the Node step is his call. This step edits nothing: the master's
     §18 registry is his to place the row in (the vault's owed "master §18 seal row").
  5. THE DECLARATION (act 6): with `--place-declaration`, copies the platform's
     `VISION-DECLARATION-DRAFT.md` to `1_Truth/decisions/2026-09-24-vision-amendment-4.md`
     for him to write in his own words; otherwise prints the path.
  6. Runs `1_Truth/hooks/verify-pins.sh` and prints its verdict and `git diff --stat`.

Refuses when: the vault's `1_Truth/` has uncommitted changes; a pin does not match; an
anchor is not found exactly once; the platform checkout is not at a commit whose
`check_pins.py` carries a Vision pin different from 19c6fc0a… (i.e. the amendment has not
merged). Reversal: `git -C <vault> checkout -- 1_Truth/` before committing.
"""
from __future__ import annotations
import hashlib, pathlib, re, shutil, subprocess, sys

OLD_VISION = "19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0"
DEFAULT_VAULT = pathlib.Path.home() / "Work" / "Libration Docs"

def die(m): print("REFUSED:", m); sys.exit(2)
def sha(p: pathlib.Path) -> str: return hashlib.sha256(p.read_bytes()).hexdigest()

args = [a for a in sys.argv[1:] if not a.startswith("--")]
flags = [a for a in sys.argv[1:] if a.startswith("--")]
if not args: die("give the platform checkout path (at the merged main) as the first argument")
plat = pathlib.Path(args[0]).resolve()
vault = DEFAULT_VAULT
if "--vault" in flags: die("write --vault=<path>")
for f in flags:
    if f.startswith("--vault="): vault = pathlib.Path(f.split("=", 1)[1]).expanduser().resolve()
place_decl = "--place-declaration" in flags
truth = vault / "1_Truth"
for p in (plat / "1_Vision.md", plat / "3_Engineering.md", plat / "evals" / "check_pins.py",
          truth / "1_Vision.md", truth / "3_Engineering.md", truth / "hooks" / "verify-pins.sh"):
    if not p.is_file(): die(f"missing: {p}")

# the vault must be clean under 1_Truth/ (other untracked directories are his and ignored here)
st = subprocess.run(["git", "-C", str(vault), "status", "--porcelain", "--", "1_Truth"], capture_output=True, text=True)
if st.returncode != 0: die("the vault is not a git repository at " + str(vault))
if st.stdout.strip(): die("the vault's 1_Truth/ has uncommitted changes; commit or stash them first:\n" + st.stdout)

# the platform's new pin, read from the enforcement root (never typed here)
cp = (plat / "evals" / "check_pins.py").read_text(encoding="utf-8")
m = re.search(r'^VISION_SHA256 = "([0-9a-f]{64})"$', cp, re.M)
if not m: die("VISION_SHA256 not found in the platform's evals/check_pins.py")
NEW_VISION = m.group(1)
if NEW_VISION == OLD_VISION: die("the platform still carries the prior Vision pin; the enacting commit has not merged here")
if sha(plat / "1_Vision.md") != NEW_VISION: die("the platform's 1_Vision.md does not match its own pin; wrong checkout?")

# 1. Vision mirror
mv = truth / "1_Vision.md"
if sha(mv) != OLD_VISION: die(f"the master 1_Vision.md is not at the prior pin ({sha(mv)[:16]}…); mirror by hand")
shutil.copyfile(plat / "1_Vision.md", mv)
if sha(mv) != NEW_VISION: die("the copy did not produce the new pin")
print("1. mirrored 1_Truth/1_Vision.md ->", NEW_VISION[:16] + "…")

# 2. the covenant pin row in the master's §18
me = truth / "3_Engineering.md"
t = me.read_text(encoding="utf-8")
old_row = ("pinned sha256 `" + OLD_VISION + "` (whole file, post-Amendment-3 text; re-pinned 2026-07-30 at Vision "
           "Amendment 3 — prior pins `8bf3546d…` A2 2026-07-29 · `8dff0fc1…` A1 2026-07-08)")
if t.count(old_row) != 1: die(f"the covenant pin row anchor occurs {t.count(old_row)}× in the master 3_Engineering.md (expected 1)")
new_row = ("pinned sha256 `" + NEW_VISION + "` (whole file, post-Amendment-4 text; re-pinned 2026-09-24 at Vision "
           "Amendment 4, the co-keeper's seat — prior pins `" + OLD_VISION[:8] + "…` A3 2026-07-30 · `8bf3546d…` A2 2026-07-29 · "
           "`8dff0fc1…` A1 2026-07-08)")
me.write_text(t.replace(old_row, new_row), encoding="utf-8")
print("2. re-pinned the master's §18 covenant-file pin row, dated, prior kept")

# 3. the pin ceremony's constant
vp = truth / "hooks" / "verify-pins.sh"
s = vp.read_text(encoding="utf-8")
old_c = 'VISION_SHA="' + OLD_VISION + '"  # post-Amendment-3 (priors: 8bf3546d… A2 · 8dff0fc1… A1)'
if s.count(old_c) != 1: die(f"verify-pins.sh VISION_SHA anchor occurs {s.count(old_c)}× (expected 1)")
vp.write_text(s.replace(old_c, 'VISION_SHA="' + NEW_VISION + '"  # post-Amendment-4 (priors: 19c6fc0a… A3 · 8bf3546d… A2 · 8dff0fc1… A1)'), encoding="utf-8")
print("3. verify-pins.sh VISION_SHA -> new pin, priors kept in the comment")

# 4. the §22 seal row for the master's §18 — printed, not placed
pe = (plat / "3_Engineering.md").read_text(encoding="utf-8")
rows = [ln for ln in pe.splitlines() if "ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a" in ln and ln.lstrip().startswith("- **§22")]
print("4. the platform's new §22 seal row (act 10), for the master's §18 — place it by your hand, and decide whether the master's TEMPLATE block gains the Node step:")
for ln in rows: print("   ", ln[:200] + ("…" if len(ln) > 200 else ""))
if not rows: print("    (no row carrying the new seal was found in the platform's 3_Engineering.md; check that act 10 merged)")

# 5. the declaration
decl = truth / "decisions" / "2026-09-24-vision-amendment-4.md"
src = plat / "exchange" / "enacting-2026-09-24" / "VISION-DECLARATION-DRAFT.md"
if place_decl:
    if decl.exists(): die(f"{decl} already exists")
    shutil.copyfile(src, decl); print("5. placed the declaration DRAFT at", decl, "— write it in your own words before committing")
else:
    print("5. the declaration goes at", decl, "(re-run with --place-declaration to copy the hand's draft there)")

# 6. the ceremony
r = subprocess.run(["bash", str(vp)], capture_output=True, text=True)
print("6. verify-pins.sh:", "OK" if r.returncode == 0 else "FAILED", (r.stdout + r.stderr).strip()[-600:])
print(subprocess.run(["git", "-C", str(vault), "diff", "--stat", "--", "1_Truth"], capture_output=True, text=True).stdout)
print("Now read `git -C", str(vault), "diff -- 1_Truth` and commit in the vault yourself. Reversal before committing: git -C", str(vault), "checkout -- 1_Truth/")

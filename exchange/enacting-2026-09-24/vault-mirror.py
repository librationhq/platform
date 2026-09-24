#!/usr/bin/env python3
"""The vault acts after the founder's enacting commit has merged — run by the FOUNDER, never by a hand.

The hand never writes in the vault (ruling 68); this script exists so that the founder's
mirror is one guarded command instead of five hand edits. It is ATOMIC: every check and
every new byte sequence is computed first, and only when all of them pass does it write —
three files, bytes for bytes, in one pass. It commits nothing.

**Read this before running it.** Measured 2026-09-24 18:1x IST under ruling 98's fifteenth note:
the vault's only automation is `1_Truth/hooks/stall-check.sh` (a launchd job every six hours that
reads the platform's last commit time) and the pre-commit hook that runs `verify-pins.sh`; nothing
commits or pushes on a write. What this script writes stays in the working tree until a commit,
and is reversible with `git checkout -- 1_Truth/`. The declaration is the founder's own words;
this script only prints where it goes.

    python3 vault-mirror.py <platform checkout at the MERGED main> [--vault=<vault git root>]

What it does, in order (all checks first; then the three writes):
  1. VISION MIRROR (E4.1): the master `1_Truth/1_Vision.md` must equal the PRIOR platform
     Vision (sha 19c6fc0a…) and the platform's Vision must equal the NEW pin in the
     platform's `evals/check_pins.py`; the platform file's bytes replace the master's.
  2. COVENANT PIN ROW: the master `1_Truth/3_Engineering.md` §18 covenant-file pin row is
     re-pinned, dated, the prior pin kept in the row's own history ("Re-pinned here, dated,
     at each ratified amendment").
  3. THE PIN CEREMONY'S CONSTANT: `1_Truth/hooks/verify-pins.sh` VISION_SHA moves to the new
     pin, the prior kept in its comment.
  4. THE §22 SEAL ROW (act 10): printed from the platform's `3_Engineering.md` for your
     placement in the master's §18 (the vault's owed "master §18 seal row"); the master's
     template block gaining the Node step is your call. Nothing is written for this step.
  5. THE DECLARATION (act 6): the path is printed; you write it in your own words.
  6. Runs `1_Truth/hooks/verify-pins.sh` and prints its verdict and `git diff --stat`.

Refuses, before any write, when: the vault's `1_Truth/` has uncommitted changes; a pin does
not match; an anchor is not found exactly once; the platform checkout still carries the
prior Vision pin. Reversal before committing: `git -C <vault> checkout -- 1_Truth/`.
"""
from __future__ import annotations
import hashlib, pathlib, re, subprocess, sys

OLD_VISION = "19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0"
NEW_SEAL = "ae2e290f6285936c215d80fd7a9776483fe1b54111515f4d8ee3e0d3ff653f9a"
DEFAULT_VAULT = pathlib.Path.home() / "Work" / "Libration Docs"

def die(m): print("REFUSED:", m); sys.exit(2)
def sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()

args = [a for a in sys.argv[1:] if not a.startswith("--")]
flags = [a for a in sys.argv[1:] if a.startswith("--")]
if not args: die("give the platform checkout path (at the merged main) as the first argument")
if "--place-declaration" in flags: die("this script no longer places the draft declaration: write it in your own words at the path it prints")
plat = pathlib.Path(args[0]).resolve()
vault = DEFAULT_VAULT
for f in flags:
    if f.startswith("--vault="): vault = pathlib.Path(f.split("=", 1)[1]).expanduser().resolve()
    elif f != "--place-declaration": die("unknown flag " + f)
truth = vault / "1_Truth"
paths = {
    "plat_vis": plat / "1_Vision.md", "plat_eng": plat / "3_Engineering.md", "plat_pins": plat / "evals" / "check_pins.py",
    "vis": truth / "1_Vision.md", "eng": truth / "3_Engineering.md", "hook": truth / "hooks" / "verify-pins.sh",
}
for k, p in paths.items():
    if not p.is_file(): die(f"missing: {p}")

# ── every check, before any write ───────────────────────────────────────────────────────
st = subprocess.run(["git", "-C", str(vault), "status", "--porcelain", "--", "1_Truth"], capture_output=True, text=True)
if st.returncode != 0: die("the vault is not a git repository at " + str(vault))
if st.stdout.strip(): die("the vault's 1_Truth/ has uncommitted changes; commit or set them aside first:\n" + st.stdout)

cp = paths["plat_pins"].read_bytes().decode("utf-8")
m = re.search(r'^VISION_SHA256 = "([0-9a-f]{64})"$', cp, re.M)
if not m: die("VISION_SHA256 not found in the platform's evals/check_pins.py")
NEW_VISION = m.group(1)
if NEW_VISION == OLD_VISION: die("the platform still carries the prior Vision pin; the enacting commit has not merged here")
plat_vis_bytes = paths["plat_vis"].read_bytes()
if sha(plat_vis_bytes) != NEW_VISION: die("the platform's 1_Vision.md does not match its own pin; wrong checkout?")

vis_bytes = paths["vis"].read_bytes()
if sha(vis_bytes) != OLD_VISION: die(f"the master 1_Vision.md is not at the prior pin ({sha(vis_bytes)[:16]}…); mirror by hand")

eng_bytes = paths["eng"].read_bytes()
old_row = ("pinned sha256 `" + OLD_VISION + "` (whole file, post-Amendment-3 text; re-pinned 2026-07-30 at Vision "
           "Amendment 3 — prior pins `8bf3546d…` A2 2026-07-29 · `8dff0fc1…` A1 2026-07-08)").encode("utf-8")
if eng_bytes.count(old_row) != 1: die(f"the covenant pin row anchor occurs {eng_bytes.count(old_row)}× in the master 3_Engineering.md (expected 1)")
new_row = ("pinned sha256 `" + NEW_VISION + "` (whole file, post-Amendment-4 text; re-pinned 2026-09-24 at Vision "
           "Amendment 4, the co-keeper's seat, by the accountable hand under the founder's supervised exception, ruling 98 of "
           "2026-09-24 — his ruling, the hand's keystrokes — prior pins `" + OLD_VISION[:8] + "…` A3 2026-07-30 · `8bf3546d…` A2 2026-07-29 · "
           "`8dff0fc1…` A1 2026-07-08)").encode("utf-8")
new_eng_bytes = eng_bytes.replace(old_row, new_row)

hook_bytes = paths["hook"].read_bytes()
old_c = ('VISION_SHA="' + OLD_VISION + '"  # post-Amendment-3 (priors: 8bf3546d… A2 · 8dff0fc1… A1)').encode("utf-8")
if hook_bytes.count(old_c) != 1: die(f"verify-pins.sh VISION_SHA anchor occurs {hook_bytes.count(old_c)}× (expected 1)")
new_hook_bytes = hook_bytes.replace(old_c, ('VISION_SHA="' + NEW_VISION + '"  # post-Amendment-4 (priors: 19c6fc0a… A3 · 8bf3546d… A2 · 8dff0fc1… A1); re-seated by the hand under ruling 98, his ruling').encode("utf-8"))

# ── the three writes, bytes for bytes, only now ────────────────────────────────────────
paths["vis"].write_bytes(plat_vis_bytes)
paths["eng"].write_bytes(new_eng_bytes)
paths["hook"].write_bytes(new_hook_bytes)
if sha(paths["vis"].read_bytes()) != NEW_VISION: die("the Vision copy did not produce the new pin (partial write; restore with git checkout -- 1_Truth/)")
print("1. mirrored 1_Truth/1_Vision.md ->", NEW_VISION[:16] + "…")
print("2. re-pinned the master's §18 covenant-file pin row, dated, prior kept")
print("3. verify-pins.sh VISION_SHA -> new pin, priors kept in the comment")

# ── printed, not written ───────────────────────────────────────────────────────────────
pe = paths["plat_eng"].read_bytes().decode("utf-8", errors="replace")
rows = [ln for ln in pe.splitlines() if NEW_SEAL in ln and ln.lstrip().startswith("- **§22")]
print("4. the platform's new §22 seal row (act 10), for the master's §18 — place it by your hand, and decide whether the master's TEMPLATE block gains the Node step:")
for ln in rows: print("   ", ln[:200] + ("…" if len(ln) > 200 else ""))
if not rows: print("    (no row carrying the new seal was found in the platform's 3_Engineering.md; check that act 10 merged)")
print("5. the declaration goes at", truth / "decisions" / "2026-09-24-vision-amendment-4.md", "— write it in your own words (the hand's draft is exchange/enacting-2026-09-24/VISION-DECLARATION-DRAFT.md on the platform, to read, not to copy)")

r = subprocess.run(["bash", str(paths["hook"])], capture_output=True, text=True)
print("6. verify-pins.sh:", "OK" if r.returncode == 0 else "FAILED", (r.stdout + r.stderr).strip()[-600:])
print(subprocess.run(["git", "-C", str(vault), "diff", "--stat", "--", "1_Truth"], capture_output=True, text=True).stdout)
print("Now read `git -C", str(vault), "diff -- 1_Truth` and commit in the vault yourself. Reversal before committing: git -C", str(vault), "checkout -- 1_Truth/")

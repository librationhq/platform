"""THE MANIFEST ROWS records edit (before the founder's stamp): §2.7's DEPLOY row to `sheets/`; §2.8's stale marker on BOOK_II struck-and-amended.
Usage: python3 window-manifest-rows.py <repo> [--dry]   — asserts each target occurs exactly once; refuses a dirty tree unless --dry."""
import re, subprocess, sys
repo = sys.argv[1]; dry = "--dry" in sys.argv
p = f"{repo}/crucible/BOOK_0_MANIFEST.md"; s = open(p, encoding="utf-8").read(); orig = s
if not dry:
    assert subprocess.run(["git", "-C", repo, "status", "--porcelain"], capture_output=True, text=True).stdout == "", "tree dirty"
# 1. §2.7 — the two deploy sheets live under sheets/ (moved there in 8a6a2fb; never at the root at any tip the bind list was written for)
old1 = "| `DEPLOY_COUNCIL.md`, `DEPLOY_RUNBOOK.md` | the deploy shape and **the unruled two-gate reading** |"
new1 = "| `sheets/DEPLOY_COUNCIL.md`, `DEPLOY_RUNBOOK.md` | the deploy shape and **the unruled two-gate reading** — path amended 2026-09-02: both sheets live under `sheets/` (added there in `8a6a2fb`, never at the root); the bare second name inherits the first's directory by §1's reading rule; the freeze refused `BOUND PATH ABSENT` on the old row |"
assert s.count(old1) == 1, f"§2.7 row: {s.count(old1)} matches"; s = s.replace(old1, new1)
# 2. §2.8 — BOOK_II exists; the optional marker is stale. The reading rule matches the phrase as a substring, so the amendment must not carry it verbatim.
m = re.findall(r"^\| `crucible/BOOK_II_THE_RATIFIED_DESIGN\.md` \|.*$", s, flags=re.M)
assert len(m) == 1, f"§2.8 BOOK_II row: {len(m)} matches"; row = m[0]
assert "not yet written" in row, "the BOOK_II row carries no stale marker"
newrow = row.replace("**not yet written**", "~~not yet written~~ written (marker amended 2026-09-02: the file exists at `c69d67b`, 133860 bytes; the earlier mark read not-yet-written)", 1)
assert newrow != row, "the bold marker was not found in the BOOK_II row"
s = s.replace(row, newrow, 1)
# 3. nothing else moves; the §4 fence untouched
def fence4(x):
    i = x.index("## §4"); j = x.index("```", i); k = x.index("```", j + 3); return x[j:k + 3]
assert fence4(orig) == fence4(s), "the §4 fence moved"
assert s.count("⌁") == orig.count("⌁") and s.count("⚑") == orig.count("⚑"), "a mark moved"
changed = sum(1 for a, b in zip(orig.split("\n"), s.split("\n")) if a != b) + abs(len(orig.split("\n")) - len(s.split("\n")))
assert changed == 2, f"expected exactly 2 changed lines, got {changed}"
if dry:
    print("DRY: 2 lines would change; §4 fence and marks unchanged"); print(new1); print(newrow)
else:
    open(p, "w", encoding="utf-8").write(s); print("manifest rows amended: §2.7 path → sheets/; §2.8 marker struck-and-amended (2 lines)")

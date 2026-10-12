*Saved verbatim by the orchestrating hand from worker 4967's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:16 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4967. FD-1 register entry. The work is committed locally on `claude/fd1-web-4912` in `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7`. It is not pushed, per the brief.

**Commit:** `92198a6599bc51e4b27d3ae0a8dbb1318df0ba9d` on `683fe6269`. Numstat `58 0 exchange/CHECKER_CHANGES.md`, with no deletions. The file is now 783 lines, sha256 `855989cba1d4d3e5`. The trailers parse (`git interpret-trailers --parse`).

**Where the brief and the doors disagree**
- **Door a did not refuse.** The brief lists the refusing rounds as a, h, k. Door a is SAFE (a :181). The doors that refused are c, h, k, n and o. The entry quotes all five headings and records that round 1 refused nothing. Door b's A1 is what showed the checker had to change.
- **J2 does not move the pins.** The brief says J2 changes the bundle. J2's tip `3762bdd41` changes the built bundle, but it changes neither pinned file: `git diff --quiet a2eed0dfb claude/j2-render-token-4944 -- web/index.html web/src/main.tsx` gave rc=0. The pins hash those two source files, not the bundle. The entry says this and quotes J2's own "bundle sha" lines.
- **The tip has no door.** No door has judged `683fe6269`. The re-checks judged `8f45b8306`. I measured that the two have the same AST (`ast.dump` equal, `True`).
- **The doors' revert range drops a commit.** Doors q and q2 wrote it as `be16fd47a..`. In git that range leaves `be16fd47a` itself out. The entry gives `0bd5164df..683fe6269`, which covers eight commits.

**Rounds**

| round | doors | verdicts | what refused |
|---|---|---|---|
| 1 `f2c1efb43` | a 4851, b 4852 | SAFE, SAFE | — (b A1: oracle red by bytes) |
| 2 cure 2 | c 4856, d 4857, e 4858 | REFUSED, SAFE, SAFE | c B1: hidden production 911 line |
| 3 cure 3 | f 4877, g 4878, h 4879 | SAFE, SAFE, REFUSED | h B1: four hidings un-refused |
| 4 cures 4–5 | i 4891, j 4892, k 4893 | SAFE, SAFE, REFUSED | k B1: stray `<html>` |
| 5 cure 6 | l 4904, m 4905, n 4906 | SAFE, SAFE, REFUSED | n B1: id moved after `#root` |
| 6 cure 7 | o 4917, p 4918, q 4919 | REFUSED, SAFE, SAFE | o B1: mode rule's reach overclaimed |
| 7 cure 7c | o2, p2, q2 | SAFE ×3 | — |

**Module runs at `92198a659`**
- `test_member_surface_floor`: rc=0, `Ran 4 tests in 0.027s` / `OK`.
- `test_suite_integrity`: rc=0, `Ran 6 tests in 38.017s` / `OK`.
- `npm --prefix web test`: rc=0, `Test Files  16 passed (16)` / `Tests  408 passed (408)`. The worktree had no `web/node_modules`. I linked 111 entries from `fd1-web-4848`, whose lockfile blob is the same `51c3e4eb`. I ran the suite once, then removed the links.
- `archmap.py --check`: rc=0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

**Heading, verbatim:**
## 32 · 2026-10-11 — the member-surface floor reads the served header as the "always" line, pins the served page and `main.tsx` whole by sha256, holds a re-pin to the page's shape by byte teeth, and refuses a build- or test-mode branch in every TypeScript and JavaScript file under `web/` but its top-level `node_modules`, `dist` and `.cache` (FD-1; rulings 64, 89, 123 and 235)

**Doors lines, verbatim:**
- **The doors, by worker id, round and verdict** (worker ids distinct from the makers' 4848, 4864 and 4912):
  - Round 1, `f2c1efb43`: a 4851 ordinary SAFE (a :181); b 4852 ruling 64(b) SAFE (b :182).
  - Round 2, cure 2 (`5e11b6a65`, `0133874f9`, `30fc3379e`): c 4856 ordinary **REFUSED** (c :153); d 4857 ruling 123, "**NO: this binds no unreviewed bytes and weakens nothing.**" (d :28), SAFE (d :196); e 4858 ruling 64(b) SAFE (e :235).
  - Round 3, cure 3 (`17d5193fc`, `ae66b7516`, `e697a09ee`, `064a766a0`, `37608dc4d`): f 4877 ordinary SAFE (f :219); g 4878 ruling 64(b) SAFE (g :95); h 4879 ruling 123 "YES, narrowly" (h :23), **REFUSED** (h :150).
  - Round 4, cures 4 and 5 (`8ce9e4ce5`, `f8f1b8870`, `ab2e179d9`, `6d3df41b9`): i 4891 ordinary SAFE (i :203); j 4892 ruling 64(b) SAFE (j :182); k 4893 ruling 123 "YES (narrowly)" (k :20), **REFUSED** (k :146).
  - Round 5, cure 6 (`0bd5164df`): l 4904 ordinary SAFE (l :206); m 4905 ruling 64(b) SAFE (m :64); n 4906 ruling 123 "YES" (n :20), **REFUSED** (n :142).
  - Round 6, cure 7 (`be16fd47a`, `3869bdd17`, `fb5ef8996`, `cd3921f6d`): o 4917 ordinary **REFUSED** (o :116); p 4918 ruling 64(b) SAFE (p :161); q 4919 ruling 123 NO (q :59), SAFE (q :93).
  - Round 7, cure 7c (`d840e84f0`, `b97e7e0f2`, `8f45b8306`), the re-checks: o2 4917 SAFE (o2 :78); p2 4918 SAFE (p2 :83); q2 4919 NO, SAFE (q2 :56). Blocking findings "**None.**" in each (o2 :51, p2 :67, q2 :43).
  - `683fe6269` (cure 7d, comments only, from the three re-checks' wording advisories): **no door has judged it**; its AST equals `8f45b8306`'s (measured here). Named for the landing door.

**End state:** the tree is clean (0 porcelain lines). No container for 4967 exists. No `__pycache__` was left. The launching worktree is unchanged. No walled path was opened.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7 revert --no-edit 92198a6599bc51e4b27d3ae0a8dbb1318df0ba9d`

92198a6599bc51e4b27d3ae0a8dbb1318df0ba9d

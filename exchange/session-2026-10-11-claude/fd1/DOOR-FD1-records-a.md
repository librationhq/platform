*Saved verbatim by the orchestrating hand from worker 4987's SubagentHandback message (DOOR-FD1-records-a, the ordinary door; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:34 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4987, the ordinary door over FD-1 register entry 32 (`92198a659` on `683fe6269`, worktree fd1-web-cure7). The worktree had 0 porcelain lines and HEAD `92198a659` at the end. No container exists for 4987, no `__pycache__` was left, and my scratch directory is deleted. I read all 21 door files whole, plus the maker's entry report, which I treated as a claim.

**The pins, recomputed at `683fe6269`**
- `web/index.html`: 1,742 bytes, blob `2bfb69ff`, sha256 `945636a10c8c…80e4fc`. This equals `_INDEX_SHA256` at :262, asserted at :424–426.
- `web/src/main.tsx`: 647 bytes, blob `77970fb9`, sha256 `8f20baeda094…6c314c14`. This equals `_MAIN_SHA256` at :267, asserted at :427–430.

**The instrument**
- Checker numstat is `280 11`, 306 → 575 lines, sha256 `6b5fbd62…` → `4bc06a6c…`. All seven per-round numstats match.
- The teeth are the seven assertions at :317–332. The mode walk is at :410–423, as the entry describes.
- The mode-token `git grep` at the tip gives rc=1.
- `ast.dump` of the checker at `8f45b8306` equals the one at `683fe6269`: `True`.
- Assertion chain, counted by AST (each `self.assert*` call plus each bare `assert`; `grep` agrees at every tip): 14 → 29 → 33 → 35 → 36 → 26 → 31 → 31. There are four test methods with the same names throughout.

**The rounds**
- Seven rounds and **20** verdicts in 21 files. Door m left a second copy of its report; the hand's note at m :66 names the handback the authoritative text.
- The refusing doors are c (:113, REFUSED :153), h (:95, :150), k (:92, :146), n (:68, :142) and o (:82, :116). Every quoted heading matches word for word.
- Doors a and b are SAFE (a :181, b :182), so the maker's correction of the hand's brief holds.
- Worker ids and each round's commits match `git log`.

**Revert and J2**
- `0bd5164df..683fe6269` is 8 commits, `be16fd47a`…`683fe6269`, and touches only the checker. `be16fd47a..683fe6269` is 7 commits, starting at `3869bdd17`.
- J2: `git diff --quiet a2eed0dfb claude/j2-render-token-4944 -- web/index.html web/src/main.tsx` gives rc=0. J2's numstats are `10 2` (ReportPage.tsx) and `27 0` (a11y.test.tsx). The mode/context grep of J2's ReportPage.tsx gives rc=1. The quoted J2 lines match (M-J2 :73; DOOR-J2-a :60, :107).

**Runs** (Python 3.14.3; the module resolved from the subject worktree)
- Floor: rc=0, `Ran 4 tests in 0.033s` / `OK`.
- `test_suite_integrity`: rc=0, `Ran 6 tests in 41.889s` / `OK`.
- `archmap.py --check`: rc=0, "byte-equal to regeneration".

**The entry, line by line.** Every sentence is true against the bytes and the reports except these eight. Each is followed by a corrected line.
1. "runs first in both tests (:461, :544)". This is false at :544, where the four hook subTests (:508–518) run first. Corrected: "runs first in the root test (:461), and after the hook checks in the router test (:544); in both it runs before the `<SafetyFrame` checks."
2. The upgrade sentence is cited as ":259–260". Corrected: ":260–261".
3. "door a … at :36–37 and :45". The fallback text is at a :46; the entry carried :45 over from q2 :38. Corrected: ":36–37 and :46".
4. "main.tsx … cleared by door d at :45 and :79", under "signed by an ordinary door". Door d is the ruling-123 door; it only tabulates the reviews. Corrected: "reviewed by the Codex product door (:11) and read by door a (:50, SAFE :181) and door b (:146), as tabulated at d :79; digest at d :45." The condition is met in substance.
5. "Hiding by layout or cascade reaches no gate". This is true outside both pins and on a re-pinned page. An unreviewed edit of `index.html` carrying any of these is refused by the index pin; the module itself says "Outside both pins" (:124–130). Qx1 and Qx2 have been red since cure 6 (l :75–76).
6. "Held by the web suite alone: 13 … and F3". F3 is held by nothing (o :39; j :111). Corrected: "13 held by the web suite alone; F3, off-screen, held by nothing, a named ceiling."
7. "each door used local 3.12.14". Door c ran 3.14.3 only (c :149), door d ran the local `python3` (d :194), q and q2 name no interpreter, and a and b ran no Python. Corrected: "the doors that ran 3.12 used local 3.12.14."
8. "J2's tip `3762bdd41`". This was true when the entry was committed at 15:09. At 15:12 the branch moved to `f3700df05`, which changes `CHECKER_CHANGES.md` only (+6/−6). Every J2 measurement holds there too.

## BLOCKING

**None.**

## Advisory

- **A1. Eight wording corrections, listed above as 1–8.** None changes a verdict, a pin, a count or the revert path.
  - Carry the corrected lines into the landing, or append a pointer-back line.
- **A2. "What changed" leaves out two FD-1 edits to the test tooling.**
  - `web/vitest.config.ts` `3 0` (envDir, cacheDir, postcss): b :40–43, "nothing is excluded".
  - `11306b25d`'s five-line `await r.load()` in main's a11y helper. Those lines are inside the stated `23 18`, but the bullet describes only the test replacement (b :55–64, "no assertion changed").
- **A3. No door has judged `683fe6269`, as the entry says.** I measured its AST equal to `8f45b8306`'s, so the landing door judges comment changes only.
- **A4. No branch commit carries `Landing-Basis:`** (count 0 over `a2eed0dfb..92198a659`).
- **A5. The brief's "twenty-one verdicts" is 20 verdicts in 21 files.** The entry itself states no such count.

## Could not verify

- CI's Linux Python 3.12, and any real browser.
- The doors' case sets and web-suite figures. I re-ran none of them and accepted them as the reports carry them.
- The web suite. I did not run it.
- The maker claim at M-FD1-7 :116 (Zc1/Zc2), which I checked only as the line the entry cites.
- Whether the fictional data is clean was checked only on the 58 added lines: no account path, URL, email or phone shape.

SAFE

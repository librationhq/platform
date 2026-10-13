*Saved verbatim by the orchestrating hand from door 5108's round-3 SubagentHandback message (the 64(b)/89/235/123 door's read-only round under the load hold over what REG-1's landing writes, on maker 5103's throwaway 3a61da7d7 over the stand-in's main bedaf65cd: SAFE, BLOCKING none, three advisories, could-not-verify the module and database runs, the real main and CI; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:14 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Its A1 corrects the hand's brief, which wrote "65 keys, 0129 and 0133" of ALLOWED_WEAKENINGS from the maker's RLS count rather than from the bytes (66 keys, no 0133 key owed); the correction is recorded and no landing text carries the wrong figure.*

# DOOR 5108, round 3: the 64(b)/89/235/123 door over what REG-1's landing writes, read on the throwaway

**Verdict: SAFE.** No line the landing writes weakens a check. One correction to your brief: `ALLOWED_WEAKENINGS` has 66 keys and no 0133 key, not "65 keys, 0129 and 0133". The re-key needs none and moves none, and HARDENER-1's 0129 entry is untouched (A1 below).

I am Claude Opus 5.5. This round was read-only under the load hold:
- No test module, no db-apply, no web suite, no `gh`, no fetch.
- Nothing written in H, W, the package, the stand-in or the throwaway. No container.
- The throwaway was read only through `git --git-dir=<L>/tw/.git --no-optional-locks`, as `git archive` exports that excluded `sheets`, `exchange/founder-lane` and `exchange/sealed-lane`. No walled path was opened.
- My scratch was `<S>/scratchpad/5108/r3/`, deleted at the close (`ls`: No such file or directory).

**Open:** 05:08:12 IST, `uptime` load averages 3.73 4.21 4.30. **Close:** 05:13:28 IST, load 4.20 4.05 4.17. The throwaway's HEAD is `3a61da7d793fa6f85a64bdbb59acb0c1032ddb07`, with parent `bedaf65cd2ef2c822e1b10652da854dcfdd6ae3b`. I read the maker's round-3 report first.

**What the landing writes outside `evidence/`** (`diff --numstat --no-renames bedaf65cd 3a61da7d7`):

| File | Change |
|---|---|
| ARCHITECTURE_MAP.md | +13 −4 |
| apply_harness | +46 −0 |
| registry | +48 |
| `0133_the_campus_seats_its_roles.sql` | +177 (added) |
| CHECKER_CHANGES | +35 |
| fix_plan | +40 |
| roles.py | +84 |
| test_access_matrix | +8 −2 |
| test_migrations | +32 −2 |
| test_operator_roles | +277 |
| test_tenant_coherence | +14 −4 |
| HANDOFF_LOG | +6 |

21 paths in all, 9 of them under `evidence/`.

## The charge, item by item

**64(b): the ALWAYS assertion the resolver writes**
- **113 is the corpus count, by the test's own method.** I counted over each export with the tree's `packages/spine/tests/sqltext.py`, which is byte-identical in all three trees (`filecmp` True True), and the test's two regexes:
  - stand-in main `bedaf65cd`: `132 migrations (0001-0132, contiguous True), ALWAYS 112, RLS 64`
  - landed `3a61da7d7`: `133 migrations (0001-0133, contiguous True), ALWAYS 113, RLS 65`
  - per file at the landing: 0129 HARDENER-1 gives 1/0, 0130 gives 3/0, 0131 gives 2/0, 0132 gives 0/0, and `0133_the_campus_seats_its_roles.sql` gives ALWAYS 1, RLS 1
  - REG-1's tip `74ecb4351`: 129 migrations, 107/65
- So "main's 112 + REG-1's +1" equals the merged corpus's 113. The RLS assertion is 65, which equals the corpus's 65 (merged clean from the branch).
- **The resolver refuses when the count is wrong.** `resolve_5103.py` has sha256/16 `dbb6b7c556bbab8c` and 246 lines.
  - `:145-148` `corpus(rev)` counts every `db/migrations/\d{4}_*.sql` with `strip_comments`.
  - `:157-161` refuses unless base, main and tip each assert their own corpus's count.
  - `:162-163` refuses unless REG-1's delta is `(1, 1)`.
  - `:164` writes `NA = ha + da`.
  - `:195-197` refuses unless the anchor hunk ends in the ALWAYS assertion with exactly main's and the tip's values.
  - `:204` refuses unless the written file asserts `(NA, NR)`.
- **The window recounts the merged corpus independently.** `free-tree-window-reg1.sh`, sha256 `0a60744e…253cec`:
  - `:286-294` recounts the merged index's migrations with the same `strip_comments`;
  - refuses unless 0001–0133 is contiguous;
  - refuses unless `test_migrations.py` asserts exactly `[alw, rls]`.
- **`test_migrations.py` shows no weakening.**
  - The only deleted lines are `for s in stripped), 112,` and `…for s in stripped), 64,`.
  - By AST with string literals blanked, the only integer changes are `[(112, 113), (64, 65)]`, and the structure is otherwise identical (True).
  - Assertion calls 34 → 34, test methods 10 → 10, and the multiset of `assert*` names is equal. Both pins are still exact `assertEqual`.
- **The `_WEAKENING` note and `ALLOWED_WEAKENINGS`.**
  - The note hunk adds only `    # ` comment lines (the resolver enforces this at `:189`). The `_WEAKENING` regex itself is unchanged (AST identical).
  - `ALLOWED_WEAKENINGS` (`:136-1448`) at stand-in and landing: 66 keys by AST, 66 unique, no duplicates. Keys at 0125 or above: `['0127', '0129', '0130', '0131']`.
  - The landing's segment is byte-identical to the stand-in's (True), with keys and value ASTs equal. So HARDENER-1's `0129` entry is untouched.
  - `'0133' in land` is False, and REG-1's tip held 63 keys with none for its own 0129. REG-1's migration needed no entry at the tip, and its SQL body is unchanged (next item), so 0133 needs none either. The re-key moves no key.
- **The re-keyed migration against the tip's 0129.** `diff` shows exactly three differences:
  - the name line, `-- 0129_…` becoming `-- 0133_…`;
  - the 7-line note inserted after line 3;
  - `VALUES ('0129', …)` becoming `VALUES ('0133', …)`.
  - sha256/16 is `c359a8b0c88f47d4`, the pinned value.
  - The only migration change from `bedaf65cd` to `3a61da7d7` is `A db/migrations/0133_the_campus_seats_its_roles.sql`. 0001–0132 and HARDENER-1's 0129 are untouched, and the landed tree holds one `campus_seats` file.
- **`db/apply_harness.py`: both probes whole, each called once, main's first.**
  - Functions: 5 at the stand-in, 6 at the landing. The only one added is `probe_0129_operator_roles`, and none was removed.
  - REG-1's probe at the landing equals the tip's byte for byte (True).
  - The only base function that changed is `main`, by one call line.
  - The landing's harness with REG-1's probe and its call removed equals the stand-in's harness exactly (True).
  - Definitions run 0127 at `:204`, 0131 at `:297`, 0129 at `:367`. Calls run `:2831 probe_0131_staged_event_is_kept()  # before 0127's`, then `:2832 probe_0127_governed_handoff()`, then `:2833 probe_0129_operator_roles()`. Each is defined once and called once.
  - REG-1's probe tenant ids (`…000000000129`, `…00000000129c`) and its `reg1-` slugs appear nowhere in main's harness (grep printed no line).
- **The register is `bedaf65cd`'s file plus REG-1's 35 lines.** The tip's register starts with `e397136c5`'s (True). REG-1's addition is 35 lines and 10718 bytes. The landed register equals the stand-in's register plus that addition, byte for byte (True). REG-1's two headings stand once each.

**123: the bound files and the sealed set**
- `tools/stranger_sources.json` is unchanged from `bedaf65cd` to `3a61da7d7` (`diff --quiet` exit 0).
- The landing's 21 changed paths ∩ the 14 bound files = `[]`, and ∩ the 12 SEALED files = `[]`.
- `check_source` over the landed export: `PASS on the landed tree: 14 files bound; reviewed_base ac26388c7d8173a6d0942dbbfb351a58ace913b3`. This imports `tools/stranger.py`; no test module ran.

**89/235: the form of the instrument change, quoted whole from the landed `test_migrations.py`**

1. The `_WEAKENING` note (4 lines):
   > `# Re-measured 2026-10-14 (REG-1's landing, its 0129 re-keyed 0133, over` / `# the corpus it lands into): the stripped ALWAYS anchor is 113, main's 112` / `# plus 0133's one, and ENABLE RLS is 65, main's 64 plus` / `# spine.operator_roles; 112 and 64 are history.`
2. The docstring (6 lines, after a blank line):
   > `**Re-measured 2026-10-14 (REG-1's landing, its 0129 re-keyed 0133):**` / `over the corpus REG-1 lands into, 133 migrations carry 113` / `comment-stripped ALWAYS occurrences and 65 ENABLE RLS: main's 132` / `migrations give 112 and 64, and 0133 alone gives 1 and 1. The REG-1` / `paragraph above measured its branch before the re-key; 112 and 107` / `above are history.`
3. The anchor comment (3 lines):
   > `# Re-measured 2026-10-14 (REG-1's landing, re-keyed 0133): 113 =` / `# main's 112 plus the shield enclosure's one trigger, over the` / `# merged corpus; ENABLE RLS 65 = main's 64 plus spine.operator_roles.`

- The migration's note (7 lines):
  > `-- RE-KEYED 2026-10-14 AT THE LANDING (ruling 259, class 7; written by the` / `-- landing's resolver, maker 5103's package, round 3): main holds 0129` / `-- (HARDENER-1), 0130 (AC-10), 0131 (STAGING-1) and 0132 (the appeals), so` / `-- this file is 0133, the next free number, as THE NUMBER IS PROVISIONAL` / `-- below says the later landing does. Its paragraphs below keep 0129 where` / `-- they tell the number as it then stood, and so do REG-1's other files.` / `--`
- **Each passage says what moved, when, why, and the numbers.** Every number in them matches my counts: 132 → 112/64, 133 → 113/65, 0133 alone 1/1, tip 107.
- **The note names a dated reason.** It is dated 2026-10-14, and its reason is that main holds 0129–0132, so 0133 is the next free number. The contiguity rule holds: 0001–0133 is contiguous, and the window asserts it. Main's four file names in the note match the landed tree.
- **Authority.**
  - The register's REG-1 entry heading still cites "the founder's ruling 259 class 5".
  - `89416c7b7:exchange/RULINGS_2026-10-13.md:7` opens `**259 — The ten standing authorities, granted.**`. The same line carries, verbatim: `(7) Provisional settings and migration numbers are the hand's, with the contiguity rule and a dated reason; ruled numbers stay his.`
  - The throwaway's copy of line 7 opens the same way.

## BLOCKING

**None.**

## Advisory

- **A1. The brief's count of `ALLOWED_WEAKENINGS` is not what the bytes say.**
  - The bytes give 66 keys (AST, 66 unique), and the keys from 0125 up are 0127, 0129, 0130 and 0131. There is no 0133 key, and none is owed.
  - Any banner or landing text that repeats "65 keys, 0129 and 0133" should carry the measured figure instead.
- **A2. No control specifically exercises the two count refusals.**
  - The two refusals are the resolver's own-corpus rule (`:157-163`) and the window's recount of the merged index (`:291-294`).
  - Control c14 (main's anchor value altered) is refused earlier, by the contiguity rule at `:187`: "a hunk side is not a contiguous run of its own file".
  - Both rules read correctly, and the held `test_migrations` run re-asserts the count at runtime, so I do not block.
  - A control that makes a migration's ALWAYS count disagree with its asserted value would show that each refusal bites.
- **A3. Two loose ends in the register.**
  - REG-1's entry lands as `## 32`, alongside five other `## 32` headings (lines 727, 762, 986, 1351, 2323, plus REG-1's at 2877). Its own text says "the landing renumbers whichever lands later", and the landing does not renumber it.
  - No register line records the landing's own move (ALWAYS 112 → 113, 0129 → 0133). It lives only in the three dated passages, the migration's note and the log line.
  - Neither affects a check. The hand may want a dated register line for the landed move under ruling 64's register condition.

## Could not verify

- **No module or database run, under the load hold.** In particular:
  - `test_migrations` on the landed tree, the runtime check of 113/65 and the scanner with 0133;
  - `test_migration_release` with 0133's hash;
  - the census modules live (surfaces 86, governed 54, RI 460). These landed as branch bytes. Statically they hold: main's 0129–0132 contain no `CREATE TABLE`, view or `REFERENCES`, and main's two census modules are unchanged since `e397136c5` (`diff --quiet` exit 0). But nothing measured them live;
  - db-apply with the three probes in sequence on one database.
- **The real main.** Everything here is the stand-in `bedaf65cd` and its throwaway. The window's real run on the real main of REG-1's turn has not happened.
- **CI on Python 3.12.**

RULING 123: the landing `bedaf65cd..3a61da7d7` changes 21 paths; ∩ the 14 files in `tools/stranger_sources.json` = `[]`, and the manifest itself is unchanged; `check_source` PASS on the landed tree; no re-binding; SEALED ∩ diff = `[]`.

SAFE

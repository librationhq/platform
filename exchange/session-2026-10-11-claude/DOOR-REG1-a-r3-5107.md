*Saved verbatim by the orchestrating hand from door 5107's round-3 SubagentHandback message (the ordinary door's read-only round under the load hold over REG-1's resolver as production code and the lines it writes at landing, on maker 5103's throwaway 3a61da7d7: SAFE, BLOCKING none, three advisories; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:17 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5107, round 3: the ordinary door over REG-1's landing package, read-only under the load hold. I am Claude Opus 5.5. I built none of this package.

**Verdict: SAFE.** There are no blocking findings and three small advisories.
- Every refusal the maker's report claims for the resolver is in the code, and each one fails closed.
- The lines it wrote on the throwaway are what the brief says they should be, byte for byte where a byte rule applies.
- My own count of the merged corpus 0001–0133 by the test's `strip_comments` gives ALWAYS 113 and RLS 65, which is what the landed test asserts.

**Clock, load and what I touched**
- Open: `uptime` gave load averages 3.73 4.21 4.30; `date` gave 05:08:13 IST, 2026-10-14. Close: `uptime` gave 3.80 4.00 4.14; `date` gave 05:14:36 IST.
- I ran no test module, no db-apply, no web suite, no `gh` and no fetch, and I did not run the resolver, the window or any control.
- Every git read was `git --git-dir=<L>/tw/.git --no-optional-locks …`. Its object store reaches every revision named here.
- One read of the frozen W: `git -C W rev-parse HEAD` at close gave `74ecb4351…`. That is a read only; no lock is taken and nothing was written.
- My scratch was `5107/r3/`: three short read-only scripts and a copy of `sqltext.py` taken from the landing commit's blob. I deleted it at close (`ls` now reports "No such").
- I opened no walled path, and none was checked out. Nothing was written in H, W, the package, the stand-in or the throwaway. No container is named 5107.

**(1) The resolver as production code**

The resolver is `<L>/resolve_5103.py`. `shasum -a 256` gives `dbb6b7c556bbab8c…`, and `wc -l` gives 246; both match the window's `PIN_RESOLVER` (line 53). I read it whole.
- **Register.** Each claimed refusal is in the code:
  - The tip must start with the base: `:95`.
  - With markers, there must be exactly one hunk (`:101`). The first side with its context must equal HEAD's file byte for byte (`:104`), and the second side with its context must equal the tip's (`:105`).
  - If the register merged clean, it must equal HEAD's file plus the addition (`:109`).
  - It writes HEAD's file plus REG-1's addition (`:112-113`).
  - J6's 25 headings must stand once each, and REG-1's two once each (`:116-117`).

  If anything else changed in a clean region, the context comparisons refuse, so this fails closed. Because the window forces `-c merge.conflictStyle=merge` (window `:200`), a diff3 base section would hit the marker test inside the first side and refuse (`:64`).
- **Harness.**
  - There must be exactly one hunk (`:124`).
  - The second side must start with `def probe_0129_operator_roles():`, be a contiguous run in the tip's harness, and not appear in HEAD's (`:126`).
  - The first side must start with `def probe_`, be contiguous in HEAD's harness, and be absent from the base's (`:128`).
  - Each function must be defined once and called once (`:132-134`).
  - Two of these checks are looser than the report's words; see A1.
- **`test_migrations.py`.**
  - There must be exactly three hunks (`:183`), each side a contiguous run of its own file (`:187`).
  - Each hunk is identified by REG-1's opening line (`:188/:191/:194`); any other hunk is refused (`:201`), and the three found must be exactly note, docstring and anchor (`:202`).
  - The note hunk must be all `    # ` lines. The anchor hunk must end in the ALWAYS assertion on both sides, carrying main's value and the tip's (`:195-198`).
  - Every asserted anchor at base, main and tip must equal its own corpus count by the tree's `sqltext.strip_comments` (`:157-161`).
  - REG-1's delta must be (1, 1) (`:163`).
  - After writing, the file must assert exactly (main + 1, main RLS + 1) (`:204`).
- **Migration.**
  - Main's last migration + 1 must be 0133 (`:217-218`), and main must hold all four named files (`:219-222`).
  - The source must be the tip's blob (`:224`): first line in the expected shape and line 3 equal to `--` (`:226`), with exactly one self-record line (`:227`).
  - It writes 0133 and deletes 0129 (`:239-240`).
- **No marker left.** It checks every unmerged path plus the four files (`:245-246`).
- **Other properties.**
  - All four files carry no carriage return at either the stand-in main or the tip: `show | tr -cd '\r' | wc -c` = 0 for all eight. So the text-mode reads and writes change no bytes.
  - The resolver runs `python3 -I -B` (window `:205`). Under `set -euo pipefail`, any refusal stops the window.

**(2) The lines it wrote, on the throwaway `tw`**

`git log`: HEAD is `3a61da7d7`, one parent `bedaf65cd`.

**(a) The migration.** Command: `git diff 74ecb4351:db/migrations/0129_the_campus_seats_its_roles.sql 3a61da7d7:db/migrations/0133_the_campus_seats_its_roles.sql`. The whole diff, pasted:
```
@@ -1,6 +1,13 @@
--- 0129_the_campus_seats_its_roles.sql — REG-1: the fictional campus's
+-- 0133_the_campus_seats_its_roles.sql — REG-1: the fictional campus's
 -- registry of roles becomes rows.
 --
+-- RE-KEYED 2026-10-14 AT THE LANDING (ruling 259, class 7; written by the
+-- landing's resolver, maker 5103's package, round 3): main holds 0129
+-- (HARDENER-1), 0130 (AC-10), 0131 (STAGING-1) and 0132 (the appeals), so
+-- this file is 0133, the next free number, as THE NUMBER IS PROVISIONAL
+-- below says the later landing does. Its paragraphs below keep 0129 where
+-- they tell the number as it then stood, and so do REG-1's other files.
+--
 -- WHOSE, AND UNDER WHAT. The founder's ruling 259 of 2026-10-13, class 5
@@ -165,6 +172,6 @@ VALUES
 INSERT INTO spine.schema_migrations (version, file_sha256)
-VALUES ('0129', '(computed by the apply harness at apply time)');
+VALUES ('0133', '(computed by the apply harness at apply time)');
```
- Only the name line, the 7-line dated note and the `schema_migrations` row differ.
- `git show 3a61da7d7:…0133… | shasum -a 256` gives `c359a8b0c88f47d43f6c56743b4e4d38ecf8d2185d625ab2366d2fc5ba467298`, which is the window's `PIN_MIG` (`:55`). That pin is the whole file's hash, not the note's alone; see A2.
- `ls-tree 3a61da7d7 db/migrations/ | grep -c campus_seats` gives 1: no 0129 copy remains.

**(b) `test_migrations.py`.**
- Against the merge's actual HEAD side, the stand-in main `bedaf65cd`: `git diff --numstat` gives +32 −2. The only removed lines are `for s in stripped), 112,` (ALWAYS, now 113) and `…for s in stripped), 64,` (RLS, which merged clean to the tip's 65).
- Against the tip `74ecb4351`: +240 −1, the one removed line being `…), 107,`. Against main `89416c7b7`: +226 −2. Of those, 195 come from `89416c7b7→bedaf65cd` (+195 −1), lines of AC-10, STAGING-1 and the appeals that the stand-in carries and `89416c7b7` does not.
- Each of the three hunks is HEAD's lines whole, then the tip's whole, then the landing's dated lines.
  - **The `_WEAKENING` note** (4 dated lines): "Re-measured 2026-10-14 (REG-1's landing, its 0129 re-keyed 0133, over / the corpus it lands into): the stripped ALWAYS anchor is 113, main's 112 / plus 0133's one, and ENABLE RLS is 65, main's 64 plus / spine.operator_roles; 112 and 64 are history."
  - **The docstring** (6 dated lines): "**Re-measured 2026-10-14 (REG-1's landing, its 0129 re-keyed 0133):** / over the corpus REG-1 lands into, 133 migrations carry 113 / comment-stripped ALWAYS occurrences and 65 ENABLE RLS: main's 132 / migrations give 112 and 64, and 0133 alone gives 1 and 1. The REG-1 / paragraph above measured its branch before the re-key; 112 and 107 / above are history."
  - **The anchor** (3 dated lines): "Re-measured 2026-10-14 (REG-1's landing, re-keyed 0133): 113 = / main's 112 plus the shield enclosure's one trigger, over the / merged corpus; ENABLE RLS 65 = main's 64 plus spine.operator_roles." It is followed by the assertion `…for s in stripped), 113,`.
- **My count.** My script read each revision's migration blobs from git and stripped them with `sqltext.py` taken from the landing commit; that file's blob `67951f6b` is the same at every revision listed. Results, as files / contiguous / ALWAYS / RLS / what the test asserts:

  | Revision | Files | Contiguous | ALWAYS | RLS | Test asserts |
  |---|---|---|---|---|---|
  | `e397136c5` | 128 | True | 106 | 64 | [106, 64] |
  | `74ecb4351` | 129 | True | 107 | 65 | [107, 65] |
  | `89416c7b7` | 129 | True | 107 | 64 | [107, 64] |
  | `bedaf65cd` | 132 | True | 112 | 64 | [112, 64] |
  | **`3a61da7d7`** | **133** | **True (0001–0133)** | **113** | **65** | **[113, 65]** |

  0133 alone gives ALWAYS 1 and RLS 1. Every figure quoted in the three dated passages matches these counts.

**(c) `db/apply_harness.py`.**
- `diff -U0` from every side to `3a61da7d7` removes 0 lines: +46 from `bedaf65cd`, +198 from `74ecb4351`, +244 from `89416c7b7`/`e397136c5`.
- My script compared each probe's body from its `def` line to the next top-level line:
  - `probe_0129_operator_roles`: 43 lines, equal to the tip's: True.
  - `probe_0131_staged_event_is_kept`: 68 lines, equal to `bedaf65cd`'s: True.
  - `probe_0127_governed_handoff`: equal: True.
- Definitions at `:204`, `:297` and `:367`, each once. The calls at `:2831-2833` are each once inside `main()`. REG-1's call merged clean after 0127's, because main inserted its 0131 call before 0127's; that is why there is only one hunk.

**(d) `exchange/CHECKER_CHANGES.md`.**
- The tip is the base plus a suffix: True. The addition is 35 lines, 10,718 bytes.
- The landed register equals `bedaf65cd`'s register plus that addition, byte for byte: True.
- J6's 25 headings (from `headings-5103.json`, sha `83feb88a…` = `PIN_HEADINGS`) stand once each: True. REG-1's two (`## 32 · 2026-10-13 — REG-1: …` and `### 32 · round 2 — …`) stand once each: True.

**(e) The map.** `git diff bedaf65cd 3a61da7d7 -- ARCHITECTURE_MAP.md`:
- **100 → 101 modules, 520 → 522 symbols:** the `packages/spine/roles.py` section is added, with `holders` and `holds`.
- **168 → 169 test files, 159 → 160 `test*.py`:** `test_operator_roles.py` is added.
- **132 → 133 migrations:** a row `0133_the_campus_seats_its_roles.sql | 1 | 1 | 4 | 1 | 0` is added (one policy, one trigger, four CHECKs, one FORCE RLS, no GRANT). The totals row moves 65/97/234/64/52 → 66/98/238/65/52.

All of that is consistent with what REG-1 adds. I did not re-run `archmap --check` (load hold); byte-equality to regeneration stays the window's claim.

**Also read.**
- `git diff --numstat bedaf65cd 3a61da7d7`, evidence excluded, lists the ten branch-side files plus `fix_plan.md` (+40) and `session/HANDOFF_LOG.md` (+6). Nine more files are under `evidence/`.
- The five branch-side files outside the four are the tip's blobs, compared by `rev-parse`.
- `grep -cE` for conflict markers over every landed non-evidence file gives 0.

**(3) The window `free-tree-window-reg1.sh`**, read only where it reaches the resolver and the re-key. `shasum` gives `0a60744e9345bcfd…`; it has 361 lines.
- **The heading guards** (`:148-160`, with cwd the clone after `cd "$D"` at `:107`):
  - J6's 25 must stand once each on main, or it refuses (control c2).
  - Any of REG-1's two headings already on main refuses (c3).
  - A `## 39` line followed by a space, `(` or `·` refuses. A bare `## 39` is caught too, because `l[5:6]` is `""` and the empty string is "in" any string.

  REG-1's bytes write `## 32`, not `## 39`. The landed register then holds six headings beginning `## 32`: five already on the stand-in main (lines 727, 762, 986, 1351 and 2323) and REG-1's at 2877. So the `## 39` guard is a turn check, and the double-landing guards are REG-1's headings, the 0133 check and the evidence-directory check (`:161`). Numbering is the texts' matter.
- **The 0132/0133 guards.** Main's last migration must be 0132, or it refuses (`:145-146`, control c12). No 0133 may exist on main (`:147`). The resolver re-checks last + 1 == 0133 and the four named files.
- **The carry count.** `CARRY_FIXED` must be 6 rows (`:69`); each is pinned by sha256 and last line (`:83-87`). `N_CARRIED=9`, and the verification requires 9 evidence files with 6 under the doors directory (`:270`, control c11). Each copy is `cmp`'d (`:231-232`).
- **`merge --quit`.** The sequence is resolver, regenerate the map, `rm --cached` the old 0129, `add` the four files and 0133, then `archmap --check`. `git merge --quit` (`:210`) follows, and its result is checked by `MERGE_HEAD` absent (`:211`). Then the old 0129 must be absent from disk (`:212`), the pin is checked (`:213`), and the verification finds the index holds no 0129 (`:260`), the staged set is exact and the working tree equals the index (`:271-274`).

  On `tw`, `ls -A .git` shows no `MERGE_HEAD`, `MERGE_MSG`, `MERGE_MODE`, `AUTO_MERGE` or `MERGE_RR` (`ORIG_HEAD` is present), and `3a61da7d7` has one parent. No `dry.*` directory is left under `<L>`.

## BLOCKING
**None.**

## Advisory
- **A1. Three of the resolver's checks are looser than the report's words; in each case the window or my read closes the gap.**
  - The harness "whole" claim: the resolver checks that the tip side starts at REG-1's `def` and is contiguous in the tip, but not that it reaches the function's end. The window's patch-multiset check closes this: HEAD→index must equal base→tip, and tip→index must equal base→HEAD (`:264`). My body comparison (43 of 43 lines) also confirms it on the stand-in.
  - "Called once in `main()`" is checked as one 8-space-indented call anywhere in the file (`:134`). On the throwaway the calls are inside `main()`.
  - "Prose-only" for the docstring hunk is a heuristic: a line is refused if it starts with `"""`, `#`, `self.` or `sum(` (`:192`). The window's corpus-count check binds the outcome (`:294`).

  No behaviour depends on these; they are wording against the code.
- **A2. The pin is the whole file's hash.** `c359a8b0c88f47d4…` is the sha256 of the whole re-keyed 0133 file (window `:55`, "as the resolver writes it"), not of the 7-line note alone. The report's "a 7-line dated note (…; pinned `c359a8b0c88f47d4`)" and the brief's "the note's bytes must hash to" read as the note. The whole-file pin is the stronger one and covers the note. Wording only.
- **A3. A refused real run leaves the clone mid-merge.** If the resolver, the map regeneration or `archmap --check` refuses during a real run, the window exits with the clone still in the merge, some files already rewritten by the resolver, and no trap that aborts. This fails closed: a re-run refuses at `:129-130` (tree dirty, `MERGE_HEAD` present). The hand would need `git merge --abort` or a fresh clone. A dry run is cleaned up by its trap.

## Could not verify
- **The real main.** The throwaway's HEAD side is the stand-in `bedaf65cd`, not the real main. On the real main the three dated passages in `test_migrations.py` are generated from the real main's counts, and only the migration's bytes are pinned. The register, the harness and the anchors bind by rule and by the window's corpus-count check, not by bytes I have read.
- **The held module runs.** These were not run under the load hold: `test_migrations`, `test_tenant_coherence`, `test_access_matrix`, `test_operator_roles`, db-apply and the rest of the maker's list.
  - The landed census pins (surfaces 86, governed foreign keys 54, internal RI triggers 460) are REG-1's branch values, merged clean. Their static support: `test_access_matrix.py` and `test_tenant_coherence.py` at `bedaf65cd` are the base's blobs (`55d814bac`, `5a4f4f64f`).
  - Main's four new migrations (0129–0132, comment-stripped) contain no CREATE TABLE, CREATE VIEW or REFERENCES; 0130 has one ADD CONSTRAINT without REFERENCES.
  - Only the live runs witness these pins.
- **The map.** I did not re-run `archmap --check`; I read the one diff.
- **`merge --quit`'s cleanup.** I observed it only after the throwaway's commit. I did not run the resolver, the window or the controls myself.

SAFE

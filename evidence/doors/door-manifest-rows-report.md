# Records door — PR #113 (`d9f3350` on `records-the-manifest-binds-the-two-deploy-sheets-where-they`, base `cb2add6`)

Door: read-only records door, 2026-09-03 (IST). Maker ≠ checker. Nothing in the repo was touched:
`git status --porcelain` count 0 before and after; the branch was never left; no script, suite, or container was run; no
`sheets/`, `exchange/founder-lane/`, `DOSSIER`, `crucible/ANSWERS*`, or `.env` content was opened (paths only, by `ls-tree`
and `cat-file -e`). Every command below was run from `/Users/deepankerseth/Work/Libration AI Platform` unless S/D paths are shown.

## VERDICT: SAFE

Every numbered item is VERIFIED, or COULD NOT VERIFY for a reason stated beside it that is unverifiable by construction
(a maker's own conduct) and is already carried as a report, not a fact. No claim in the banner or the commit body is
REFUTED. Four LESSER findings are listed at the end with a ruling each; none blocks.

---

## 1. SHAPE — VERIFIED

`git diff --stat cb2add6 d9f3350` → `crucible/BOOK_0_MANIFEST.md | 4 ++--`, `fix_plan.md | 49 +++…`, "2 files changed, 51 insertions(+), 2 deletions(-)".
`git diff --numstat cb2add6 d9f3350` → `2 2 crucible/BOOK_0_MANIFEST.md`, `49 0 fix_plan.md`. `git diff --name-status` → `M` on exactly those two.
One commit between them: `git log --oneline cb2add6..d9f3350` → `d9f3350` only.

Append-only, strict sense: `diff <(git show cb2add6:fix_plan.md) <(git show d9f3350:fix_plan.md)` prints one hunk, `18a19,67`
(1 add-hunk, 0 change/delete hunks). A subsequence walk in Python over the two files: base 18559 lines, head 18608 lines,
"missing-in-order: 0" — every base line is present, unchanged, in order. Inserted lines: 49; inserted lines that neither
begin `> ` nor are blank: 0.

Placement: head line 17 is `## Now (top unchecked item = next pass's work)`, line 18 blank, lines 19–66 are the new banner
(`> **⟢ 2026-09-02 · THE MANIFEST BINDS THE TWO DEPLOY SHEETS WHERE THEY LIVE; …`), line 67 blank, line 68 is the pre-existing
`> **⟢ 2026-09-02 · THE FREEZE HARDENED IN FIVE ROUNDS …` banner (which sat at base line 19 directly under the same heading).

## 2. THE MANIFEST DIFF — VERIFIED

Exactly two `-` lines and two `+` lines, both in §2 (`git diff cb2add6 d9f3350 -- crucible/BOOK_0_MANIFEST.md`):
- §2.7: `-| \`DEPLOY_COUNCIL.md\`, \`DEPLOY_RUNBOOK.md\` | the deploy shape and **the unruled two-gate reading** |`
  → `+| \`sheets/DEPLOY_COUNCIL.md\`, \`DEPLOY_RUNBOOK.md\` | the deploy shape and **the unruled two-gate reading** — path amended 2026-09-02: both sheets live under \`sheets/\` (added there in \`8a6a2fb\`, never at the root); the bare second name inherits the first's directory by §1's reading rule; the freeze refused \`BOUND PATH ABSENT\` on the old row |`
- §2.8: `-| \`crucible/BOOK_II_THE_RATIFIED_DESIGN.md\` | ⚠ **not yet written** — the ratified design as law |`
  → `+| … | ⚠ ~~not yet written~~ written (marker amended 2026-09-02: the file exists at \`c69d67b\`, 133860 bytes; the earlier mark read not-yet-written) — the ratified design as law |`
A diff of only the table rows (`grep '^| \`'`) of the two manifests shows those two rows and no other: every other row is byte-identical.

§4 fence: extracted from each commit with awk (from `## §4` through the closing fence) → 12 lines, 541 bytes each,
sha256 prefix `0e674a077f34946f` both; `cmp` → identical. The §4 prose above the fence is unchanged.

The amendment's two facts: `git cat-file -e c69d67b:crucible/BOOK_II_THE_RATIFIED_DESIGN.md` → exit 0;
`git cat-file -s c69d67b:crucible/BOOK_II_THE_RATIFIED_DESIGN.md` → `133860`. (The same blob size holds at `cb2add6` and `d9f3350`: 133860.)
`c69d67b` = "ruling 2: Book V section 7 re-ranked … (#102)", 2026-09-02 17:35 +0530, an ancestor of `d9f3350` (`merge-base --is-ancestor` exit 0).
Note for the orchestrator: the brief's literal command named `BOOK_V_THE_GAP_LIST.md` at `c69d67b`; that also exists (exit 0, 103479 bytes),
but the amendment's claim is about BOOK_II, and it is BOOK_II that measures 133860.

Blob: `git rev-parse d9f3350:crucible/BOOK_0_MANIFEST.md` → `3375af7d14cbd1f817444a2dbdf65927ece9ffdc` — matches the window's `3375af7d`.
(Base blob `d32bcd1bba8cf0ed2b29a86340c57e0794a87921`.)

Path facts behind the row: `git log --all -- DEPLOY_COUNCIL.md DEPLOY_RUNBOOK.md` (root paths) → empty: "never at the root" holds.
`git show --stat 8a6a2fb` → adds `sheets/DEPLOY_COUNCIL.md` (441 lines) and `sheets/DEPLOY_RUNBOOK.md` (400 lines), 2026-08-26 12:37:37 +0530.
But `git merge-base --is-ancestor 8a6a2fb d9f3350` → exit 1: `8a6a2fb` is NOT on main's line; it is reachable only from
`remotes/origin/d-136-the-tenth-council-twelve-rulings-the-boundary-law-is-t`. On main the two files arrived in the squash
`a278670` ("D-136: the Tenth Council … (#41)", 2026-08-26 12:54:32 +0530; `git log --diff-filter=A -- sheets/DEPLOY_COUNCIL.md sheets/DEPLOY_RUNBOOK.md`).
`git grep 8a6a2fb cb2add6` → nothing: no earlier record cites that sha. → LESSER finding L2.

## 3. THE READING RULE — VERIFIED

`git rev-parse cb2add6:crucible/boot.sh d9f3350:crucible/boot.sh` → `4c50f0da560595a656adc602427460a7d5e4f45d` twice: boot.sh untouched.
`bind_list()` (boot.sh) is one awk program over `$MANIFEST`: inside `## §2`…`## §3`, every `|` row, first cell = column 1,
`rest` = column 2; `kind = (rest ~ /not yet written/ || rest ~ /regenerates at freeze/) ? "optional" : "bound"`; every backticked
name in the first cell is emitted; a bare name after the first inherits the first name's directory; the manifest's own row is
dropped. Reproduced verbatim at `S/door-bindlist.awk` (`diff -w` against the function body, modulo indentation and the closing
quote → identical) and run with `-v self=crucible/BOOK_0_MANIFEST.md` against `git show cb2add6:…` and `git show d9f3350:…`
(saved as `S/door-man-base.md`, `S/door-man-head.md`; outputs `S/door-bindlist-base.txt`, `S/door-bindlist-head.txt`).

Result, base → head: `diff` shows exactly `39,40c39,40`: `bound DEPLOY_COUNCIL.md` / `bound DEPLOY_RUNBOOK.md` →
`bound sheets/DEPLOY_COUNCIL.md` / `bound sheets/DEPLOY_RUNBOOK.md`. The bare second name inherited `sheets/` as §1 says.

Counts, with the definition. `bind_list` emits one line per backticked name: **54 before, 54 after** — **49 `bound` + 5 `optional`
both times** (`optional` = BOOK_I, BOOK_II, BOOK_III, THE_FOUNDERS_LETTER, boot.sh). A path the freeze binds now
(`bound_paths` = every `bound` path plus every `optional` path that exists) = 49 + 2 (BOOK_II, boot.sh present) = **51 before, 51 after**;
optional-while-absent, skipped aloud = 3 both times (BOOK_I, BOOK_III, THE_FOUNDERS_LETTER). What changed is WHERE two bound
paths are found, not how many. Existence by `git cat-file -e <commit>:<path>` for every listed path: at `cb2add6` the bound
paths `DEPLOY_COUNCIL.md` and `DEPLOY_RUNBOOK.md` are ABSENT (the freeze's `BOUND PATH ABSENT` condition); at `d9f3350` all 49
bound paths are present and only the 3 optional ones are absent. BOOK_II is emitted `optional` at both commits — the struck
`~~not yet written~~` still matches the substring test, exactly as the banner says; the amendment's own words say
`not-yet-written` (hyphenated), which the regex does not match.

`--freeze` and `--verify` were NOT run. (Read: `--verify` runs `act_1_verify_tip` + `act_2_verify_wholeness` only, and the
header says "Writes nothing"; it was still not run — the reproduction above is sufficient and touches nothing.)

## 4. THE BANNER'S FACTS

`S/banner-manifest-rows.txt` vs the inserted block: the 49 inserted lines with `> ` stripped, joined on spaces, `diff` against
the file joined the same way → identical.

### 4(a) — VERIFIED (with LESSER L1, L3)
Headline, quoted: "A quick records door checked the two lines five times before this landing". Enumeration by ordinal
phrase: "its first pass (PR #108)", "its second pass (PR #109)", "its third pass (PR #110)", "its fourth pass (PR #111)",
"its fifth pass (PR #112)" = five. Headline == enumeration.

`gh pr view N --json state,mergedAt,closedAt,title` for 108–112: all `CLOSED`, `mergedAt: null`, closedAt 17:33Z / 17:55Z /
18:23Z / 18:47Z / 19:12Z on 2026-09-02, same head branch, same title. Each has exactly one closing comment (author DeepankerSeth):
- #108 comment: "Closed unmerged by the coordinator on the records door's finding (SAFE with a defect): the banner said the phrase was kept out of the amendment so the reading rule cannot read the BOOK_II row as optional; bind_list's substring match still sees the struck words, so the row stays optional (harmless while the file exists)…" — banner: "graded SAFE with a defect named — this banner had said the reading rule could not read the BOOK_II row as optional, which is false — and this hand closed the landing rather than land it". MATCH.
- #109 comment: "DO NOT LAND …: the banner called the killed run the hardening's first gate run; the hardening's first run (#105's) was clean at 649 s and the killed run was the second landing's (#106) first run; and the maker's clone freeze was stated bare where only its report holds it." — banner: "refused on two grounds, the banner having called the killed run the hardening's first gate run, and having stated the maker's clone freeze bare where only its report holds it". MATCH, both grounds.
- #110 comment: "the banner's account of the prior passes named one of #109's two grounds (the ordinal, not the bare clone-freeze attribution) and called #108's pass a refusal (it graded SAFE with a defect; the coordinator closed it)." — banner: "refused this very account for naming one ground of two and calling the first pass a refusal". MATCH.
- #111 comment: "(a) the commit body names one of #110's two grounds, omitting 'and calling the first pass a refusal'; (b) the banner's kill sentence calls the killed run this records landing's own first run, when this fourth attempt's run was clean at 704 s and the killed run was the third attempt's first run (manifest-rows-3, retried as manifest-rows-4 → #110)." — banner: "refused on two grounds again — the commit body named one of #110's two grounds, omitting the words and calling the first pass a refusal, and the kill sentence called the killed run this landing's own first run when the killed run was the third attempt's". MATCH, both grounds; the omitted words are given verbatim but without quotation marks → L3.
- #112 comment: "DO NOT LAND …: the banner said the records door checked the two lines three times before this landing and then enumerated four passes (#108, #109, #110, #111) — the count was left at three when the fourth clause was added; secondary: the fourth-pass clause said 'omitting the refusal verb' where #111's comment says 'omitting and calling the first pass a refusal', and 'this fifth attempt's own runs were clean' is a plural for one run. Closed unmerged; the count, the gloss and the plural corrected…" — banner: "refused because this sentence said the door had checked three times and then enumerated four passes, the count left unbumped when the fourth clause was added". The ground MATCHES; the comment's two items it labels "secondary" are not mentioned → L1.

### 4(b) — VERIFIED
Definition used: a kill = a capture with no `RESULT:` line. Captures searched: every `land-capture-*.txt` in S (37) and D (4).
Kills by the captures: exactly six files carry no `RESULT:` line, each stopping after `-- 4 · verifying` with the last line
`✓ built in NNms` (the web build's finish line): `arc2-ledger` (retry `arc2-ledger-retry` → RESULT GREEN, PR #85 "ledger: arc 2…"),
`arc3-ledger` (→ #87 "ledger: arc 3…"), `arc5-ledger` (→ #93 "ledger: arc 5…"), `arc5b` (→ #94 "arc 5b of the back half: a
declaration revoked…", a code change), `freeze-hardening-2` (→ `freeze-hardening-3` → #106, the hardening), `manifest-rows-3`
(→ `manifest-rows-4` → #110). Banner claims six: "the ledgers #85, #87 and #93; the code gates #94 and #106; and the third
attempt of this records landing … becoming PR #110". Six == six, each retry `RESULT: GREEN ✅`.
Hardening: `freeze-hardening.txt` → #105, GREEN; `freeze-hardening-2.txt` staged 3 paths (`crucible/boot.sh`, `fix_plan.md`,
`packages/spine/tests/test_crucible_boot.py`), stops in step 4, last line `✓ built in 97ms`, index tree `3b044d0d…`;
`freeze-hardening-3.txt` → #106, GREEN, index tree `3b044d0d…` — "on the same index tree" holds.
This landing: `manifest-rows.txt`→#108, `-2`→#109, `-3` NO RESULT (410 lines, 48517 bytes, last line `✓ built in 100ms`,
index tree `c442407b…`), `-4`→#110, `-5`→#111, `-6`→#112, `-7`→#113. The killed run is the third attempt's first run → #110, as the banner says.
Seconds: the captures' text carries no duration line; the banner's seconds match the capture files' birth→mtime spans
(`stat -f '%B %m'`): `freeze-hardening` 649 s, `freeze-hardening-3` 648 s, `freeze-hardening-2` 29 s, `manifest-rows-3` 29 s
(and #111's "704 s" = `manifest-rows-5` 704 s). The four earlier kills span 31 / 28 / 29 / 29 s → L4.

### 4(c) — VERIFIED
Quoted: "Found by the freeze mechanism's maker (PR #104) when, per its report to the coordinator and not in the repo, it froze a clone of this tree". Held as a report, not a repo fact. (#104 is MERGED, title "the freeze mechanism: boot.sh can now verify a stamp it writes…".)

### 4(d) — VERIFIED, one clause COULD NOT VERIFY by construction
- "§2.7 bound `DEPLOY_COUNCIL.md` and `DEPLOY_RUNBOOK.md` at the root, where neither has ever lived" — base bind list emits the root paths; `git log --all` on the root paths is empty. VERIFIED.
- "so `--freeze` refused `BOUND PATH ABSENT` and wrote nothing" — a report; consistent with `freeze()`: the `BOUND PATH ABSENT` loop runs before the first `rewrite`. VERIFIED as consistent.
- "Two rows change, nothing else" — numstat 2/2. VERIFIED. "the bare second name inheriting the directory by §1's reading rule" — bind list emits `sheets/DEPLOY_RUNBOOK.md`. VERIFIED.
- "the file exists, 133860 bytes at `c69d67b`" — VERIFIED (above). "`boot.sh`'s reading rule matches the whole cell as a substring, so the row still reads as optional" — `optional crucible/BOOK_II_THE_RATIFIED_DESIGN.md` at head. VERIFIED. "an optional file that exists is bound and hashed like any other" — `bound_paths()` includes an optional path when `[ -f "$ROOT/$path" ]`, and `freeze()` hashes every `bound_paths` row. VERIFIED.
- "What is bound does not change, only where two bound files are found" — 49/5 both sides, diff = the two DEPLOY lines. VERIFIED. "the §4 fence and every other row are byte-identical" — VERIFIED.
- "no sheet was read or written" — written: no `sheets/` path in the diff. VERIFIED. Read: a maker's conduct leaves no artifact; nothing in the diff, commit, or capture quotes or depends on sheet content. COULD NOT VERIFY by construction; no evidence against it.
- "NOW HIS: the stamp — `bash crucible/boot.sh --freeze` at main, then the two files it wrote landed through the gate as their own commit" — boot.sh header: `--freeze` "writes it into this file's CRUCIBLE_TIP line, and regenerates BOOK_0_MANIFEST.md §4 … The founder commits those two files: that commit is THE STAMP." VERIFIED. Freeze preconditions at `d9f3350`: exactly one `CRUCIBLE_TIP=` line (count 1), a §4 fenced block present, all 49 bound paths present — `BOUND PATH ABSENT` cannot fire at this tree (freeze not run).
- "The ⟢ freeze-hardening banner below stands" — it is at head line 68. VERIFIED. Date 2026-09-02: the first landing (#108) and the amendments are 2026-09-02. VERIFIED.

## 5. COMMIT = PR — VERIFIED
`diff <(git log -1 --format=%B d9f3350) S/land-msg-manifest-rows.txt` → only `30d29 < ` (one trailing blank line in `%B`); subject
= the file's first line: "records: the manifest binds the two deploy sheets where they live; BOOK_II's stale marker amended; the freeze can now run at the founder's word" = PR #113 title.
Commit body (`%b`, trailers removed) vs `gh pr view 113 --json body -q .body` (trailers removed) → IDENTICAL; the PR body carries the
two trailers verbatim and no generated footer. The body's "Re-landed five times: …" enumerates five passes (first … fifth) with the
same grounds as the banner: first "graded SAFE with a false sentence named (that the row no longer read as optional) and the
coordinator closed it" ✓; second "a mislabelled ordinal for a killed gate run and a bare attribution of the maker's clone freeze" ✓ (both #109 grounds, paraphrased without quotation marks); third "naming one ground of two and calling the first pass a refusal" ✓;
fourth "this body named one of the third pass's two grounds and the banner called the killed run this landing's own first run when it was the third attempt's" ✓; fifth — same as the banner (L1 applies). "both under sheets/ since 8a6a2fb" — L2 applies.

## 6. NOTHING OF HIS — VERIFIED
`git diff cb2add6 d9f3350 | grep '^-' | grep -v '^---' | grep -c '⌁\|⚑'` → 0 (the only two `-` lines are the two manifest rows).
`--name-status` → no `sheets/`, no `exchange/founder-lane/`. Both replaced rows had content before; no blank was filled.

## 7. THE CAPTURE OF THIS RUN — VERIFIED
`S/land-capture-manifest-rows-7.txt`: 459 lines, 52232 bytes (the shape of every complete run; killed runs are 410 lines / ~48.5 KB);
line 8 `-- 3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)`; line 434
`== RESULT: GREEN ✅ ==`; line 435 `-- 4b · after verification · BINDING HOLDS …`; commit `d9f3350`, "2 files changed, 51
insertions(+), 2 deletions(-)"; line 447 `pr https://github.com/librationhq/platform/pull/113`; last line `return: git checkout main && git pull`;
span 685 s. It is the only capture for this (sixth) attempt; the previous capture (`-6`) is #112's. PR #113 has no comments.

## 8. FINDING FOR THE ORCHESTRATOR — binding two `sheets/` files (not a blocker; the manifest does not contradict itself)
What binding means, in the manifest's own words — §1: "the first column of every table row in §2, every backticked name in
it; a bare name (no `/`) after the first in a cell inherits that cell's directory"; §4: "Written only by `bash crucible/boot.sh
--freeze`, at the crucible tip; checked by `bash crucible/boot.sh --verify`"; §2.9: "The `packages/`, `db/`, `web/`, and
`evals/` trees are not enumerated file-by-file … They are bound by the CRUCIBLE_TIP sha, which covers them exactly and cannot
drift." boot.sh `freeze()`: "hash every bound path into the manifest's §4 block" — per row `shasum -a 256 "$ROOT/$path"` and
`wc -c`; the only files rewritten are `$BOOT` and `$MANIFEST`. `act_2_verify_wholeness`: every row checked against
`git show "$CRUCIBLE_TIP:$path"` and against the disk (size, then hash), both directions.
So yes: at the stamp the freeze reads the two sheets' bytes and writes their sha256/size/path into §4; it never writes to
them. That is consistent with "read, never edited" — hashing is a read — and with the manifest's own practice: §2.6 already
binds root-level founder sheets (`A35_RATIFICATION.md` …, "the header is the ruling"), and §2.7 already binds `AGENTS.md`,
`3_Engineering.md`, `evals/check_pins.py`, `PROMPTS_RATIFICATION.md`, all in the §22 sealed set that also holds `sheets/*`
(3_Engineering.md line 2175: "§22 executable manifest — SEALED BY THE FOUNDER'S HAND"). §3's not-bound list does not name
`sheets/`, and the tip sha already binds every file in the tree, `sheets/` included; a §4 row adds a per-file hash, nothing more.
The one consequence worth stating: after the stamp, any hand on those two sheets — his included — makes `--verify` refuse
(`HASH`/`SIZE` drift) until a re-stamp; that is the designed behaviour of every bound file, `1_Vision.md` included.

---

## LESSER FINDINGS (with rulings)
- **L1 — fifth-pass clause omits #112's "secondary" items.** #112's comment: one ground ("the count was left at three when the fourth clause was added") then "secondary: the fourth-pass clause said 'omitting the refusal verb' …, and 'this fifth attempt's own runs were clean' is a plural for one run." The banner and commit body name the ground and not the two secondary items. Ruling: does not block — the comment's own words rank them below the ground it gives, and the banner states that ground in the comment's words; nothing the comment calls the ground is dropped, softened or merged. Six words ("with two secondary defects also corrected") would close the gap in a later banner.
- **L2 — `8a6a2fb` is not on main.** Banner: "both arrived under `sheets/` in `8a6a2fb`"; manifest row: "(added there in `8a6a2fb`, never at the root)"; commit body: "both under sheets/ since 8a6a2fb". The sha is retrievable and does add both files under `sheets/`, but it is the #41 branch commit (reachable only via `origin/d-136-…`); main's arrival is `a278670` (#41, 2026-08-26). Ruling: does not block — true of the object store, imprecise about the line of history; cite `a278670` (#41) where durability matters.
- **L3 — quotation marks lost.** The fourth-pass clause reads "omitting the words and calling the first pass a refusal": the words are #111's own, verbatim, but unquoted, so the clause can be misparsed as two faults. Ruling: does not block (wording).
- **L4 — "29 s in, exactly as the four before it".** The four earlier kills span 31 / 28 / 29 / 29 s by file timestamps; the stopping point (step 4, the web build's finish line) is exactly the same for all six. Ruling: does not block — "exactly as" binds to the pattern, and the captures' text carries no seconds at all; the seconds are file-timestamp measurements.

## COULD-NOT-VERIFY register (none touches a checkable repo fact)
- "per its report to the coordinator … it froze a clone" — held as a report by the banner itself.
- "no sheet was read" — a maker's conduct; no artifact can show a read; nothing depends on sheet content.
- "the cause still unmeasured" — a process statement, not a repo fact.

## Files this door wrote (scratchpad only)
`S/fp-base.md`, `S/fp-head.md`, `S/door-boot.sh`, `S/door-man-base.md`, `S/door-man-head.md`, `S/door-fence-base.txt`,
`S/door-fence-head.txt`, `S/door-bindlist.awk`, `S/door-bindlist-base.txt`, `S/door-bindlist-head.txt`, `S/door-commit-body.txt`,
`S/door-pr113-body.txt`, this report; copied to `D/door-manifest-rows-report.md`.

*Saved verbatim by the orchestrating hand from maker 5092's round-16 SubagentHandback message (MB-1 LAND round 6, the cure of banner door 5126's refusal: the four rulings' lines in the message, the attribution in the door's wording in the message and the doors README, '19 files', 'cites', the 35a–e reading named as the hand's with batch item 9, the banner's fill moved to its end so every line wraps clean for fills of 10–38, the raw guard on the banner door's report, the A8 discard line on a refusal after the merge; five pins moved; the dry run on the stand-in green with SKIP_LEDGER, 14 controls, the A8 line shown in a throwaway; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 03:53 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Door 5126's round 2 reads next.*

# MB-1's package, MB-1 LAND round 6 (maker 5092, round 16): door 5126's refusal cured, ready for its round 2

**Clock read from `date` (IST): 03:46:29 to 03:52:07, 2026-10-14.**

Door 5126's two blocking findings are cured in the texts. Its A1–A5 and A8 are taken. A6, A7, A9 and A10 are left with you, as your message says.

- **Proved on the stand-in:** the dry run passes (`DRY_RUN=1 SKIP_LEDGER=1`), all 14 controls refuse with exit 1, and a real-path rehearsal in a throwaway shows the new A8 discard line.
- **Not re-run:** `test_capability_ledger`, inside the window. Its last green run was round 5's real path on the same ledger and tree. The dry run used `SKIP_LEDGER`, which the window admits only under `DRY_RUN`.

Everything is under `<S>/mb1-land/round9/`. The round-5 files are kept beside the new ones as `*.r5.*`: banner, message, entry, both READMEs, window, template, table and SUMS. The branch stays at `db89321a7`.

**Not done:** nothing pushed, no fetch, no `gh` writes (reads only, real `gh`, 0 open PRs), nothing in H, no module run, no `cd` in a chain, no shell variable named `path`.

## Every changed sentence, before → after (14 replacements, each asserted once; `build_r6.py`)

**B1 — the rulings get their lines.** The openings at main (`git -C H show "89416c7b7:<file>" | sed -n <n>p`):
- `RULINGS_2026-09-24.md:78` → `## 64 · INSTRUMENT CHANGES LAND BY THE HAND UNDER A THIRD DOOR, A REGISTER, A REVERT PATH AND HIS DIGEST — RUL…`
- `:989` → `## 89 · THE LIGHTER PROCESS FOR EVERY LANDING; INSTRUMENT CHANGES KEEP THE BYPASS DOOR — RULED 2026-09-24`
- `RULINGS_2026-09-30.md:15` → `## 123 · A RE-BINDING OF THE NAMED REPLAY'S SOURCE CONTRACT IS AN INSTRUMENT CHANGE UNDER RULING 64 — RULED 20…`
- `RULINGS_2026-10-11.md:5` → `**Ruling 235 — who writes the checker-change register entries and the stranger-sources re-bindings (items 2 an…`

Two message lines change:
1. **msg:22.** `Ruling 123, for the one bound file MB-1 moves:` → `Ruling 123 (exchange/RULINGS_2026-09-30.md:15), for the one bound file MB-1 moves:`
2. **msg:26.** `The instrument (rulings 64, 89, 123 and 235):` → `The instrument (rulings 64 and 89, exchange/RULINGS_2026-09-24.md:78 and :989; 123, exchange/RULINGS_2026-09-30.md:15; and 235, exchange/RULINGS_2026-10-11.md:5):`

The subject's tag `(rulings 64 89 123 144 235)` is unchanged.

**The count after the cure.** I counted the ruling numbers the message names outside quoted words: 13, 64, 64(b), 89, 123, 125, 144, 235, 265 and 276. Each has its file and line in the message. Rule 38 has `:158`. Rule 36 appears only inside door 5113's quoted words. The entry's "The landing message carries every ruling it cites with its line." is therefore now true, so it is kept unchanged.

**B2 — door 5126's wording.**

3. **msg:24.**
   - Before: `…the banner door reads them before the window, and the window asserts the join, the map, the contract and the ledger at run time.`
   - After: `…the banner door read the resolver, and the join, the map's hunks and the contract's merge as made on a stand-in of this base, and read the ledger change, the READMEs and the labelled copies' first lines as they land; the window asserts the join, the map, the contract and the ledger on this base at run time.`
4. **doors README:23.**
   - Before: `The banner door reads them, and the window asserts the register, the map, the contract and the ledger when it runs.`
   - After: `The banner door read the resolver, and the join, the map's hunks and the contract's merge as made on a stand-in of this base, and read the ledger change, the READMEs and the labelled copies' first lines as they land; the window asserts the register, the map, the contract and the ledger on this base when it runs.`

**A2.**

5. **msg:5.** `and 19 records the branch carries under` → `and 19 files the branch carries under`. "nine records and two READMEs" stays for the carry.

**A3.**

6. **makers README.** `The landing message quotes two of these reports.` → `The landing message cites two of these reports.`

**A4 — item 9, once in each text.** Source: `STATE-2026-10-11.md:1729` in H reads `- *(22:14 IST) **Added to his next batch — item 9, the register's numbering:** entries keep the headings their branches carry …`. Main's copy of that file is 427 lines.

7. **msg:7.** `…are read as 35a to 35e, after the entries AC-10 and STAGING-1 landed as 33 and 34;` → `…landed as 33 and 34, the hand's numbering by landing order, put to the founder as batch item 9 (exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729, a line main's copy of that file predates);`
8. **banner.** `…record the five checker changes.` → `…record the five checker changes; that number is the hand's numbering by landing order, put to the founder as batch item 9 (`exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729`, a line main's copy of that file predates).`
9. **entry.** `The five register entries, headed 32a to 32e, are read as 35a to 35e.` → `…are read as 35a to 35e, the hand's numbering by landing order, put to the founder as batch item 9 (`exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1729`, a line main's copy of that file predates).`

**A1 — the banner's wrap.** I moved the one sentence that carries the fill to the end of the banner. Every line before it now wraps the same way for any fill, and a basename of up to 42 characters fits on its line.

10. Removed from THE DOORS: ` A fresh banner door read this package before the window; its report is `__BANNER_DOOR__`.`
    In the carry sentence, `door 5113's refusal and that report among them,` → `door 5113's refusal and this package's banner door's report among them,`
11. Appended at the end: `… not a weakening relative to `main`. THE BANNER DOOR. A fresh banner door read this package before the window; its report is `__BANNER_DOOR__`.`
12. **A quote-led line.** ` and "Ruling 64(b) /` → ` and its B2 "Ruling 64(b) /`
13. **A digit-led line.** `and investigator 5073's and maker 5080's reports are carried under` → `and investigator 5073's report and maker 5080's two are carried under`

`wrapcheck_r6.py` wraps the banner with the window's own call for every basename from 10 to 38 characters. The result is 75 lines plus a blank, longest 78. It finds no line opening with a digit, a list marker, a heading, a straight or curly quote mark, a fence, a table bar or a setext rule (`bad []` at 10 and 38, and nothing in between). It also finds no line over 78.

**A5.**

14. **doors README.** `and the window runs it again over each file as it copies, the trailer address aside.` → `and the window runs it again over each file as it copies: on the raw text for this README and for the banner door's report, and on the text net of the one trailer address for the rest.`

## The window diff (round 5 → round 6; `WINDOW-DIFF-r6-vs-r5.txt`, 47 lines; `bash -n` exit 0)
- **Lines 40–44, five pins:**
  - `PIN_BANNER` `070bace0…` → `b4b6e433d82ce029e349f97d713b7b53d68c72701683114431b753065e2c5031`
  - `PIN_LOGENTRY` `43c3e239…` → `50da256912d5349fdecfb03f6501b2ceae03cee7d421accb39d5968dddbf7720`
  - `PIN_MSG` `e7aecd62…` → `7145e925186940902cac08b2ab7154ea46adb3e7fc0a8953bd581564b2fadbb6`
  - `PIN_README_DOORS` `8159a79f…` → `22a82dfef6503379e4db45d63ffd9e4d7e8d5af60a1b9a1f674c9a3b59bb1dcf`
  - `PIN_README_MAKERS` `5bfc2378…` → `4c66908cd4581de38266fd45186eeec04599dc6d107bfbe0131484f2fd0e213f`
- **The A8 trap.**
  - Before: `CLEANUP=""; trap 'for d in $CLEANUP; do rm -rf "$d"; done' EXIT`
  - After: `# A8 (door 5126): …` and `CLEANUP=""; MERGED=""; trap 'rc=$?; for d in $CLEANUP; do rm -rf "$d"; done; if [ "$rc" != 0 ] && [ -n "$MERGED" ] && [ -z "$DRY_RUN" ]; then echo "  the clone $D now holds the merge or the staged carry: discard it and make a fresh clone of main before any re-run"; fi' EXIT`
- **The merge line** gains `MERGED=1; ` in front.
- **The A5 check.**
  - Before: `if p.endswith("/README.md") and raw: refuse(…)`
  - After: `if (p.endswith("/README.md") or p == f"{ED}/{BD}") and raw: refuse(f"the person-data guard returns {raw} for {p} on its raw text (a README and the banner door's report must be clean with or without the trailer exemption)")`
- **Unchanged:** the resolver (`8c58b927…`), the ledger and every other refusal. `pin_5092.py` re-checked the 7 hand-typed shas (each still matches its file).

## Runs
**Dry run on the stand-in** (03:50:12; real `gh`, 0 open PRs, so no set-aside copy was needed).
- Command: `DRY_RUN=1 SKIP_LEDGER=1 EXPECT_BASE=bea2abefc LANDMSG=<filled/land-msg-mb1.r6.stand-bea2abefc.txt> BANNER_DOOR=exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-r2-5120.md`. That is the stand-in fill my round-5 report named.
- Result: `window exit 0`. The output (`dry-run-stand-r6.txt`) has the same lines as round 5's for the origin, the order, the 12 rule-36 cites, the resolver's three files, archmap, the 27 tip blobs, the register (288700 bytes plus 203 lines), the ledger's five lines and the 42 staged files (32 A, 10 M). It also has 11 `carried:` lines, each `pii []`. Then:
```
banner inserted directly under the Now anchor at fix_plan.md line 19 (75 lines + 1 blank, longest 78; no line opens a list, a heading, a quote, a fence or a table; no at-sign; person-data [] for the banner and the entry), above: > …
  fix_plan: +76 -0   log: +6 -0   (removed must be 0)
  residue: 44 lines (the 42 staged + fix_plan + log), as expected
  inserted bytes: fix_plan.md block sha256 a1ad891877a689c3, log entry sha256 50da256912d5349f
DRY RUN — every refusal passed …; <clone> was not written
```
- The stand-in's porcelain was 0 before and after.

**The 14 controls** (`controls_r6.sh` → `controls-run-r6.txt`, 03:50:37). Each exited 1:
1. Wrong sha → `REFUSE: HEAD bea2abefc != 1b983a141`
2. A base without STAGING-1 → `REFUSE: main's last migration is not 0131: MB-1 lands after STAGING-1`
3. A `## 32a` heading on the base (`9cdf76ffb`) → `REFUSE: main's register already holds MB-1's lines or a `## 32a` heading: MB-1 lands before the appeals and EM-1`
4. A tampered labelled copy → `REFUSE: carry/makers/INV-MB1-STATUS-5073.redacted.md is not the pinned bytes`
5. A `pushurl` mirror → `REFUSE: a configured push URL of origin is not the GitHub remote: …/stand-main.git`
6. A `pushInsteadOf` rule → `REFUSE: a pushInsteadOf rule would send the gate's push elsewhere`
7. `ANCHOR=110` → `REFUSE: this window takes no ANCHOR input; …`
8. `SKIP_LEDGER` without `DRY_RUN` → `REFUSE: SKIP_LEDGER is admitted only with DRY_RUN`
9. A banner report ending REFUSED → `REFUSE: the banner door's report does not end SAFE: …/DOOR-MB1-b-5088.md`
10. A real run with an `insteadOf` origin → `REFUSE: origin's fetch URL is not the GitHub remote (an insteadOf rewrite): …`
11. One word of the message off its pin → `REFUSE: the message differs from the pinned bytes beyond its two fills`
12. An example.edu origin → `REFUSE: origin's configured URL is not exactly one GitHub remote: https://example.edu/librationhq/platform.git`
13. The base's ledger moved (`e29effa38`) → `REFUSE: main's capability ledger is not the one MB-1's rows were drafted on`
14. **A5:** a banner report whose raw text holds only the trailer address. I used `floors/DOOR-AC10-b-r7-5075.md`: raw `['email']`, net `[]`, ends SAFE. Result: `REFUSE: the person-data guard returns ['email'] for evidence/doors/mb-1-2026-10-12/DOOR-AC10-b-r7-5075.md on its raw text (…)`

After the controls the stand-in's porcelain was 0 and HEAD was `bea2abefc`. The `ctl` directory was deleted.

**A8 shown (not in the brief's list).** I ran the real path in a throwaway `--shared` clone of the stand-in, using a copy of the window that differs in one line: it admits the stand-in's `insteadOf`. The banner report was the A5 one.
- Result: `real run exit 1`, with the A5 refusal, then `  the clone …/a8check/throw now holds the merge or the staged carry: discard it and make a fresh clone of main before any re-run`.
- The throwaway held 42 staged paths with no `MERGE_HEAD`, then was deleted.
- That real path wrote `round9/merge-output-mb1.txt` (03:51:09), which is the window's real-run capture path in the package directory.

**Checks on the texts:**
- **`check_landing.py`** from the stand-in's `evals/`, on the filled copy → exit 0. It prints the basis opening "founder 2026-09-30 · ruling 144 (exchange/RULINGS_2026-09-30.md:154 — …".
- **`interpret-trailers --parse`** → exit 0: `Landing-Basis`, `Claude-Session` (the session URL) and `Co-Authored-By`. The last blank line is 29 of 32.
- **The person-data guard** (main's `pii.py`):
  - the banner, the entry and both READMEs: raw `[]` and net `[]`;
  - the message: raw `['email']`, the trailer's address only; net `[]`.
- **At-signs and line openings:** 0 at-signs in the banner and the entry. No line of the message, the entry or either README opens with a digit. The entry is still six lines and opens with `\n## `.
- **Quotes:** `quotes_5092.py` gives 0 NOT FOUND over all five texts.

## Shas (`SUMS-mb1.txt`, 22 entries)
| file | lines | sha256 |
|---|---|---|
| `banner-mb1.txt` | 1 | `b4b6e433d82ce029…` |
| `land-msg-mb1.txt` | 32 | `7145e92518694090…` |
| `log-entry-landing-mb1.txt` | 6 | `50da256912d5349f…` |
| `README-doors-mb1.md` | 29 | `22a82dfef6503379…` |
| `README-makers-mb1.md` | 23 | `4c66908cd4581de3…` |
| `free-tree-window-mb1.sh` (full sha `8cbe0646468ceaf63dedcfe90830a14ccf4400645da67fe9d2ab98f67b584bf7`) | 341 | `8cbe0646468ceaf6…` |
| `SENTENCE-RECORD-TABLE-mb1.tsv` (38 rows, 11 rewritten) | 39 | `e013ee96855a146d…` |

Unchanged: resolver `8c58b927…`, ledger `4029e04e…`, the copies `0bd08f85…`, `cddda622…` and `0301ad64…`.

**Revert:** copy each `*.r5.*` file back over its live name.

**Branch pushed:** none.

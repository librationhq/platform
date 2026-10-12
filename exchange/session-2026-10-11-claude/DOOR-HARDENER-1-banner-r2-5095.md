*Saved verbatim by the orchestrating hand from worker 5095's round-2 SubagentHandback message (DOOR-HARDENER1-banner round 2, the banner door's re-read of the hand's corrected texts; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:48 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 5095, round 2 — the banner door for HARDENER-1's landing: SAFE**

Both blocking findings are cured, and A1–A5 are applied as described. Nothing else in either text changed.

**Opening (measured).**
- Clock: `Mon Oct 12 11:46:00 IST 2026` at start and `11:47:26 IST` at close, both read with `date`. The brief said "past 11:50", but the clock read 11:46.
- Clone at start and at close:
  - `git log --oneline -1` → `a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)`.
  - `status --porcelain --ignored | sort` is `cmp`-equal to my opening capture (exit 0, 11 lines, no ignored files). The stash has 0 entries.
  - `fix_plan.md` is untouched: `git diff --stat` and `git diff --cached --stat` both print 0 bytes.
- The window script is unchanged: mtime 06:45:59, sha256 `b1a0ce7271a1e2e2`, matching the package maker's (5092's) report.
- The revised texts (mtime 11:44:36):
  - banner sha256 `aef3bc3b24985495ecc3c26420c89b5474a8a97d10736ae8cecffb09c8c49178`;
  - message sha256 `1f18493c1bb2eb654197c819ed804c97c94f802af4b5c9354529e82cd42a20f0`.
- I re-ran only what the changes touch: B1, B2, and checks 2, 3, 5 and 6. Checks 1, 4, 7 and 8 stand from round 1. The package files are unchanged, so check 7 still holds.

**B1 — cured.** Message line 17 now reads "by doors 5085 and 5086, each on the same bytes at 0a8bbce92 — the witness, `test_graph_release`, `test_migrations`, `test_schema_immutability`, `test_tenancy_guard` and `test_suite_integrity` OK under both doors, archmap and the person-data check under both; door 5085 also `test_fictional_register` (from an indexed copy) and the apply harness (`db-apply: GREEN`)." I checked it against both reports:
- **Door 5085 §9** (lines 121–133):
  - all six modules `OK`;
  - `test_fictional_register`, "run in an indexed copy";
  - apply harness: `db-apply: GREEN`;
  - archmap byte-equal;
  - person-data: 0 hits over 281 lines.
- **Door 5086 §8** (lines 129–136):
  - the same six modules `OK`;
  - archmap byte-equal;
  - person-data: hits 0;
  - no `test_fictional_register`, no apply harness.
- Both reports judged `0a8bbce92`. Every run is now credited to the door that made it.

**B2 — cured.** The banner now reads "The four records — the investigation, the maker's report and both door reports — are carried byte for byte under … with a README by maker 5092 in each directory."
- In round 1, `cmp` exited 0 for all four records against the hand's saved copies.
- Each README's own line 3 says "Written by maker 5092 on 2026-10-12".

**A1–A5, as applied.**
- **A1:** "HARDENER-1 lands." now appears once (line 3), and "Run on this tree before the gate:" once (line 17).
- **A2:** "19 lines … under a dated header" appears at lines 5 and 13.
- **A3:**
  - The rule clause is reordered: "as migration `0009`'s rule has it — the cure is in the body, not in a guard — and still SECURITY INVOKER".
  - The format literal now reads `format('ALTER TABLE … ENABLE ALWAYS TRIGGER %I', …)`. A substring check finds it in the staged `test_migrations.py` note: True.
- **A4:** "No application module" is true. `git diff --cached --name-only`, filtered for anything outside `evidence/`, `exchange/`, `db/migrations/`, `packages/spine/tests/` and `ARCHITECTURE_MAP.md`, prints nothing (grep exit 1).
- **A5:** message line 13's relay of 5085's A3 now carries the hedge ("that door did not drive the `spine_app` path itself") and the corrected clause. "Recorded here and in the banner" is true: the banner's last sentence carries it.

**Check 2 — quotations (re-run).** A script found every double-quoted span of both texts again, as a verbatim substring of the source it is attributed to:
- banner: the investigator's Severity sentence (INV-5076) and the key literal (`test_migrations`);
- message: the investigator's Answer and Severity spans (INV-5076), the maker's sentence (M-5081), "I made none of what I judge." and the bypass-question sentence (5086), "**None.**" twice (5085 and 5086), and "does not re-run the function" (the 0129 migration, line 52).

There are no placeholders in either text. The new A4 sentence uses no quotation marks; it is the hand's own words with citations. Its attributions are judged in check 3.

**Check 3 — the new attributions.**
- "No real trigger is within the `spine_app` role's reach before or after (door 5086 §4)" is true to 5086 §4:
  - the `spine_app` forged-shadow leg on both bodies: under 0129, "admitted; the hardener read the real catalog and found nothing to do"; under 0047, `InsufficientPrivilege: must be owner of table graph_edges` (line 82);
  - "No real trigger moved in any leg" (line 88);
  - the census `[('A', 456), ('O', 44)]` "after the spine_app legs" (line 69).
- "Its short-column temp shadow now succeeds where, under `0047`'s body, the session's own DDL failed (door 5085's A3, by reading — that door did not drive the `spine_app` path)" is true to 5085's A3 (lines 153–156): "now succeeds where it used to fail. It used to abort its own `CREATE TEMP TABLE`", and "I did not drive the `spine_app` path myself". The hedge is kept.
- The message's line 13 relay matches the same lines.

**Check 5 — trailers (re-run).**
- `git interpret-trailers --parse < msg > file` exits 0 (read directly, not through a pipe). It returns 3 lines: `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The file ends with `\n`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <clone>/evals/check_landing.py --message <msg>` prints `unattended · ruling 19 of 2026-09-13 (exchange/STANDING_AUTHORITY.md:53-55) · …` and exits 0 (read from `pipestatus[1]`).
- In the banner, a `grep -c` for the attribution address, the domain or any `@` returns 0 (exit 1).

**Check 6 — the banner's shape (re-run).**
- One line, no blank lines, starting `**⟢ 2026-10-`.
- I simulated the window's `textwrap.fill` (width 78, prefix `> `, `break_long_words=False`, `break_on_hyphens=False`): 46 lines, widest 78, none over.
- No wrapped line starts with a markdown list, heading or quote marker. Backticks are even (82) and the bold markers paired (2). The wrapped tail reads cleanly.

**Close.**
- The clone is unchanged: porcelain with ignored files is `cmp`-equal to the opening capture, the tip is `a2eed0dfb`, the stash is empty.
- H still shows exactly the hand's 5 porcelain entries.
- I wrote only in `<scratchpad>/5095/` (`porc-sorted-r2.txt`, `porc-r2-close.txt`, `trailers-r2.txt`). No walled path was opened. The window script and the gate were not run.

## BLOCKING

**None.**

## Advisory

- **A1. Three optional wording points in the revised texts.** None changes a fact, and none blocks.
  - "Door 5085's A3, by reading" understates that door's basis slightly. Besides reading the investigator's item 3a, it measured the short-column shadow on the owner path, where the DDL succeeded under 0129 (item 4, line 69). "Not driven as `spine_app`" alone would be exact.
  - "Archmap and the person-data check under both" states no result. Both were clean under both doors (5085 lines 132–133, 5086 lines 135–136). Adding "clean" would close the clause.
  - I called "19 lines, under a dated header" exact in round 1. Strictly, that dated header line is itself one of the 19 (register lines 742–760). "19 lines, headed by a dated line" is the precise form. This is my own wording corrected, not a defect of the hand's.

## Could not verify

- The round-1 items stand as written:
  - archmap and the 928-line person-data scan were not captured in files, so they rest on the 5092 report;
  - the branch being on the remote rests on a local ref's reflog only;
  - I did not observe PR #326, the full oracle, the gate or CI;
  - I took the doors' and makers' test runs from their reports and re-ran none;
  - "the hand read them" is the hand's own claim.
- Nothing new was left unverified in round 2.

SAFE

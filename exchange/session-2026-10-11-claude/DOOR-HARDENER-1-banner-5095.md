*Saved verbatim by the orchestrating hand from worker 5095's SubagentHandback message (DOOR-HARDENER1-banner, the banner door over the hand's banner and landing message for HARDENER-1; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:44 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 5095 — the banner door for HARDENER-1's landing: REFUSED**

Two blocking findings. Both are wrong statements about who ran what or what was copied, not about the code. Each is fixed by rewording one clause, and nothing has been touched yet.

**Opening and resume (measured).** I read the clock with `date`.
- Start: `Mon Oct 12 07:19:21 IST 2026`. All eight checks finished before the session cut, and my close was measured at `07:31:25 IST`.
- On resume (`Mon Oct 12 11:41:37 IST 2026`), as the coordinator asked:
  - Clone: `git log --oneline -1` → `a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)`.
  - The sorted porcelain is `cmp`-equal to my opening capture (exit 0, 11 lines). `git stash list` is empty.
  - `fix_plan.md` is untouched: `git diff --stat` and `git diff --cached --stat` both print 0 bytes.
  - The texts are unchanged since 07:18:38 and 07:18:39 (both files' mtime). Banner sha256 `40d4aecd66cfc5a80180bac7815bf5e678e31e7bf5f5c65645545b46f178ea62`, message sha256 `939138866fc3b325c8858cd963530e6468b5aabc48e6403ea24ec1bbac670f44`. Both are the same as at 07:19.
- No check was redone. The only new work after resume is this state measurement.

**Check 1 — every count.**
- `wc -l` gives 99 for the migration and 130 for the witness.
- `git diff --cached --numstat` gives `4 2` for ARCHITECTURE_MAP, `99 0`, `130 0`, `32 1` for test_migrations and `35 0` for the register. The six records are 166, 170, 23, 91, 156 and 22. `--shortstat`: `11 files changed, 928 insertions(+), 3 deletions(-)`. The parts sum to 928.
- Register:
  - main has 725 lines, `0a8bbce92` has 741 and the staged file has 760.
  - `head -n 741 | cmp` against the branch exits 0. `head -n 725 | cmp` against main exits 0.
  - 16 + 19 = 35. Lines 742–760 are 19 lines, two of them blank (see A2).
- `FAILED (failures=3)` on 0047 and `Ran 3 tests` green: maker report M-5081 lines 57 and 74, and door 5085 lines 53–54.
- Anchor 106 → 107: 5085 line 89 and 5086 line 47.
- The three dated places are in the staged diff: the `_WEAKENING` note, the docstring and the assertion comment. They are exactly what the assertion's own message names.
- 0130 and 108: door 5086's A1 (line 151). AC-10's current tip still holds the anchor at 107 (`test_migrations.py:1797`), so 108 is right for whichever lands second.
- Entry 32: main's last entry is `## 31` and its last migration is `0128_the_reporter_is_asked.sql`.
- Maker 5092's figures 13 / 3 / 10 / 6 match its captures `run-test_*.txt`: `Ran 13 tests in 12.558s`, `Ran 3 tests in 0.653s`, `Ran 10 tests in 0.446s`, `Ran 6 tests in 41.109s`, all `OK`. The 928-line and 11-file figures for the person-data scan match the 5092 report, line 92.
- "Five commits … pushed": `git log a2eed0dfb..0a8bbce92` lists 5. The reflog shows `refs/remotes/origin/claude/hardener1-5081@{2026-10-12 06:33:34 +0530}: update by push`.
- The doors' run lists: see B1.

**Check 2 — every quotation.** A script matched every double-quoted span in both texts against its sources. Every one is a verbatim substring of the source it is attributed to:
- the investigator's two sentences, INV-5076 line 75 (Severity) and line 90 (Answer);
- the maker's sentence, M-5081 line 8;
- "I made none of what I judge." at 5086 line 5;
- the bypass-question sentence at 5086 line 7;
- "**None.**" at 5085 line 142 and 5086 line 146;
- "does not re-run the function" at line 52 of the 0129 migration;
- the allowlist key literal, in the staged `test_migrations.py` diff.

**Check 3 — attributions.**
- "found more than the header says" matches 5085's A1 (lines 145–148).
- "poisoned to `O,O` … `A,A`" matches 5085 item 4 (line 73) and A1.
- "the untrusted `spine_app` role unable to move any real trigger" is 5076's own words (line 75).
- "nothing `0047` refused is admitted that a law protected; the pin is the operators' only defence, as disclosed" is true to 5086 §4 (lines 80 and 84–88). The second half is verbatim from line 80.
- "AC-10's unlanded migration also claims 0129" matches 5086 item 2 and A1. AC-10's current tip carries `0129_an_ambiguous_send_reconciles_or_resends.sql`, and main has no 0129.
- Exception: see B1.

**Check 4 — runs that have not happened.**
- Neither text says the oracle is green, the gate passed or a PR exists.
- Message line 17 ends: "The full oracle's verdict is the gate capture's, not this message's."
- The basis clause "the oracle's verdict in the gate's capture" is a pointer, not a claim. It names where the verdict will be, not what it is. "Landed" can only be true if a commit exists, and `land.sh` dies on a red oracle (line 537) before `git commit` (line 569).

**Check 5 — trailers.**
- `git interpret-trailers --parse` exits 0 and returns exactly `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`, with no blank line inside the block. The file ends with `\n`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <clone>/evals/check_landing.py --message <msg>` prints the basis and exits 0.
- `STANDING_AUTHORITY.md` lines 53–55 hold ruling 19 exactly.
- In the banner, a `grep -c` for the attribution address, the domain or any `@` returns 0.

**Check 6 — the banner's shape.**
- One line, no blank lines, starting `**⟢ 2026-10-12`.
- The placeholder pattern `__[A-Z_]*__` is absent from both texts (grep exit 1).
- I simulated the window's `textwrap.fill(width=78, "> ", break_long_words=False, break_on_hyphens=False)`: 42 lines, widest 78, none over. No line starts with a markdown list or heading marker. Backticks are even (78) and the bold markers paired (2). The wrapped text reads cleanly.

**Check 7 — the window against the clone (the script was not run).**
- The EXPECT list, sorted, is `cmp`-equal to the sorted porcelain (exit 0, 11 lines).
- All eleven sha256 prefixes recomputed `OK`.
- The register's numstat is `35 0`, so it is additions-only.
- Every staged blob for the first four files equals `0a8bbce92`'s: ARCHITECTURE_MAP `eb3f75e5…`, 0129 `c0d39dc0…`, the witness `f86ecc5a…`, test_migrations `bde4e35b…`.
- The four records `cmp`-equal the hand's saved copies in H (exit 0 ×4).
- The fix_plan anchor appears once, "THE FIRST AUTHORITY RECORDS JOIN THE SHARED BUILD" sits within 400 characters below it, and the banner-head assertion holds.
- Nothing except the open-PR check (#326) would make it refuse today. The reverse risk is in A6.

**Check 8 — close.**
- The clone's porcelain at close and at resume is `cmp`-equal to the opening capture, `git log -1` is `a2eed0dfb`, and the stash is empty. The ignored-file count was 0 at close.
- H is `a2eed0dfb` with the hand's five entries, unchanged.
- I wrote only in `<scratchpad>/5095/`: porcelain captures, the sums, the EXPECT list and two register extracts.
- No walled path was opened.

## BLOCKING

**B1. The landing message credits door 5086 with a test run it never made.** Message line 17 says "by doors 5085 and 5086 on the same bytes at 0a8bbce92 — the witness, `test_graph_release`, `test_migrations`, `test_schema_immutability`, `test_tenancy_guard`, `test_suite_integrity`, `test_fictional_register` all OK, and door 5085 the apply harness". Door 5086's runs (§8, lines 128–137) are six modules, plus archmap and the person-data check. There is no `test_fictional_register` among them. Seven modules is door 5085's list (§9 table, lines 121–129). Because the sentence splits off the apply harness as "door 5085" alone, it reads as saying both doors ran all seven. That is the ledger's "credited a door with runs it did not make." Cure: say the six modules ran OK under both doors, and that door 5085 also ran `test_fictional_register` and the apply harness (`db-apply: GREEN`).

**B2. The banner says the two READMEs were copied byte for byte, but they were newly written.** The banner says "The six records — the investigation, the maker's report, both door reports and two READMEs — are carried byte for byte under …". Only four are copies:
- each README's own line 3 says "Written by maker 5092 on 2026-10-12";
- the 5092 report marks their basis "mine" (lines 126 and 129);
- H's `exchange/session-2026-10-11-claude/` holds no README (count 0);
- the message itself separates them ("with a README in each directory") and lists them among what no door read.

A copy claim that holds for four files out of six is the same class as "every other function byte-identical". Cure: "The four records … are carried byte for byte under …, with a README by maker 5092 in each directory."

## Advisory

- **A1. Two stutters in the permanent commit message.**
  - Line 3 opens "HARDENER-1 lands. HARDENER-1 lands."
  - Line 17 opens "The oracle for this tree: Run on this tree before the gate:". One label should go.
- **A2. "19 dated lines" (message line 5, and line 13 in the same words).** The 19 lines are register lines 742–760. Two are blank, and they sit under one dated header plus four bullets dated `(2026-10-12)`. "19 lines, under a dated header" is exact.
- **A3. Two renderings in the banner say slightly more or less than the bytes.**
  - "still SECURITY INVOKER, as migration `0009`'s rule has it" can read as if 0009 asks for INVOKER. The 0009 header (lines 27–32) says only "THE CURE IS IN THE BODY, NOT IN A GUARD" and asks for schema qualification. Put "still SECURITY INVOKER" after the rule.
  - `format('… ENABLE ALWAYS TRIGGER %I' …)` drops the comma that the test's own note carries: `format('ALTER TABLE … ENABLE ALWAYS TRIGGER %I', …)`.
- **A4. The banner's "WHAT DOES NOT CHANGE" sentence.**
  - "The `spine_app` role's reach is unchanged" is supportable from 5086 §4: no real trigger moved, and the two newly admitted cases are "neither … a security property".
  - But both doors record a behaviour change for that role that the banner never mentions. 5085's A3 says the short-column shadow "now succeeds where it used to fail", and 5086 §4 says 0129 admits two things 0047 refused. 5086 also did not compare the ACL against 0128 (Could not verify).
  - Consider "no real trigger is within its reach, before or after (5086 §4)", and name 5085's A3.
  - "No product path" sits beside a migration that replaces a live database function. Say what is meant, for example no application module.
- **A5. Message line 13 relays 5085's A3 without its hedge.** The relay omits "I did not drive the `spine_app` path myself (see Could not verify)".
  - "Where 0047 failed its own DDL" is garbled: under 0047's body it was the session's own DDL that failed.
  - "Recorded" points only at this message; neither the banner nor entry 32 carries A3.
- **A6. The window cannot see main move upstream.**
  - Its HEAD check is against the clone's local HEAD. Once #326 merges, the open-PR check passes and HEAD still reads `a2eed0dfb`, so the window would pass on a stale base.
  - `land.sh` (lines 492–500) only warns NOT CURRENT and lands anyway; strict branch protection then blocks the merge.
  - If anything lands first: make the package again from a fresh `main`, re-check entry 32, 0129 and the fix_plan banner order, and send the banner back to this door.
- **A7. AC-10 has moved since the doors read it** (`0ab86deae` → `e4717859e`).
  - Its key is now `"0129": ["CREATE OR REPLACE FUNCTION", "DROP CONSTRAINT"]` (its `test_migrations.py:1365`), so 5086's "the two lists are identical" no longer holds. Its register also claims `## 32 (provisional)` (line 727).
  - This banner's 0130 and 108 still hold. Whoever lands AC-10 second also renumbers its register entry and should not rely on the duplicate-key note in 5086's A1. This is not a defect of this landing.

## Could not verify

- The archmap result (`tools/archmap.py --check`, byte-equal) and the person-data result (0 refused over 928 lines). There are no capture files for these two, so they rest on the 5092 report (lines 91–92). I did not re-run them because the brief does not name them.
- That the branch is on the remote. The local remote-tracking ref's reflog says "update by push", but I did not observe the remote (no fetch, no `gh`).
- PR #326's state and the full oracle, gate and CI. None was run or observed by me.
- The doors' and makers' test runs, red and green. I took them from their reports and re-ran none.
- "The hand read them" (the 19 lines and the READMEs) is the hand's own claim, with no artifact.

REFUSED

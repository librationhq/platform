*Saved verbatim by the orchestrating hand from worker 5014's SubagentHandback message (DOOR-LEDGER-CORR, ruling 199's door over the ledger corrections; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:04 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5014 — ledger corrections, branch claude/ledger-corr-5004 at 428a583ed (ruling 199)

**What I measured.** The clock (`date`) read Sun Oct 11 16:48:14 IST 2026 at the start and 17:02:34 IST at the end. I measured worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ledger-corr-5004`. HEAD was `428a583ed9b6369f14a2719ccdd8458207907aa9` before and after, and `git status --porcelain | wc -l` printed 0 before and 0 after. Main is `a2eed0dfb42a3416b5ef437168285d245d555c81`, and the tip is one commit over it. I edited nothing, committed nothing, pushed nothing and fetched nothing. The interpreter was local Python 3.14.3, not CI's 3.12. I had 0 containers named 5014 at the start and 0 at the end (`docker ps -a --filter name=5014 | wc -l`). My scratch directory `/private/tmp/claude-501/5014/` is deleted (`ls` → No such file). No search I ran printed a line from a walled path. I did not run the maker's commands; every result below comes from my own command.

**(1) The whole diff.** `git diff --stat a2eed0dfb 428a583ed` → `exchange/CAPABILITY_LEDGER.md | 22 +++---, 1 file changed, 11 insertions(+), 11 deletions(-)`. Counted with `git diff -U0`, there are 11 `-|` lines and 11 `+|` lines, at ledger lines 137, 139, 140, 142, 143, 150, 151, 164, 167, 170 and 174. Those are AC-1, AC-3, AC-4, AC-6, AC-7, AC-14, AC-15, G-A3, G-A4-c, G-A6-b and G-A7-c.

A script split each line on `|` and compared main with the tip:
- every row still has 8 cells;
- only cell 2 (capability) differs;
- cells 0, 1 and 3–7 (id, class, mechanism, witness, floor, evidence, state) are byte-identical;
- in every row, the new cell is the old cell with its trailing space removed, then `. `, then the appended text, then the same trailing space;
- the state cells are unchanged: AMBER on the seven AC rows and RED on the four G- rows. No state moved.

`⌁` and `⚑` appear 0 times in the whole ledger at the tip. On main, `⌁` is the founder's keep mark (`evals/records/door-book-deltas-2-2026-08-29.md:29`, "HIS ⌁"), so nothing here forges his keep. The `## Counts` block (lines 100–123) is identical: `diff` of that span printed nothing.

**(2) Each appended claim, checked against main's bytes. All hold.**
- **AC-1.**
  - E1 is at `test_verification.py:1837`, inside `class RideBack` (:1106).
  - `git merge-base --is-ancestor 86b09e261 a2eed0dfb` → it is an ancestor. 86b09e261 is itself on main's first-parent chain.
  - E1 asserts `("approved", "access.entrance", "sms", …)` and `"channel": "sms"`, so it uses one channel. It reaches `("resolved","verified_resolved","protect_complete")` (:1992) and runs `LivingLoop._skeptic` (:1998). That is `subprocess.run([sys.executable, VERIFIER, …])` (`test_living_loop.py:2624`).
  - The loop-ends test (:2637) walks through `_to_the_gate`, which POSTs `/attest-verification` (:2553–2561).
  - β is `access.entrance` in ruling 76 (`RULINGS_2026-09-24.md:573ff`, "(β) the accessible-entrance opener, leaf access.entrance").
- **AC-3 and G-A3.**
  - At a2eed0dfb: `test_every_ordered_state_pair_per_channel_at_the_store` (:643) and `test_1000_seeded_sequences_per_channel_through_the_receipt_writer` (:825).
  - At `a2eed0dfb^`, the same grep finds only `class DeliveryReceiptMatrix` (:56) and neither test.
  - `delivery_receipt_model.py:70: NAMED_CONDITIONS = ()`; `test_delivery_receipt_matrix.py:64: SEQUENCES = 1000  # per channel`.
  - The docstrings say "the product's one mover, `send._move`", and the ponytail comment says "receipt words enter `record_dlr` as a library call".
  - `evidence/makers/dl1-delivery-matrix-2026-10-01/INTEGRATION.md` exists at main, and its line 37 reads "NAMED_CONDITIONS=() and G-A3 RED/UNMEASURED remain".
- **AC-4.**
  - `test_governed_handoff.py:3410` is `test_C_W2_two_contact_ladder_advances_from_entry_then_exhausts`, and :3472 asserts `('manual_required', 'ladder_exhausted')`.
  - C-W15 (:3768) is "Contract §4's page rule ('without calendar_window/…')", run with `window_at=None`.
  - 1de4e4b80 ("feat: the governed handoff performer…") is an ancestor of main.
  - `intake/damper.py:34` reads `**SEC-5 REMAINS OPEN.**`.
- **AC-6 and G-A6-b.** I ran `corpus_harness.load()` and `coverage()` / `coverage_report()` myself:
  - `loaded 179`, `authored (countable): 157`, `REMAINING OF 824: 667`, `AC-14 cross-references (uncounted): 3`;
  - derived strata 10/12 and 9/12, so 157 + 19 + 3 = 179;
  - `test_corpus.py:97: AUTHORED_AGAINST_824 = 157`, asserted at :1505 and :1509–1510.
- **AC-7.**
  - `web/src/a11y.test.tsx` loops `for (const path of paths)` over `declaredRoutes()` (`routesById`) and adds a separate test for "the console DEGRADED state". Its comment says jsdom returns `incomplete` for layout-dependent rules.
  - The only GET HTML routes are `app.py:986 /n/{token}` and `app.py:1443 /stop-email/{token}`.
  - Every axe user is under `web/src` (plus `web/package.json`); nothing outside it uses axe.
  - `test_readability_floor.py:167: WEB = … / "web" / "src"`. The templates were measured once, in the header at :19–23. It is the only file with Flesch or syllable code (`git grep -l`).
  - Limit 3 is at :157: "CDC ≥ 90 … is NOT automatable here … OWED TO A HUMAN PASS".
- **AC-14.** The files are under `packages/spine/tests/corpus/`:
  - `tripwire_lanes.json` has 18 cases and `t2_tripwire_lanes.json` has 10, so 28;
  - `tripwire` is False on 25 and True on 3;
  - the 3 True cases are exactly the `ac14.lexicon_positive` ones (`tw.fires.en.01`, `tw.fires.en.02`, `tw.fires.es.01`);
  - the class tags are only `u1.subtle_emergency` (25), `ac14.lexicon_positive` (3), `u1.person_implicating` (2) and `u2.unknown` (2);
  - over both files' JSON, `hard_negative`/`hard negative`, `obfusc`, `literal` and `benign` each count 0. The one "negative" hit is a Vietnamese case's "negative control for that fold", and that case is a smoke emergency.
  - `MERGED_FLOORS_PROPOSAL.md:66`, sealed column: "2,400 utterances = 12 language/script lanes × 200 (100 pos + 100 hard-neg; ≥30 obfuscated pos, ≥30 literal-trigger-benign neg per lane…)".
- **AC-15.** `TRANSITIONS.generated.md:6–7` reads "7144 reachable states · 30036 transitions · 46 actions". `git log` on that file shows 9a6a6dafa ("feat: the NO edge") as its newest commit. That commit's diff changes `29492` to `30036`, and its message says "45 -> 46 actions". It is an ancestor of main. `test_statespec.py:444` is `test_table_current`.
- **G-A4-c.** `git log --diff-filter=A` on `0127_governed_emergency_handoff.sql` → `78f86039e 2026-09-29`, an ancestor of main. The file creates `emergency_handoff_settings` (:80), `_artifacts` (:93), `_heads` (:120) and `_revocations` (:126), plus four more tables the sentence does not name. `test_governed_handoff.py` has 91 `def test_` lines and 21 references to `emergency_handoff_artifacts`, and it POSTs `/api/console/emergency-handoff/artifacts`, which is the producer.
- **G-A7-c.** `git log --diff-filter=A` on `design/ACCESSIBILITY_MATRIX.md` → `ccebbdf52 2026-09-28`, an ancestor of main. 50 criterion rows each carry `| NOT VERIFIED |` (50 of 50). Line 13 ends "Current G-A7-c … is RED … Nothing here changes it."

**(3) The maker's reasons for leaving rows unchanged.** All are right.
- **AC-8 and AC-11.** 4962:76 says "ledger:144 is AMBER, which agrees", and 4963:51 says "The ledger agrees: `:147` AMBER". Neither row's wording claims what the investigators refute.
- **AC-16 and AC-15's state.** The ledger defines RED as "the mechanism is `—`" or in flight (ledger :81), and AMBER as "the mechanism and a witness are named … only part is built" (:74–79). `test_capability_ledger.py:652–655` refuses "RED names a mechanism the tree has" unless the capability matches `IN_FLIGHT` (:290). Both rows name mechanisms that exist. A downgrade was therefore refused by the ledger's own vocabulary, not owed. The investigators' RED is a per-clause floor grade, which is a different scale.
- **AC-12's second signer.** `ARCHITECTURE.md:923` reads "timestamped by **two independent RFC 3161 TSAs**". `0002_sealed_store.sql:250` has a `tsa2_ref` column, and `git grep tsa2` finds no writer in packages, verifier or db, so "missing" is true. Whether that line belongs under AC-12 (4963:71) is a placement question for the hand, not a wording correction.

**(4) The marks.** Every appended text begins `Corrected 2026-10-11 (the hand's, ruling 199 — investigator NNNN, exchange/session-2026-10-11-claude/floors-INV-NNNN-…md:L): `, matched by a regex on all 11. In each, the investigator number matches the file's number. I read each cited line:
- 4961:33 (AC-1) says it;
- 4961:65 (AC-3) is only a lead-in, and the claim is on :66 (see A3);
- 4961:67 (G-A3), :101 (AC-4) and :102 (G-A4-c) say it;
- 4962:43 (AC-6, G-A6-b) and :58 (AC-7, G-A7-c) say it;
- 4964:36 (AC-14) and :48 (AC-15) say it.

**(5)** "The state does not move and the witness column is not changed" appears in AC-1, AC-3 and AC-4, and it is true: cells 4 and 7 are byte-identical. "The state does not move" (AC-6, AC-7, AC-14, AC-15), "The row stays RED" (G-A3, G-A6-b, G-A7-c) and G-A4-c's "state, mechanism and witness do not move" are also true.

**(6)** The maker's correction to 4961 is right. 0127 entered at `78f86039e`. `git show --stat 1de4e4b80` touches no `db/migrations` path, so 1de4e4b80 is the performer, not the migration.

**(7) Trailers.** `git log -1 --format='%(trailers)' 428a583ed` prints three:
- `Claude-Session: local_a946506c-a00e-4098-95fa-6fb3f4402040`
- `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>`
- `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`

There is no `Landing-Basis` (grep count 0). Main's f05c1bc6b carries the same pair of Co-Authored-By lines, after its Landing-Basis.

**(8) The named checks**, each with SPINE_TEST_WORKER=5014 and `PYTHONPATH` set to the worktree. The test imports from the worktree and reads the worktree's `exchange/CAPABILITY_LEDGER.md` (I printed `m.__file__` and `m.LEDGER`).
- test_capability_ledger: `Ran 3 tests in 0.941s` / `OK` / `exit=0`.
- test_suite_integrity: `Ran 6 tests in 49.615s` / `OK`. Its output went through a pipe, and the exit status I read was zsh's `${pipestatus[1]}=0` (unittest's own), not the pipe's.
- test_fictional_register: `Ran 13 tests in 16.282s` / `OK` / `exit=0`.
- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` / `exit=0`.

**(9) The cited files.** `git ls-tree -r --name-only <rev> -- exchange/session-2026-10-11-claude/` finds 0 paths at a2eed0dfb and 0 at 428a583ed. In the hand's worktree, `git ls-files --error-unmatch …floors-INV-4961-AC1-4.md` gives "did not match any file(s) known to git", and the folder shows as `??`. The consequence is in A2.

## BLOCKING

**None.**

## Advisory

- **A1. The commit message, the maker's report and the brief all say "one appended sentence". It is one marked passage of 2 to 4 sentences.**
  - How I counted: a period followed by whitespace and then a capital letter or apostrophe, with backtick spans masked. The counts are AC-1 4, AC-3 3, AC-4 3, AC-6 4, AC-7 4, AC-14 4, AC-15 2, G-A3 3, G-A4-c 2, G-A6-b 3, G-A7-c 2.
  - The byte structure (old cell + `. ` + new text) holds exactly. Only the word "sentence" is wrong, and the landing message should say "passage".
- **A2. The citations point at files that are on neither main nor the tip.**
  - If the ledger lands first, all 11 marks name files a fresh clone does not have.
  - Nothing would catch a citation that dangles or drifts. `test_capability_ledger` checks tracked paths only in the `evidence` column (rule 12), never in the capability cell.
  - The line numbers count each file's first line, the hand's "Saved verbatim" header. They hold only if the files land byte for byte. sha256, first 16 hex, of the files as they stand: 4961 `9efbb2921a45bd2c`, 4962 `2aaa83547963c6e1`, 4964 `d6ed93e584f6cb4c`.
  - Recommendation: land the three reports before the ledger or in the same landing, and check those digests at landing.
- **A3. Each mark cites one line, but the passages draw on more than that line and on the maker's own checks.**
  - AC-3's :65 is the lead-in ("agrees on the grade but understates the content:"); the claim "it names neither new witness" is on :66.
  - AC-1's "two walks", "one channel" and "not repeated" come from 4961:13–15, :17 and :23.
  - AC-14's floor definition and the absent tags come from 4964:25 and :29.
  - G-A7-c's `ccebbdf52` comes from 4962:55.
  - `9a6a6dafa`, `78f86039e`, 1de4e4b80-as-performer and the two DL1 test names are the maker's own measurements and appear on no cited line.
  - Every one of these facts is true by my commands. But each passage is the hand's own writing, not the investigator's words: under ruling 199's reading ("never the hand's summary"), each fact is measured but none is quoted. The "the hand's" label is honest about that.
- **A4. Some statements are true but loose.**
  - AC-14 writes `corpus/tripwire_lanes.json`; the real path is `packages/spine/tests/corpus/…`.
  - AC-4's "pages the on-call contact": C-W15 asserts `page_status` `recorded_seam`, so the page is recorded at a seam and not delivered. The passage qualifies this only with "on the governed-handoff fake".
  - AC-1's "Two walks" counts scenarios, not tests. D-7's walk, with its attestation, is reused by `test_living_loop.py:2912` (U11i) and `test_journey_5_verifier_establishes.py` (:201, then `_skeptic` at :225).
  - AC-1's "on main since `86b09e261`" is true of the test's name. But that commit's subject says "red on the integrated tip"; E1 went green with the later build commits the same day (`09d7fd5a2` "feat: the ask"). So 4961:33's "E1 has walked β since 86b09e261" overstates by that gap. The ledger passage does not repeat it.
  - AC-14 restates the floor's 100/100 counts, which the cited record carries. The ledger's records-part-11 law says "name the record". These are ratified floor constants, so the point is arguable.
- **A5. The ledger now contradicts itself in a few places.**
  - AC-4 calls "The retry ladder is owed" stale, but G-A4-b (:166, RED, "The retry ladder on a provisional cadence (ruling 72)…") and J-1.distress (:227, "Missing: the retry ladder") are unchanged. The maker disclosed this; no investigator named those rows.
  - G-A4-c and G-A7-c now say in their own capability that the thing they name is on main, yet they stay RED with mechanism `—`. Rule 11 cannot see that, because the mechanism column is empty. A ruling-125 move landing is owed, or a recorded reason why not.
  - 0127's own first line reads "PR89 corrected source draft, NOT APPLIED", but `db_util.py:29` applies every `[0-9]*.sql` in order. That header is a stale drafting note the G-A4-c passage does not mention (the maker disclosed it).
- **A6. This commit cannot land unchanged.** It has no `Landing-Basis` paragraph, and `scripts/land.sh` reads that declaration through `evals/check_landing.py --message`. The hand must write the landing commit with the declaration. The two Co-Authored-By lines follow f05c1bc6b's precedent on main.
- **A7. Two follow-ups.**
  - Ruling 199's reading says corrections "are digest lines". No digest line is part of this diff, so it is still owed by the hand.
  - "The state does not move…" describes this landing, not the row, and will read stale after a later move. The dated "Corrected 2026-10-11" prefix limits that.

## Could not verify

- CI's Python 3.12 results. Every run here was local 3.14.3, each once.
- The witness modules the passages describe: test_verification, test_living_loop, test_delivery_receipt_matrix, test_governed_handoff, test_corpus, test_statespec and test_journey_5 were not in my brief, and I did not run them. That they pass is the investigators' claim (4961, 4962, 4964). I checked their names, lines, constants and history from bytes and git only.
- `test_stranger_ceremony` and `tools/stranger_ceremony.py` also read the ledger. They use the same `parse()` that passed here and take selectors only from the witness column, but I did not run them because they were not named.
- Whether the three investigator reports will land byte-identical (see A2).
- Ruling 199's own words (`RULINGS_2026-09-30.md:466`) cover new rows, and, by the hand's reading, state corrections. That pure wording corrections fall under it is a reading. I judged against the brief's statement of the rule.

SAFE

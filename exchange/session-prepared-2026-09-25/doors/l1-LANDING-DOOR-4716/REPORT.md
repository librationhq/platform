*Saved by the orchestrator from door 4716's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4716: landing door on pull request #303 (L1: r16 units 1–20)

I am Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined and cannot observe the effort that served.

I landed, pushed, merged, commented, reviewed and cured nothing. I spawned no agents. The harness refused none of my commands. The clock read 07:52:20 IST when I started and 08:19:19 IST when I finished (`date`).

## Basis

**The pins**
- **Head:** `1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3`, tree `adddb8d6`.
- **Product head:** `e94eab45ff480e524376188650a68f1fc332e17a`.
- **Base:** `6192c2f387c141a850ca3008d9726615b879fdcc`. `git ls-remote origin` still reads `main` at `6192c2f3`, and the landing branch at `1fa2dde9`.
- **C:** my read pin is `d5d224a9cdd403079e8cfaad8b4eff5816aac34f` (C's HEAD at 07:52 IST).
  - The maker's pin, `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`, is its ancestor (rc 0).
  - Both are ancestors of the remote `claude/checkpoint-continuation-20260923` (rc 0).
  - The inventory and all 57 copied sources are byte-identical at the two pins.
  - I compared every evidence copy against `c7aad0fc`, the commit the copies name.
- **Where I worked:** my own detached worktree `S/4716/wt`, made from W2's object store at `1fa2dde9`. I read no product code from C.

**What I verified in the brief and the maker's report**
- These checked out against the bytes:
  - the counts, the invariants, the manifest and its classes;
  - the backup refs and the `console-session-reads` push;
  - the basis correction for ruling 124: ruling 124 is in `RULINGS_2026-09-30.md`, as the maker says;
  - the `-recheck.md` naming: `main` has `DOOR-4483-recheck.md`;
  - the 49/8 split of first-line disclosures;
  - the five transforms, 27 prefixed lines in all;
  - the byte-prefixes, register entries 9–13, the log line, and `check_landing`'s figures.
- **Wrong in the maker's work:**
  - its message repeats a false independence claim (B1);
  - its message says the backups were "pushed before the cut", which is false for one of the 19;
  - its message calls the stack branch "pushed backup at 8e9a12da" after that branch had moved.
- **Wrong in the brief:** nothing, except that the maker's report is untracked in C and so is at no pin. I read it from C's working tree.

## 1. The carry is exact: yes

My script is `S/4716/scripts/carry.py`.

- **Counts:**
  - `rev-list --count 6192c2f3..e94eab45` = **52**;
  - `6192c2f3..1fa2dde9` = **53**, with 0 merges.
- **The `-x` lines:**
  - Each carried commit's last `cherry picked from commit` line names stack #1–#51 and #53, in order: 0 mismatches.
  - Every one is an ancestor of the remote `codex/governed-handoff-root-r3` (now `ca85a7df`): 0 not.
- **Patch-ids:** `git patch-id --stable` of carried against source gives **52 equal, 0 unequal**.
- **The two invariants:**
  - `git diff --quiet 0ae84714… e94eab45… -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` gives **rc=0**.
  - `git diff --quiet e94eab45… 1fa2dde9… -- <same>` gives **rc=0**.
- **What is absent:**
  - #52 (`dedb9b23`) is not an ancestor, is named by no `-x` line, and is patch-equal to no carried commit.
  - Of #54–#152 (99 commits), none is an ancestor, named, or patch-equal.
  - Neither of the two newer stack commits (`77e8455a`, `ca85a7df`) is carried.

## 2. The doored bytes are the landed bytes: yes, and the counts reproduce

My scripts are `S/4716/scripts/manifest.py`, `manifest_vs_msg.py` and `retrievable.py`.

**The classes**
- The inventory's first twenty units hold 52 picks. They pair 1:1 with the 52 carried commits by their first `-x` line (0 mismatches).
- The 60 product files classify as follows:

| Class | Files |
|---|---|
| identical | 55 |
| differs by `main`'s movement | 0 (since `ac26388c`, `main` moved only 12 paths, all under `exchange/` and `session/`) |
| multi-pick | 4: `app.py` 4 picks / 59 lines; `console_api.py` 3 / 41; `test_journey_3` 2 / 16; `test_living_loop` 2 / 193 |
| generated (the map) | 1 |
| unexplained | 0 |
| **Total** | **60** |

- Per-pick hunk lines are byte-equal between each pick and its carried commit: **0 mismatches**.
- **All 60 manifest rows in the message match mine:** the maker commit, both blobs, the class, and the multi-pick counts. **I cannot reproduce no file's classification;** every row reproduced.

**Against the door-signed tips**
- Only three files have a head blob equal to no door-signed tip, each explained:
  - `app.py` and `console_api.py`: compositions across branches, covered by the per-pick identity and by door 4708's 3-way composition (59/59);
  - `ConsoleShell.tsx`: it equals pick `10c831b2`, which door 4650's appended section covers ("Yes, for that exact PR-34 delta only.", line 2126).

**Retrievable from the remote**
- All 19 backup refs the message names are on the remote.
- Every one of these is an ancestor of a remote `codex/*` ref, with 0 missing:
  - the 29 door-signed or named shas (including `3a1c4021`, `dedb9b23` and `0ae84714`);
  - all 52 inventory picks, including `4305a4e6` and `10c831b2`;
  - all 31 manifest maker commits.
- The 19 pushed backups carry 0 walled or records paths, over `6192c2f3..<tip>` each.

## 3. Green at the cut, on the record, and CI now

**The recorded oracle**
- `P/reviewed-local-integration-r8-oracle.log`:
  - line 1 reads "Exact source 0ae8471493caf1601b450aa4cb9a6fc67549a374 ; …";
  - line 25 reads "== RESULT: GREEN ✅ ==";
  - the log prints no exit line.
- The exit is in `reviewed-local-integration-r8-closure.json`: `oracle_exit = 0`, `source_clean = True`, `finished = 2026-09-28T07:47:12.006375+00:00`.
- The log was committed at `33881abdd`, an ancestor of `c7aad0fc`.

**The web run**
- `web-test.txt`: "Test Files  11 passed (11)" and "Tests  348 passed (348)". Its `RUN` line names a scratch run directory, not a sha.
- `web-build.txt`: "✓ built in 411ms".
- The `web/` tree is `b9aab38b` at `0ae84714`, `e94eab45` and `1fa2dde9`. The lock blob is `51c3e4eb`.

**Is the landed tree the oracle's tree?**
- For every product path, yes (item 1).
- `exchange/`, `evidence/` and the log differ from `0ae84714`'s: R1's records, plus this landing's records. The local oracle never saw those bytes. CI did, at `1fa2dde9`.

**CI, read at 07:58:54 IST by the raw API** (`gh api …/commits/1fa2dde9…/check-runs`)
- Ten runs read `completed|success`:
  - AI code review (advisory);
  - console witnesses (vitest);
  - shards 1–6;
  - **success-condition (the oracle)**;
  - **the deterministic checker**.
- `the door (libration-door)` reads `completed|failure`.
- Protection on `main` requires exactly those two checks, with strict, linear, 0 reviews, admins enforced and no force-push.
- `gh pr view 303` reads OPEN, MERGEABLE, UNSTABLE, base `main`, head `1fa2dde9`. UNSTABLE comes from the non-required door run.

**The CI door**
- Its review is COMMENTED at 2026-09-30T02:14:07Z on `1fa2dde9`: "exit 2 → COMMENT … THE DOOR COULD NOT JUDGE … the diff is 3,108,597 bytes, over the 800,000-byte cap".
- Its job log reads "CODE: 2" and "the door could not judge (exit 2) — never approves", then "Process completed with exit code 1".
- It judged nothing. Under ruling 28, ruling 89 (CI door advisory) and PR-157 (4) it is recorded and does not block.

## 4. The records commit, sentence by sentence

**Its files:** 60 files, +29,430 −0. That is 58 added under `evidence/` (33 doors, 25 makers), plus the two appended files.

**The evidence copies** (`S/4716/scripts/copies.py`)
- **52 are byte-equal** to their sources at `c7aad0fc`.
- **5 are equal after removing the first paragraph and the prefixes.** Each first line's figures are right:
  - the count: 4, 6, 7, 5 and 5, which equals the digest-shape lines in each original;
  - the path, the branch and the commit `c7aad0fc`;
  - the original's sha256;
  - 0 digest-shape lines left in any of the five.
- The #52 message copy equals `dedb9b23`'s raw message, with its one refused token redacted.
- **Scans over all 58 copies:**
  - account name: 0;
  - co-founder name: 0 (derived exactly as `copy-report.py` derives it, never printed);
  - refused addresses: 0;
  - `pii.non_fictional_pii` lines: 0.
- **Hold-close:** 0 vault-folder markers. 32 lines mention walled lanes or files, and all 32 are walls statements.
- **Bare `<sha256>  <path>` lines:** 32 remain, in 14 untransformed copies. Check 4 passes them (17 match the head; 15 name no path at head).
- **The addendum's (vi):** exactly 49 of the 57 sources carry a first-line disclosure. The 8 without one are the maker's eight.

**The register** (`exchange/CHECKER_CHANGES.md`)
- `main`'s 60,590 bytes are a prefix of the new 77,289.
- Entries 9–13 continue from 8. Their figures reproduce:
  - **9:** +5 −1, `{"member": 2}` becomes `{}`, and `SHORT_SENTENCE_PCT = 95.0` is unchanged.
  - **10:** +115 −0; `def test_` 15 on `main` and 16 at the head.
  - **11:** 17 tests; the only pre-existing file touched is the map, at #34; all five reports carry "G-J4-c remains RED".
  - **12:** 12 paths +1634 −6 (11 paths +1631 −5 without the map); 30 tests; `check_source` binds 14 files with 6 ids.
  - **13:** `apply_harness` 1/1 with the next insert still `expect_fail=True`; `test_migrations` +16 −4; `test_damper` +9 −1; 0126 +20 −24; `test_store_terminal_holds` +93.
  - **The note after 13:** `test_lifecycle` +17 −12 and `test_terminal_organ` +27 −6. Its description matches the diff.
- **Quotations:** 43 quoted strings. All are verbatim in the landed evidence or the named draft, except two:
  - "RE-MEASURED 2026-09-28 (PR48)" is verbatim in `test_migrations.py:1653`;
  - entry 13's revert quotation is verbatim only in an uncarried draft (A4).
- **Revert orders,** applied in reverse to the product head's tree in a throwaway index file under `S/4716/`, the map excluded as the entries direct:
  - entries 9, 11, 12 and 13 apply cleanly;
  - entry 10's order stops at #50 (A5).
- **Is any register entry missing?** I read every added or modified path under `tools/`, `evals/` (none), `db/`, and every removed line of every pre-existing test module.
  - The only re-pinned counts or anchors are in `test_readability_floor`, `test_console_panel_sentences` and `test_migrations`, which are entries 9, 10 and 13.
  - **#53 (door 4708's B2) is cured by entry 13.**
  - **#50–#51 need no entry, and I concur with the maker's note.** Their bypass (`stored_terminal_holds…/BYPASS-HAND.md`) is of "this stored-hold fence", a product constraint in migration 0126. It names no checker, gate, workflow or `tools/` change, and says "No capability or register admission follows."
  - The two test changes keep every assertion and add four. My sabotage reading: a broken notice or audience clause leaves `live`/`unserved` unheld and fails `resolved == 0` and the held-map assertion.
  - The other pre-existing test edits are accommodations or re-indentation with every removed line re-added: #4 `--init`, #13 `a11y`, #20 `test_living_loop`, #21 a trailing blank line, #39, #44 `initialize_lifecycle` extraction.

**The log** (`session/HANDOFF_LOG.md`)
- `main`'s 124,698 bytes are a prefix of the new 124,939.
- It gains one blank line and one line: "## 2026-09-30 07:36 IST — landing: r16 units 1–20 (#1–#51, #53 …); … register entries 9–13; no ledger row moves — cut from main 6192c2f3". It is true of the bytes.

**The message**
- **True of the bytes:**
  - the carry and invariant sentences;
  - 60 paths: 25 added, 35 modified, with the class split summing to 60;
  - no sealed or walled path; `archmap`; `check_source`;
  - #52 is +2 lines of the log carrying the quoted phrase;
  - every unit's #range, maker, door id, verdict and signed sha, each re-read in its copy;
  - "R7 composition door 4645 signed SAFE at dedb9b23";
  - the oracle and vitest quotations;
  - the web tree `b9aab38b`;
  - register 9–13; the ledger untouched;
  - **the A2 statement**, verbatim: 52 of 52 carried trailers say `unattended`, 35 say "pending";
  - **the merge disclosure**: `main`'s last ten product landings, #277–#299, each appear as their own commits, consistent with `--rebase`;
  - the manifest;
  - **the checker sentence**: `86f58cad`'s tree is `adddb8d6`, equal to the head's, and `check_landing` over `6192c2f3..86f58cad` gives exit 0, 53 commits, 120 paths, 32/17 digest claims and 37,230 lines;
  - the basis line (item 5).
- **False of the bytes:** "the R7 composition door, which built neither, covers them" (B1).
- **Imprecise:** A1, A2 and A3.

## 5. `check_landing`

`python3 -B evals/check_landing.py --base 6192c2f3 --head 1fa2dde9a10c098befbaa2ecd1abc0e25f7d7ca3` exited **0**:

```
check_landing: base 6192c2f3  head 1fa2dde9a10c  53 commit(s)  120 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 53 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 32 claim(s) added, 17 checkable against the tree
• person-data: ✓ clean over 37230 added line(s) in 120 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```

**The basis is lawful.**
- `git interpret-trailers --parse` sees one contiguous paragraph: `Landing-Basis`, `Co-Authored-By`, `Claude-Session`, `Co-Authored-By`. That is part 14's order.
- The basis reads: `founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (…)`.
- Each citation retrieves at the base:
  - 122 at heading line 9 and 124 at line 21 of the 09-30 file;
  - 64 at line 78 and 89 at line 989 of the 09-24 file.
- Rule 36 is met (the ruling predates the landing). The door is named, which is PR-157 (2)'s wording with the maker's correct fix for 124.

## 6. Holds and walls: none touched

- `git diff --stat 6192c2f3 1fa2dde9 -- exchange/CAPABILITY_LEDGER.md` is empty, and the file is byte-equal.
- Of the 120 paths:
  - none is in the brief's 15 sealed names;
  - none is in `tools/session.py`'s 12 `SEALED`;
  - none is walled.
- **The per-card verifier lane:** no `proof/export.py`, `proof/verify.py`, `test_proof_verify`, `test_third_party_verifier` or `verifier/` path.
- **The PR-63/PR-76 witness writes:** 0 added product lines name `tenant_head`, `signed_comparison`, `living_signed` or `approved_identity`.
- **The legacy token and database-wide maintenance:**
  - `test_send_type_authority` is untouched;
  - the only lock is 0126's `LOCK TABLE spine.cards, spine.audiences, spine.notices IN SHARE ROW EXCLUSIVE MODE`, inside its own transaction;
  - `E*` appears in added product text only in five disclaimers.
- **`python3 -B tools/archmap.py --check` at `1fa2dde9`:** "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0.
- **`stranger.check_source()` at `1fa2dde9`:** PASS, 14 files bound, 6 required ids, `ROOT` = my scratch tree, exit 0.

## 7. Ruling 89's review, per unit

Each copy under `evidence/doors/<unit>-2026-09-30/` is the report named, byte-equal to C at `c7aad0fc` (item 4). The independence words are each report's own.

| Unit (#) | Maker | Non-builder review, in its own words | Copy |
|---|---|---|---|
| worker_cleanup (1–2) | 4633 | 4634: "I did not build this unit." | DOOR-4634 |
| fixture_init (3–4) | 4646 | 4649: "authored none of the reviewed source" | DOOR-4649 |
| migration_host_docs (5) | 4635 | 4636: "built none of the change" | DOOR-4636 |
| sms_help (6–9) | 4637 | 4638: "independent non-builder review" | DOOR-4638 |
| process_export (10–12) | 4639 | 4641: "I made none of this implementation" | DOOR-4641 |
| outage_surface (13–15) | 4640 | 4642: "I authored none of the product or tests." | DOOR-4642 |
| walked_reach (16–20) | 4643, and the root | 4645: "I authored none of this unit." / "I made none of the correction." | DOOR-4645, DOOR-4645-fixture-owner |
| tripwire_anchor (21–22) | 4647 | 4636: "I built none of the reviewed source or its plan" | DOOR-4636 |
| readability_allowance (23) | root | 4650: "I built neither the outage source nor this correction"; bypass 4644: "I built neither…" | DOOR-4650, BYPASS-4644 |
| late_disposition_preflight (24–28) | 4644 | "Independent door 4645": REFUSED at `cb37bcd2`, re-check SAFE at `ae19132e` | DOOR-4645, -recheck |
| pending_preflight_word_docket (29) | root | 4651: "Independent nonbuilder review of root-made PR-35"; bypass 4645 | DOOR-4651, BYPASS-4645 |
| stopped_beat_observer (30–37) | 4650 | 4651 re-check: "I built none of the product/cure"; bypass 4645 | DOOR-4651, -recheck, BYPASS-4645 |
| console_session_reads (38–39) | 4644 | 4650: "I built none of PR-30/PR-34" | DOOR-4650 |
| tenant_guard (40) | 4650 | 4651: "Independent nonbuilder review" | DOOR-4651 |
| accessibility_matrix (41) | 4645 | Codex root: "did not write or edit the matrix" | DOOR-HAND |
| server_document_language (42) | root | 4645: "I made none of these four source changes" | DOOR-4645 |
| writer_order (43–44) | 4650 | root: "Maker4650 built it; root did not edit its production or fixture source" | DOOR-HAND |
| stranger stage 1 (45–49) | 4651 | 4645: "This checker made none of this unit"; 4650: "non-builder of the M5 implementation and this combination/binding"; root: "The parent made none of this implementation" | 5 copies |
| stored_terminal_holds (50–51) | 4650 | 4645: "Independent ordinary checker, not maker" (also its planner); root: "authored no production migration, API cure or repository test" | DOOR-4645, BYPASS-HAND |
| stored_hold_integration_compatibility (53) | 4650 | 4645: "Maker4650 built the cure; I did not."; root: "Root authored no production migration, API source or repository test in this unit." | DOOR-4645, BYPASS-HAND |

**Ruling 89's letter is met for every unit.**

**My fresh reads (behaviour and security)**
- **#41:** documentation only. Every one of the 50 rows is "NOT VERIFIED", with 30 A and 20 AA; the document states "does not promote G-A7-c, AC-7 or any ledger row". All 38 relative links resolve. No person data. No finding.
- **#43–#44:** `notify/locking.py`'s `lock_notice_parent` asserts the session tenant, locks the card, then the notice, and revalidates identity. Every query is parameterised. In `compose`, `lifecycle` and `reassess`:
  - the parent is now locked first, consistently;
  - the approval and reassessment compare-and-swap checks still refuse on a moved identity, state or approval;
  - `draft.assess_and_draft` seats slot 0 in one transaction and refuses a new duty on an ended track.
  - No finding. `test_writer_order` was not read whole.
- **#50–#51:** migration 0126 (as amended by #53):
  - its functions are `SECURITY INVOKER` with `search_path = pg_catalog, spine`;
  - the tenant context is asserted before any RLS-filtered read, so a mismatched context cannot make the check see nothing;
  - the install refuses under active RLS or incoherent history, and never repairs;
  - the parent-touch serialiser and the deferred `card_hold_consistency` triggers are `ENABLE ALWAYS`, five in all, which accounts for 62→67;
  - no grant or role change.
- **`console_api._conn()`:** it maps only `card_hold_consistency` and `card_hold_context` violations, and `SerializationFailure`, to a 409 with a fixed sentence, `from None`, echoing no row value. No finding.

## 8. What a reader of `main` can retrieve

**Retrievable after the merge:**
- every `-x` sha: the 52 stack shas on `codex/governed-handoff-root-r3`, and the 52 picks on the 19 backup refs;
- every door-signed tip;
- the 58 evidence copies;
- the originals of the five transformed copies, by branch, commit, path and sha256 on the pushed records branch;
- `refs/pull/303/head` = `1fa2dde9`.

So items 1 and 2 can be re-derived from `main`, the remote, and C's branch at `c7aad0fc`. I re-derived them with my own scripts, not the maker's.

**Not retrievable, or not named:**
- `86f58cad`, which the checker sentence names, was never pushed (A6).
- `copy_all.py` and `manifest.py` live only under `S/4715/`. Nothing rests on them: the transform is fully specified and I reversed it, and the manifest re-derives.
- The vitest run's worktree is gone. Its log is on C; CI's vitest on this pull request is on the API.
- Entry 13's revert quotation cites a draft whose path it does not name (A4).
- Every `exchange/session-prepared-2026-09-25/` citation lives only on the unprotected records branch (A9). `exchange/session-prepared-2026-09-25/` holds 0 entries at the head.

**The addendum's (v):** all 18 uncarried reports exist at `c7aad0fc`. No landing claim rests on them directly.

## BLOCKING

**B1. The records commit's message states an independence that the named reviewer's own report, carried in the same commit, denies.**

- **The message says:** "Weaker coverage, recorded as PR-154 left door 4708's A3: #41 and #43–44 have only the integrating root's unit review, and the R7 composition door, which built neither, covers them."
- **The R7 composition door says** (`evidence/doors/r16-part1-2026-09-30/R7-COMPOSITION-DOOR-4645.md:7`): "I previously authored the accessibility matrix, so **its substantive claims are excluded from this signature**. I verify only that its exact independently reviewed bytes survive".
- **The same agent corroborates it** in `evidence/doors/server_document_language-2026-09-30/DOOR-4645.md:7`: "I made the prior accessibility matrix".
- **So for #41 both halves of the sentence are false:**
  - the composition door built the unit;
  - it expressly does not cover the unit's substance.
- **It had been flagged before.** Door 4708 wrote "The R7 composition door is also 4645, its maker" (landing plan door, item 3). The message relays PR-154's wording over that finding.
- **Why it blocks:** this is the erasure-of-a-checker's-own-qualification class that refused #209 (errors ledger E-5). It is on ruling 89's own subject, maker ≠ checker. Under this brief it is a records-commit claim false of the bytes.
- **What it does not affect:** ruling 89's letter for #41 is still met, by the Codex root's review, and my fresh read finds nothing in #41. The block is the permanent record, not the product.
- **The cure (not commissioned by me):** a pushed message cannot be amended without a force-push. So the lawful cure is:
  1. close #303;
  2. re-cut from the then-current `main` under a new branch name;
  3. rebuild the records commit with the sentence corrected, and with A1–A3, A5 and A6 folded in;
  4. re-run `check_landing`;
  5. re-door the new head (door 4708's A8).

## Advisory

- **A1. The addendum's (vi) is an imprecision, not a blocking false claim.**
  - "the records branch's copies carry their own first-line disclosures, unchanged" is true of 49 of 57.
  - The claims it serves are exact: "nothing further to redact", and "the other 52 copies are byte-equal to theirs".
  - A missing disclosure on a byte-equal, unredacted copy is accurate by `copy-report.py`'s own rule, since it writes one only when it redacts.
  - It would not block alone. Correct it in the re-cut.
- **A2. "Backup refs, pushed before the cut" is false for 1 of 19.**
  - 18 were pushed at 07:16:35–07:17:14, before the first cherry-pick at 07:18:14.
  - `codex/console-session-reads` was pushed at 07:33:58: after the carry, before the records commit (07:39:48) and the push (07:42:45).
  - The load-bearing half, that every tip and pick is on a remote ref, is true.
- **A3. "that branch is the candidate's pushed backup at 8e9a12da" was stale when written.**
  - The remote ref moved to `ca85a7df` at 07:17:35.
  - `8e9a12da` is contained, so the #n definition reproduces.
- **A4. Entry 13 quotes an uncarried draft without its path.**
  - The quotation "restores the exact prior five paths without rewriting history…" appears only in `exchange/session-prepared-2026-09-25/makers/store-r7-integration-CURE-4650-artifacts/instrument-register-revert-draft.md` at `c7aad0fc`.
  - Name that path with its branch and commit (rule 38).
- **A5. Entry 10's revert closure is imprecise.**
  - On a throwaway index, the preflight unit (#29..#24) reverts cleanly once #40 and #39 are reverted first.
  - The listed #50–#51 are not needed. If they are included, #53 must precede them (reverting #50 stops on `test_store_terminal_holds.py`, which #53 amended).
  - The entry does say the revert "has not been run".
- **A6. The checker sentence names `86f58cad`, which no remote ref holds.**
  - Its tree equals the head's.
  - Cite `refs/pull/<n>/head` or `main`'s sha instead (door 4708's A8).
- **A7. PR-154 on `main` carries the same false coverage wording.**
  - It reads: "covered by the composition door that built none of them".
  - A dated correction pointing back belongs in the next records part (append-only). It is outside this diff.
- **A8. Evidence citations to `P` paths live only on the unprotected records branch.**
  - These are the oracle log, the web logs, the inventory, the plan and door 4708's report.
  - The message pins branch and commit once, for the inventory, not at each citation.
  - This pull request's CI, now green at the exact landed tree, is independently retrievable by API.
- **A9. Two statements depend on how, and by what rule, the merge is made.**
  - The message's "Merged by --rebase" is true only if the live turn merges with `--rebase`. A `--squash` would make it false and fold away the `-x` lines.
  - §4.6 (3)'s letter reads a door COMMENT as a refusal. PR-157 (4) rests on rulings 28 and 89 instead. The message discloses the `--squash` divergence but not this one.
- **A10. Observations from my fresh reads (not findings).**
  - `_conn()` maps every `SerializationFailure` on console routes to the 409 sentence. That is broader than the fence, but honest, and its code comment discloses that earlier steps may already have committed.
  - `restore_reach`'s notice-first locks (`b642aff1`, in L1) take only the key-share lock of a foreign-key check on the card. That does not conflict with the new writers' `FOR NO KEY UPDATE`. I found no cycle in the pairs I read.

## Could not verify

- **The vitest run's sha.** That the orchestrator's vitest ran at `0ae84714`: its log names only a directory. The web tree identity is established.
- **The gated push.** That the maker's push was gated on `check_landing`'s exit. The reflog order (amend 07:42:04, push 07:42:45) is consistent with it.
- **Runtime.** I ran no suite. Runtime behaviour is CI's result only.
- **Partial reads.** I read these partly, not whole:
  - `test_store_terminal_holds.py`, `test_store_hold_api.py`, `test_store_hold_upgrade.py`, `test_writer_order.py`;
  - every carried report beyond its verdict and independence lines and the cited sections.
- **Lock order.** No whole-codebase lock-order proof.
- **Hold-close by paraphrase:** a marker scan cannot see it.
- **Reused ids.** Whether each reused id is one agent, beyond 4645's own words tying the R7 door to #41's maker.
- **0126 elsewhere.** Whether any database outside the tests has applied 0126.
- **Merge method.** "The last ten landings were rebase merges" is inferred from `main`'s history shape, not from GitHub's merge-method field.
- **The 18 uncarried reports:** their contents (only their existence at `c7aad0fc`).

**My slips, none of which changed anything:**
- **An identity printed to my terminal.** One command printed the commit's author identity with only the domain masked. It is in no file and not in this report.
- **Shell mistakes:**
  - a zsh `=====` separator;
  - `set -- $pair` not word-splitting (re-done in Python);
  - BSD `uniq -w`;
  - a mistyped abbreviation in one `cat-file` probe; full-sha checks carried the result.
- **gh's escape-sequence guard.** `gh`'s own guard declined the job log until I passed `--allow-escape-sequences` to a file. That was gh's check, not a harness refusal.
- **Regex artefacts.** My quotation regex produced 4 artefacts, and a glob briefly read `main`'s older evidence directories.
- **The pipes are not hidden exits:** the one pipe into `tail` captured its exit (`pipestatus[1]`) inside the same command.

## Closure

- **The scratch worktree is removed.** `git -C W2 worktree remove S/4716/wt` returned rc 0 on a clean tree (0 porcelain lines), and `worktree list` shows 0 entries for `4716`.
- **Nothing of mine is on disk outside `S/4716/`:** scripts, `ls-remote`, `check_landing` outputs, the door job log, the PR body.
- **The one exception is in the object store.** The throwaway-index `git apply --cached` simulations left unreferenced blobs in the shared object store. I created no ref and pushed nothing.
- **Untouched:** the landing worktree, W2's tree and C.
- **Walls:** I opened no walled path and no vault path.

REFUSED

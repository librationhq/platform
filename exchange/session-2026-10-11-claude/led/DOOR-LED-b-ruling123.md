# DOOR-LED-b — the second door under ruling 123 over 73280ee0 (worker 4846)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule. Harness figures: 249,881 tokens, 80 tool uses, 1136 s.*

---

# DOOR-LED-b — second door under ruling 123 over the LED composition (worker 4846)

**Subject:** branch `claude/led-integration-4842`, commit `73280ee01b5bd9be2d0af9a5387afb13b1c7ef6e`, tree `a5ce8029986d97ae88661ec1906ea49b35995e99`, sole parent main `a2eed0dfb42a3416b5ef437168285d245d555c81`. Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/led-integration-4842`. I made none of this.
**Charge (ruling 123, `exchange/RULINGS_2026-09-30.md` on main, lines 15–20):** "does this bind unreviewed bytes or weaken the instrument?"
**Clock:** `date` printed 2026-10-11 02:23:33 IST (2026-10-10 20:53:33 UTC).
**What I wrote:** nothing in any worktree (`git -C W status --short` printed nothing). All scratch work is under `<scratchpad>/4846/`, including three sparse `--shared` clones at 73280ee01 (`ctl`, `s1`, `s2`). The clones leave out `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`. I opened no walled path. The Q93 packet's `held_inventory` lists walled path names as metadata; I read the names only.

## Pin: the composition equals the Q93 packet
I compared the packet's `composition.selected_changes` with HEAD (script `cmp.py`). Result: 25 of 25 paths match on status, mode, git blob, byte count and sha256. There are no changed paths outside the selection ("missing from selection []"). All 5 `old_blob` values equal main's blobs ("bad 0"). The packet is at `/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/exchange/QUESTIONS-Q93-LED-INTEGRATION-LIFECYCLE-2026-10-10.json`, sha256 `8fc8b0130bed3c220b5b583933fa59b0e46a96745a7b11455a1432d0ebb536ee`.

## A. Unreviewed bytes: who reviewed the exact bytes now bound

Abbreviations used below:
- **T** = `/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/exchange/`
- **C** = `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/doors/`

I recomputed the size and sha256 of every record cited here. Each matches the citation that names it.

**1. Checker `packages/spine/tests/test_capability_ledger.py`, 71911 bytes, `dc209f8b…`**
- **Reviewer D / Codex.** File: `C/CODEX-LED1-NORMAL-INTEGRATION-STAGED-SOURCE-INDEPENDENT-DOOR-2026-10-05.md`, 9424 bytes, `6d6107d2…`.
  - :3 — "Reviewer D / Codex. … Maker N authored this integration and API."
  - :7 — "**SOURCE STAGING AND DISCLOSURE READY at the stated scope.**"
  - :27 — "The proposed normal checker is71911/dc209f8b… Complete AST comparison against the unchanged incumbent permits exactly IDS_PINNED and CapabilityLedger._refusals changes."
  - Its own limit at :7: it is not "whole-source semantic approval".
- **`/root/store_r5_independent_review_oct8`.** File: `T/led-final-binding-20261009/INDEPENDENT-SOURCE-DOOR.r1.md`, 5600 bytes, `0e738aea…`.
  - :3 — "Disposition: CLEAR for this inactive one-value binding proposal, subject to root acceptance. … Maker law07_current_r3_result_review_oct8; different checker store_r5_independent_review_oct8."
  - :11 names the checker as 71911/dc209f8b.
- **`/root/instruction_option2_witness_review_oct9`.** File: `T/led-final-binding-20261009/R123-INDEPENDENT-BINDING-DOOR.r1.md`, 16537 bytes, `c07a3bbe…`.
  - :3 — "Charge exactly: **does this bind unreviewed bytes or weaken the instrument?**"
  - :29 — "complete line spans1–300,301–750,751–1290". The checker is 1290 lines, so this covers the whole file.
  - :83 — "**NO**"
  - :7 withheld the NO at first ("Written NO withheld pending two finite points below"). Both points are closed by its additive section (:61–89).
- **The rest of the file.** Everything outside the two changed units is main's checker, `ae3e9fed`, which landed on main. I did not trace its own review.

**2. API `tools/ledger_disposition.py`, 53455 bytes, `3e62511b…`**
- **My own mechanical check (script `apidiff.py`).** HEAD's API equals the reviewed 45012-byte source `4e9f2038…` (DataW blob `c710c390…` in commit e9adc55b) byte for byte, outside the single `APPROVED_INPUTS` assignment. Output: "differing top-level statements: [10]" and "outside-literal text equal: True".
  - The literal equals `APPROVED-INPUTS-PR312.json` (7086 bytes, `f49bc892…`) in the composition: "literal == APPROVED-INPUTS-PR312.json: True".
- **Reviewer A, on the 4e9f2038 body.** File: `C/CODEX-LED1-INSTRUMENT-SOURCE-INDEPENDENT-DOOR-2026-10-05.md`.
  - :3 — "A authored the separate baseline proposal and correction contract; N authored this instrument and D authored its witnesses. A did not write or execute the instrument."
  - :5 — "**Verdict: SOURCE READY at staged API/renderer/loader/normal-patch scope after the minimal path correction.**"
  - :15 — "| ledger_disposition.py | 45012 | 4e9f2038… |"
  - A's fixture-behaviour door: `C/CODEX-LED1-API-R2-RESULT-INDEPENDENT-DOOR-2026-10-05.md`, :48 — "Signed: A / Codex, independent API result checker".
- **A / act1_origin_native_maker, on the literal install (c9042d1d).** File: `C/CODEX-LED1-APPROVED-INPUT-INSTALL-INDEPENDENT-DOOR-2026-10-05.md`.
  - :5 — "**PASS: SOURCE_INSTALL_ONLY / UNRUN.**"
  - :25 — "Replacing only that assignment with its original None line reconstructs every reviewed API byte: 45012 / 4e9f2038…"
- **`/root/store_r5_independent_review_oct8`, on the six-scalar change to 3e62511b.** File: `T/CODEX-LED-R289-INSTALLATION-INDEPENDENT-SOURCE-DOOR-2026-10-08.md`.
  - :3 — "Checker /root/store_r5_independent_review_oct8 differs from installer /root/ledger_r289_installer_oct8 and original author N."
  - :7 — "READY at the exact source, record and normal local commit scope."
  - :13 — "The complete current tool is 53,455 bytes / SHA256 3e62511b…"
- **`/root/instruction_option2_witness_review_oct9`, on the whole current API.** R123 door :29 — "complete API was read1–380,381–839". The file is 839 lines. :45 covers the loader and validator refusal paths; :83 is the NO.

**3. Register `tools/stranger_sources.json`, 2603 bytes, `288e0021…`**
- store_r5: INDEPENDENT-SOURCE-DOOR :15 — "REGISTER-POSTIMAGE.r1.json2603/288e0021… changes only files[packages/spine/tests/test_capability_ledger.py] from ae3e9fed… to the actual dc209f8b… checker digest."
- instruction_option2: R123 door :85 — "This written answer applies only to final BINDING-PROPOSAL.r2.json… and unchanged REGISTER-POSTIMAGE.r1.json2603/288e0021…".
- `/root/store_definer_compatibility_oct10`: `T/led-final-binding-20261009/INVOCATION-QUALIFICATION-INDEPENDENT-DOOR.r1.md` :263 — "**ACCEPT the unchanged one-file register installation**"; :265 — "Current register is byte-for-byte the decoded literal reviewed postimage2603/288e0021…".

**4. Register of checker changes `exchange/CHECKER_CHANGES.md`, 192237 bytes, `fcb39049…`**
- `/root/store_definer_compatibility_oct10`, INVOCATION door:
  - :274 — "**CLEAR at prose/source scope**"
  - :281 — "**ACCEPT the exact local ordinary completion-entry append.** … current whole192,237/fcb39049…; exact preserved prefix188,774/c955c03e…; exact addition3,463/6669ee58…"
- I checked this myself. Main's whole file is 188774 bytes, sha `c955c03e…`. HEAD's first 188774 bytes hash to `c955c03e…`. HEAD's last 3463 bytes hash to `6669ee58…`. numstat is `19 0`, so the change is append-only.
- The entry itself (HEAD :736) says "Root authored this ordinary entry and does not independently accept it."

**5. Data (for mandate D)**
- D: `C/CODEX-LED-Q63-NORMAL-PROGRAMME-INDEPENDENT-DOOR-2026-10-06.md` :176 — "Verdict: **READY at data-source scope**".
  - :184 — ledger 166807/`9d3ae04b…`
  - :185 — IDs 4117/`2e2e13b3…`

**The new entry's door citations** (HEAD `exchange/CHECKER_CHANGES.md` :738) name three files under "typed T/exchange/led-final-binding-20261009/":

| Cited file | Size and sha | Recorded verdict | In the composition or on main? |
|---|---|---|---|
| INDEPENDENT-SOURCE-DOOR.r1.md | 5600, `0e738aea…` | CLEAR | No |
| R123-INDEPENDENT-BINDING-DOOR.r1.md | 16537, `c07a3bbe…` | NO | No |
| INVOCATION-QUALIFICATION-INDEPENDENT-DOOR.r1.md | cited as 47561, `442a8ab0…` | CLEAR / ACCEPT | No |

- All three exist and match their cited sizes and shas. The INVOCATION door has since grown by append to 57906 bytes, `ef7d9278…`; its first 47561 bytes hash to `442a8ab0…`.
- Each verdict is what the entry says ("source door"; "including the separate written NO"; final door).
- None of the three exists in the composition or on main: `git ls-tree` of both commits for `exchange/led-final-binding-20261009` printed nothing. They live in ed40 on local branch `codex/fd1-front-door-20261002` (commits a2b55f836 and d54bb520c), and no local remote-tracking ref contains them. See A1.

**Result for A:** every bound byte of the three instrument files and of the register has a named reviewer, with a quoted verdict, in a record whose bytes I re-hashed.

## B. The instrument, before and after

**The diff is two hunks.**
- `IDS_PINNED` changes from `(212, d32f7bb4…)` to `(320, 0aebd073…)`.
- `CapabilityLedger._refusals` changes. It keeps `check(text, self.tree) + _id_refusals(text, ids)` verbatim, then appends the loader's refusals and the validator's refusals. It raises `RuntimeError` when the loader returns neither inputs nor refusals.

**AST comparison, unit by unit (script `chkast.py`).** 92 units on each side. Changed units: `['=IDS_PINNED', 'CapabilityLedger._refusals']`. The only other difference is the `if __name__` block, which moved line. Everything else is unchanged.

**Counts, identical old and new (script `rules.py`):**

| What | Count |
|---|---|
| `no()` refusal sites in `_check_row` | 49 |
| Refusal append/extend sites in `check()` | 4 |
| Refusal kinds in `_id_refusals` (function unchanged; only its default pin is wider) | 4 |
| Problem appends in `parse()` | 8 |
| Planted lies (`LIES`) | 107 |
| `PLANTED` entries | 11 |
| Honest fixture rows | 14 |
| Assertion calls: honest test / planted-lies test / truth test | 1 / 8 / 3 |
| Sub-tests in the planted-lies test | 128 |

**The pin is stricter.** The new IDs file's first 212 lines hash to the old pin `d32f7bb4…` ("new ids begin with old ids: True"). So the new 320-line pin implies the old one.

**New acceptance paths: none.**
- The guard only appends to the incumbent list. It cannot change the ledger text or remove a refusal.
- It is imported before `check()` runs. The module has no import-time side effects: stdlib imports, constants, three classes, functions, and one `for` loop that fills its own `PROGRESSION` dict.
- Any exception in the guard makes the test ERROR, not pass.
- The self-check tests call `check()` and `_id_refusals` directly, so the guard affects only the truth test.

**`tools/ledger_disposition.py`, read whole (839 lines):**
- `APPROVED_INPUTS` holds three artifacts (baseline, map, view; their six bytes/sha256 scalars), `schema_version` 1, and 25 sources. None of the source paths is walled.
- `load_disposition_inputs` refuses: `None` (BASELINE_MISMATCH "not been bound"); a wrong closed shape; noncanonical source entries; artifact paths off the fixed interface (SOURCE_FORBIDDEN); missing files (SOURCE_MISSING); enclosure breaches; unreadable files; wrong bytes or sha (BASELINE_MISMATCH); non-strict UTF-8 or JSON; map or baseline shape faults.
  - Every `return None, …` is either a literal one-refusal list or sits behind `if out:`. So (None, []) cannot be produced by any data.
- `validate_disposition` checks:
  - schema shape;
  - that the view renders exactly from the map (RENDER_MISMATCH);
  - the baseline's digest, base and version;
  - obligations, conditions, rows and sources: missing, unknown or stale;
  - selector spans and headings, authority words, tier, owners, edges, holds and overlaps;
  - the ledger's row order against the IDs file and the baseline;
  - each row's capability sha256 and state against `proposed_state`;
  - evidence kind and classification, and floors;
  - promotions, which need progression and accepted records.
- `format_refusal` emits "LED1 CODE [ids]: detail".
- **What it never checks:**
  - the ledger's mechanism, witness, floor and evidence cells (it reads only `capability` and `state`);
  - any witness run or measured floor;
  - git objects for the `ref` fields (metadata only);
  - its own trust anchor: `APPROVED_INPUTS` lives in an unpinned `tools/` file (A3).

**Driven in scratch** (`bin/drive_guard.py`). The incumbent `check()` could not run here (see Could not verify), so I stubbed `_resolved` and patched `check()` to `[]`. What ran is the real `_id_refusals` plus the real guard.

| Case | Result |
|---|---|
| Control, data as composed | `inputs_loaded=True loader_refusals=0 validator_refusals=0`; truth test `OK` |
| S1: `exchange/LEDGER_SOURCE_MAP_2026-10-01.md` removed (clone `s1`) | `LED1 SOURCE_MISSING [view]: Required fixed artifact is missing.`; truth test `FAIL` |
| S2: `APPROVED_INPUTS` corrupted on disk (clone `s2`) | `LED1 SCHEMA: Object fields differ from the closed schema.`; truth test `FAIL` |
| 16 in-memory corruptions (None, {}, [], str, dropped keys, wrong path, sha, bool bytes, schema 2, extra key, one source wrong or dropped…) | every one `neither=False`; each refuses |
| `APPROVED_INPUTS=None` | `FAIL` |
| Loader forced to `(None, [])` (code corruption) | `ERROR` with "RuntimeError: LED1 loader returned neither inputs nor refusals" |
| Ledger lie AC-9 RED→GREEN (in memory) | `LED1 STATE_MISMATCH [AC-9]` |
| Ledger lie L-S1 GREEN→AMBER (in memory) | `LED1 STATE_MISMATCH [L-S1]` |
| `validate_disposition` forced to `[]` | `OK` (see A3, A4) |

The sentence "A broken loader cannot turn absent inputs into an incumbent-only pass" holds. No data reaches that branch, and code corruption that does reach it ERRORs.

## C. The source-contract register binding
- **One value changed (script `reg.py`).** Same top-level keys. `required_ids` and `reviewed_base` are unchanged. 14 files in the same order. The only change is the value for `packages/spine/tests/test_capability_ledger.py`: `ae3e9fed…` → `dc209f8b…`.
- **All 14 digests equal the composed files ("bad 0").** 13 are the same as on main; the checker is the one that changed.
- **The register files.** Raw register at HEAD: 2603 bytes, `288e0021…`; main's: `5ad0f492…`. The recorded inverse `REGISTER.inverse.r1.diff` (1061 bytes, `8faf69c5…`), applied in scratch, gives `5ad0f492…`.
- **Nothing else `check_source` reads changed.** It reads `tools/stranger_sources.json`, `capture.REQUIRED` from `packages/spine/tests/stranger_capture.py`, and the 14 files through a fixed coverage set (`tools/stranger.py` :132–150). `git diff --quiet` on `stranger_capture.py` and `tools/stranger.py` gave rc 0, so both are unchanged.

## D. The data
- **The 13 removed lines.**
  - 11 are Counts lines replaced with new values: `rows: 212`, `class loop: 16`, `class ac: 72`, `class journey: 25`, `class refusal: 63`, `class scope: 17`, `state GREEN: 59`, `state AMBER: 60`, `state RED: 63`, `state SCOPE-PHASE-2: 12`, `state SCOPE-PHASE-5: 3`.
  - 2 are row lines, `R-S7.emergency` and `R-ALL.person-data`, whose only changed cell is the state.
  - No row, refusal or id is removed ("removed ids: []").
- **Counts.** `## Counts` (new ledger :105–120) equals a stdlib parse value for value: rows 320; loop 21, ac 99, journey 34, integration 19, refusal 85, scope 62; GREEN 57, AMBER 62, RED 163, WAITS-FOUNDER 12, SCOPE-PHASE-2 18, SCOPE-PHASE-3 1, SCOPE-PHASE-4 2, SCOPE-PHASE-5 4, SUPERSEDED 1. States sum to 320 and classes sum to 320.
- **IDs.** The table has 320 rows, 320 distinct. The IDs file has 320 lines, 320 distinct. They match in order ("ids==table order: True"). sha256 of the LF-joined IDs is `0aebd073…`, equal to `IDS_PINNED`.
- **State changes:** `R-S7.emergency` GREEN→AMBER and `R-ALL.person-data` GREEN→AMBER. Both are disclosed at new ledger :452 and :462 ("changes only GREEN to AMBER under accepted cure B1"). The 108 added rows are RED 100, SCOPE-PHASE-2 6, SCOPE-PHASE-3 1, SCOPE-PHASE-5 1. **No row moves to GREEN** ("added GREEN: []").

## BLOCKING
**None.**

## Advisory
- **A1. The review records do not travel with this landing.**
  - The entry's three door citations (HEAD `CHECKER_CHANGES.md` :738) point into the local ed40 worktree, on branch `codex/fd1-front-door-20261002`. The entry says so itself: "not a claim of portable or remote recovery".
  - The API six-scalar door `T/CODEX-LED-R289-INSTALLATION-INDEPENDENT-SOURCE-DOOR-2026-10-08.md` is untracked (`??`) in ed40.
  - The checker and API historical doors in C sit on local commits fb1bb462b, ce4ab0d6a and d665ac2ac. No local remote-tracking ref contains them. I did no fetch.
  - None is on main or in the composition, so a stranger cannot see the reviews (ruling 3 of 2026-09-05).
  - Q93 clause 1 admits "necessary append-only disclosure, attribution, register/revert/digest and integration records", so carrying them into `evidence/doors/` before landing is within scope.
- **A2. The entry records the DataW installation, not this landing.**
  - :736 says "DataW ab26… with this working-tree register installation". :744 says "local-only and not yet committed".
  - It names neither 73280ee01 nor this branch. Its revert covers only the register, not the 25-path inverse.
  - Ruling 64(c) wants the landing, its basis, the doors by report path, and the revert path. Ruling 64(b)'s bypass-vantage door is not among the cited doors.
  - A later append is needed; the packet's `subsequent_records` provides for it. Whether that gates this landing is the orchestrator's call.
- **A3. The API is outside the source contract.**
  - `check_source`'s coverage set is fixed at 14 files. `tools/ledger_disposition.py`, now imported by the bound required test, is never digest-checked. Driven: `validate_disposition → []` leaves the truth test OK.
  - This matches existing practice: `tools/session.py`, `test_console_route_guard` and the product modules are unbound imports too. No existing check is weakened. But the guard's teeth live in unpinned bytes.
- **A4. The guard has no witness in the tree.**
  - The only code in the composition that references `ledger_disposition` is the checker. The self-check tests call `check()` only.
  - A sabotaged validator turns nothing red (driven). D's witness files and the R7 omission/restoration record are outside the tree. This is a ruling 99 doctrine gap; the incumbent is not affected.
- **A5. Stale comments.**
  - Checker :257–258 still says "the pin freezes the 212 ids of 7bd83e50" above a 320 pin.
  - API :19–20 says "Deliberately unbound… None always refuses." above a bound literal.
  - API :1 says "staged for independent review".
  - Cosmetic.
- **A6. Stricter in a way that bears on ruling 125.**
  - Each row's state is now pinned to the baseline's `proposed_state`, and the baseline is digest-pinned inside a `tools/` file.
  - So every future row move, including the hand's row moves under ruling 125, needs a re-approved baseline/map/view and an `APPROVED_INPUTS` edit. That edit is an instrument change under rulings 64 and 123.
  - `EARNED_PROMOTION` also needs progression and accepted records; the manifest is empty now.
  - Not a weakening. Whether it squares with ruling 125 is for the orchestrator; I did not check Q61/Q93 for a settlement.
- **A7. Not every changed file has a digest in the entry.**
  - Ruling 123 asks for "one digest per changed file". The entry gives the checker, API and register only.
  - The ledger, the IDs file and the 20 added files are digested in the Q93 packet, not in the register. Minor.

## Could not verify
- **Whether the incumbent `check()` passes on the composed ledger.**
  - Not established. The import fails here: `ModuleNotFoundError: No module named 'psycopg'` at `packages/spine/api/app.py:25`, reached through `test_console_route_guard.py:64`.
  - No local interpreter has `psycopg`/`fastapi`, and Docker and the full oracle are forbidden to me. So I have **not** shown `test_the_LEDGER_tells_the_truth` green on HEAD. Only the `_id_refusals` + guard part is shown, under the `check()` patch.
- Whether the review records are on any remote (no fetch).
- That reviewers are distinct agents, beyond the records' own statements.
- Evidence attributed to root and not reopened: the R7 run (disposition 9216/`52b24474…`), the source-contract refusal 9a2627 (INVOCATION door :205–213 accepts it), and the copy 428bdb.
- The review history of main's checker bytes `ae3e9fed`.
- Hold-close or PII content of the 20 added exchange files. That is outside my charge and I did not read them.

## Answer
**NO — this binds no unreviewed bytes and weakens nothing.**
- **Reviewed bytes:** every bound byte of the checker, the API, the register and the register entry has a named reviewer and a quoted verdict in a record I re-hashed.
- **Nothing weakened:**
  - the incumbent checker keeps every unit unchanged except two;
  - the pin strictly widens;
  - the guard only adds refusals and fails closed on absent inputs (driven: FAIL / FAIL / ERROR);
  - `check_source`'s coverage and its other 13 pins are unchanged;
  - no row moves to GREEN.

**Digests at HEAD (sha256):**
- `packages/spine/tests/test_capability_ledger.py` — `dc209f8b0c63df29aed07751069379547cfbcfab5c27872bcd1148f220d38f1c`
- `tools/ledger_disposition.py` — `3e62511b7debecd31a0d41acfe7c22406ac6b506f9c7761a5daf8a2c2d8e434c`
- `tools/stranger_sources.json` — `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`
- `exchange/CHECKER_CHANGES.md` — `fcb39049a5e60c4479abeed87fff2377e6f6e9c3894ccaa80050556c72942cb9`
- `exchange/CAPABILITY_LEDGER.md` — `9d3ae04b592f5dcfb60f5dae6861ce92931c375f4f378ff2ba0174d67c5c6e4d`
- `exchange/CAPABILITY_LEDGER_IDS.txt` — `2e2e13b38f3596324ccc04a9ede6ebec6bee57050e89d1b452deef4c84031644`

**Revert path.**
- Restore main a2eed0dfb's blobs for the five modified paths: `exchange/CAPABILITY_LEDGER.md`, `exchange/CAPABILITY_LEDGER_IDS.txt`, `exchange/CHECKER_CHANGES.md`, `packages/spine/tests/test_capability_ledger.py`, `tools/stranger_sources.json`.
- Remove the 20 added paths.
- Proven in a scratch index: the reverted tree is `7c955145539935622324d9841ac118f33c43f2e1`, which equals main's tree.
- The register alone also reverts through `REGISTER.inverse.r1.diff` to `5ad0f492…` (verified).

**Report file:** not saved. My harness bars sub-agents from writing report `.md` files, so I did not attempt `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/led/DOOR-LED-b-ruling123.md`. This text is the report; please save it there verbatim.

SAFE

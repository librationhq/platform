*Saved by the orchestrator from landing door 4815's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# LANDING DOOR 4815 — pull request 319 (L10, PII-1 lands on main), head `4507f955`

## Basis
- **Who I am.** Landing door 4815, Claude Opus 5.5. I ran as my definition sets it (extra-high effort); the founder asked for high. I cannot read my own effort setting.
- **Independence.** I made none of this. I did not write the plan, the witnesses, the build, the pins, the landing cut, its records commit or its message, and I made none of the doors' reports. I spawned no agent. I pushed, commented and wrote nothing through `gh`.
- **Tips.**
  - Base `main` = `e1273607aef850f73a6adba3d08d67d7eda3bcd3`. I read this as `origin/main` after `git -C W2 fetch origin` at 07:22 IST.
  - Head = `4507f9557fbec0144af86c62e0eccd7b65818def`, tree `9c65ce512b7c23bcab09958711f89e5d93a6937c`.
  - Product head = `12620023b77357c57555c741f50e2ef95bda8318`, tree `09a8ca1862157c52fde54af753434b29e0426bf0`.
  - The pull request is OPEN with `mergeStateStatus` CLEAN: 6 commits, 15 files, +1498 −29.
  - C's HEAD at my start was `6b00f4e61b6f…`. The maker's pin `6cf04028` is its ancestor.
- **Read whole:**
  - my brief; the standing door brief (THE LANDING DOOR and THE RECORDS DOOR); the standing landing brief; maker brief 4798; maker report 4798 (C, as a claim);
  - THE_HANDOFF §2, §3, §4.5–§4.9 and §8 (with §8.8's index);
  - `TESTING_DOCTRINE.md` at the head; `STANDING_AUTHORITY.md` rules 19–38, 63, 64 and 89; rulings 122–160 and the readings of 157–160 (`RULINGS_2026-09-30.md` at base); ruling 6 of 2026-09-05;
  - `copy-report.py` at the pin (sha256 `41203bad03da2d84…`, equal at C HEAD);
  - `pii.py` at the head; `test_your_number_never_reaches_the_mind.py`; the register's appended 29 lines; §8.10; the ledger change; the log line; the commit message;
  - door 4782's and door 4783's Advisory and Could-not-verify sections; door 4751's Advisory; door 4793's items 2, 3 and 6 and its A2–A6;
  - the CI door's posted review (I masked addresses and long digit runs before reading it).
- **Read in part:** the other report sections, `check_landing.py` (check 5) and `test_fictional_register.py` (the tables and the scan).
- **What I ran:** in my own detached worktree `<S>/4815/wt` (made from W2, moved only with `checkout --detach`, now removed), container `spine-intake-test-pg-4815`, worker id 4815. Every command and its result is below.
- **Clock:** `date` printed `Thu Oct  1 07:21:33 IST 2026` (01:51:33 UTC) at start and `07:45:19 IST` (02:15:19 UTC) at the end.
- **Facts in my brief that the bytes contradict:**
  1. **"all nine checks".** The raw API lists eleven check runs on the head, all `completed|success`. The nine the maker saw queued are there, plus `success-condition (the oracle)` and `AI code review (advisory)`.
  2. **"the register's entries 22/23 precedent" for pinning.**
     - Entries 22 and 23 are precedents for the entry's shape: the refusal recorded first, the revert order, and condition 4 of entry 23 resting on a capture "on the records branch".
     - The precedent for pinning a landed record rather than editing it is the first `_VERBATIM_RECORD` row (`ef5c9199`, #72, 2026-08-30) together with ruling 6 of 2026-09-05. That ruling refused redacting landed transcripts and pinned narrowly.

## 1. The carry
- **Patch-ids, 5 of 5 equal (`git patch-id --stable`):**

| # | carried | source | patch-id |
|---|---|---|---|
| 1 | `1cd77ac4` | `db5ab0c2` | `11935e02` |
| 2 | `2d772621` | `18d95c42` | `ed7fa582` |
| 3 | `01ae0022` | `e05e66e5` | `25abda3a` |
| 4 | `824376e5` | `985042b8` | `eba58447` |
| 5 | `12620023` | `954e5804` | `46671298` |

- **`-x` lines.** Each carried commit has exactly one `(cherry picked from commit <source>)` line, naming its source.
- **Pushed refs (`git branch -r --contains`).** All five sources are on `origin/claude/pii1-e164-build-4768`, whose tip is `954e5804`. #1–#3 are also on `origin/claude/pii1-e164-witness-4758`.
- **Carried trailers (`git interpret-trailers --parse`).** Each carries `Landing-Basis: founder 2026-09-30 · rulings 64 89 (…)`, one `Claude-Session` and one `Co-Authored-By`. That is 5 `founder` and 0 `unattended`.
- **The invariant.**
  - `git diff --quiet 954e5804 12620023 -- <path>` exits 0 for `pii.py`, `test_pii.py`, `test_fictional_register.py`, `test_lifecycle.py`, `test_send_worker.py` and the new W1.
  - It exits 1 for `ARCHITECTURE_MAP.md` alone: blob `ae5bf0bc9ef7` at `954e5804`, `0d41b1b0d8b7` at the head.
  - Outside the 7 paths, the product head against `main` exits 0.
  - Of the 7 paths, `git diff --name-only aec4670b e1273607` lists only the map. `aec4670b` is an ancestor of `main`.
  - Main moved by two landings: #317 (`85434a0e`, 12 paths: 11 under `exchange/`, 1 under `session/`) and #318 (17 commits).
- **The map.** Its diff against `main` is exactly the unit's symbol lines:
  - `162 → 163 files` and `153 → 154 match test*.py` (hunk at 986);
  - `+ test_your_number_never_reaches_the_mind.py` (hunk at 1150).
  - The source's hunks sit at 961 and 1125, so the shift is 25.
  - `python3 -B tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0, at `12620023` and at `4507f955`. No regeneration was needed.
- **Source contract.**
  - `stranger.check_source()` at the head returned the contract with no `Refused`: 14 files bound, `reviewed_base` `ac26388c…`, six required ids.
  - None of the 7 paths is among the 14 bound files in `tools/stranger_sources.json`. Outside the 7 the tree equals `main`, so the 14 are unmoved.
- **Size.** Product numstat over `aec4670b..954e5804` is +417 −28 over 7 paths, 1 added and 6 modified. Per-commit numstat matches entry 31's attribution: #1 35/3 + 80/0 + 173/0; #2 2/1; #3 3/2; #4 59/6 + 15/2 + 9/9 + 4/4; #5 39/3.

## 2. The values law on the landing itself
- **The tip's guard over every added line.** I walked the head's `pii.non_fictional_pii` over every `+` line of `git diff -U0 e1273607 4507f955`: **1498 added lines in 15 files, 0 flags.**
  - Over all six commit messages, the only flags are the `Co-Authored-By` trailer lines (`email`).
  - `check_landing --base origin/main --head HEAD`, run by me: exit 0.
    - `6 commit(s)  15 path(s)`
    - "person-data: ✓ clean over 1498 added line(s) in 15 file(s) (… exemptions: 1 row(s) …)"
    - "check_landing: ✓ all five checks clean"
- **How W1 assembles its probe.**
  - `_DIGITS` is `"".join(` of three string fragments `)`, and `_NUMBER = "+1" + _DIGITS`. No literal run exists in the bytes.
  - The three fragments are byte-identical to those `main`'s `test_pii._asm` already joins into `_REAL_PHONE` (`test_pii.py:39` at `e1273607`), so this follows a precedent on `main`.
  - The assembled value is deliberately real-shaped: a NANP ten outside 555-01xx, because the guard must refuse it.
  - Every assertion that holds the value is written `assertTrue(x not in y, msg)`, with a message naming the leg and the place, never the value.
  - The person-data in the requests is fiction: `wren@example.edu`, and the campus's own `living.EP[living.OKAFOR]`. The model's seat is a spy, so no network is reached.
- **The three new `_VERBATIM_RECORD` rows (1 → 4).** I printed shapes masked after `+1555`:

| path:line | masked shape | occurrences in file |
|---|---|---|
| `research/FORK_SWEEP_RAW.md:447` | `+1555ddddddd` | 1 |
| `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md:98` | `+1555ddddddd` | 1 |
| `fix_plan.md:17788` | `+1555dddd` | 1 |

  - For each of the three: the next two digits are not `01`, the head's rule refuses it, `main`'s `PHONE` yields no such hit, and the file is unchanged from `main`.
  - Contexts, read with digits masked:
    - FORK_SWEEP: a format-comparison example in an opt-out discussion.
    - FABLE-RECORD: a door's evidence line quoting `channel_suppressions=[('+…',True)]` read back by a test.
    - fix_plan: "Scenario: `+…` texts STOP".
  - These are fiction or machine spans, as doors 4782 (§4) and 4783 (§3) found.
  - **Pinning rather than editing is lawful:**
    - `fix_plan.md` is append-only (§2.3);
    - ruling 6 of 2026-09-05 refused "redacting the address in 33 landed transcripts" and chose a narrow pin;
    - the first `_VERBATIM_RECORD` row is the same form.
  - The ruling-64 bypass door answered NO.
  - Check 5 reads only `_COMMIT_TRAILER` (`check_landing.py:787` and its docstring at 851–856). Re-adding any pinned value on an added line is therefore refused at landing.

## 3. What was not carried, and why
- **Reproduced through the tool.** I ran `copy-report.py` (sha256 `41203bad…`) with my head worktree as W and a scratch destination outside any worktree:
  - plan: "REFUSED: …: a phone-shaped run the person-data guard refuses, not on the --machine-numbers list, at source line(s) 51, 127, 250; nothing written" (exit 2);
  - door 4751: lines 46, 70, 83, 85, 93 (exit 2);
  - maker 4758: line 23 (exit 2).
- **Masked census.**
  - 11 refused runs: plan 3 (`+dd ddd dd` then `xx`); 4751 7 on 5 lines; 4758 1 (`+dd dd dddd dddd`, the drama-range literal).
  - The 4751 runs are masked `…xx` shapes at lines 46, 83 and 85; `now+dddddddd` at line 70; and three class-(iv) fiction sentences at line 93.
  - **7 of the 11 runs are refused by `main`'s guard too.** All 3 of the plan's, 4751's lines 46, 83 and 85, and 4758's line 23.
- **The same tool with `main`'s `pii.py`** (my worktree at `e1273607`) refused the same three sources at the plan's lines 51, 127 and 250, 4751's lines 46, 83 and 85, and 4758's line 23. It wrote no file for any of them.
  - So none of the three was carriable at `main` either. The cure adds four refused runs, all in 4751 (lines 70 and 93).
  - None is a person's number.
- **Rule 38: lawful to leave them on the records branch.**
  - `6cf04028` is on `origin/claude/checkpoint-continuation-20260923`.
  - `gh api repos/librationhq/platform/contents/exchange/session-prepared-2026-09-25/<path>?ref=6cf04028` (GET) returned the three files: `PLAN.md` size 31221, blob `ff31ef2e…`; 4751 size 24796, blob `59b479df…`; 4758 size 19394, blob `0ee0bcfe…`. Each blob equals C's blob at the pin.
  - They are therefore retrievable "from a named API path". Entry 23 on `main` already rests a condition on a records-branch file in the same form.
  - The landing's lawful basis does not rest on them. The ruling-64 bypass door (4783) and the ordinary door (4782) are carried; 4751 is the plan door.
- **A value-free copy before the merge is not required, and cannot be made lawfully with the existing tool.**
  - Its `--machine-numbers` list is only for runs "verified as machine numbers", and these are masked shapes and fiction.
  - A hand-redacted copy would be editing evidence.
- **Door 4793's report, which the brief did not name: lawful and value-free.**
  - Its landed copy is byte-equal to the transform of C's file. That file is now committed: added at `640a392e` (04:01:10 IST) and present at `6b00f4e6`, sha256 `da838f3ab412fc63…`, pushed.
  - The tool passed it with 0 redactions.
  - The register note on entries 28 and 29 rests on it, so rule 38 favours carrying it.
- **All four carried copies reproduced byte-equal through the tool's own transform:** DOOR-4782 (`1b4c7ddf…`), BYPASS-4783 (`d104187d…`), MAKER-4768 (one account-name redaction, `5d63eb4a…`) and LANDING-DOOR-4793 (`da838f3a…`).
- **The co-founder-name rule was active.** One `libration-cofounder-*.md` memory file exists (counted, not opened), and the rule redacted 0 occurrences. This settles the maker's could-not-verify.

## 4. The register
- `main`'s `CHECKER_CHANGES.md` is a byte-prefix of the head's, by Python `startswith`: 171,639 → 184,314 bytes (+12,675). Entry 30 is `main`'s last, so 31 is the next number.
- **The note on entries 28 and 29** sits at the file's end and points back; nothing in 28 or 29 is edited. Each quote is found verbatim in 4793's report:
  - item 2's signature (line 62);
  - "Words only." (64); "Every changed sentence is true of the bytes:" (65); "Green at the head:" (71);
  - "#9 was signed by door 4720's §7; #13 is signed by this report." (74);
  - "My answer, from the bytes. …" (91); "NO." (93); "Twelve of W-NO's 17 assertions are in N1:" (94);
  - A2 and A3.
  - The quoted wording of entries 28 and 29 is found in `main`'s register.
- **Entry 31 carries everything rulings 64 and 89 ask:** what changed (the numstat matches per commit); why; the commits; the control recorded first (door 4783's A3(a)); that check 5 reads only `_COMMIT_TRAILER` (A3(c), true in the code); the three rows named for his striking (4751 A9, 4783 A3(d)); the ceilings; the revert (whole, newest first); and the digest.
- **Quote check (wrap-safe, my script).**
  - Register: 59 spans, 0 not found. Door 4751's spans are found in C's blob at the pin.
  - Message: 38 spans. 33 are found in their attributed sources. The 5 not found are the maker's own run lines (`Ran 31 tests in 31.584s` and four more), which are its own claims.
  - Doctrine: 9 spans, 0 not found.
  - I checked attributions by advisory label. One is mislabelled (A2 below).
- **The control at #4, re-derived on the landed lineage.** At carried `824376e5` the pii-lint row gave `exit=1 · Ran 31 tests in 31.962s · FAILED (failures=1)`, naming exactly `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md`, `fix_plan.md` and `research/FORK_SWEEP_RAW.md`, and no walled path.

## 5. The E\* admission (§8.10, 200 → 202)
- `main`'s doctrine is a byte-prefix of the head's (+2,481 bytes). §8.9 states 200, so 200 + 2 = 202.
- **The two ids exist at the head.** Generated by me from the syntax tree:
  - `…::YourNumberNeverReachesTheMind::test_a_number_TYPED_on_the_web_never_reaches_the_mind`
  - `…::test_a_number_TEXTED_never_reaches_the_mind`
  - Both are equal to §8.10's ids.
  - W1 is in default discovery. By `statespec_shards.partition` (imported, `main()` not run): 154 modules, complete, W1 in shard 4.
- **Door 4782's sentence is verbatim** at its §7 (line 191): "In my reading, W1 qualifies under the doctrine's §2 as written, and so do both of its tests." Its three grounds and "Admitting it is the hand's act, by a dated append." are verbatim too.
- **Could-not-verify carried.** Two of 4782's could-not-verify items are carried: "CI on Linux with Python 3.12, and the full oracle." and "The texter-in-danger leg, …".
- **Ruling 159's reading is quoted verbatim** from `RULINGS_2026-09-30.md`. Ruling 159 reached `main` in `85434a0e` (`git log -S`).
- **My check, as ruling 159's door.**
  - **W1 meets §2's letter.** It drives the public entries `POST /api/reports` and `POST /webhooks/sms/inbound` and then the worker's `beat`. It reads the sealed `understand.pipeline_degraded` back through `GET /api/console/cards/{card_id}/ledger` behind a sign-in. It uses a fixed `living.NOW`. This is the same shape as §8.7's admission.
  - **It bites on the landed lineage:**
    - at carried #3 `01ae0022`: `exit=1 · Ran 2 tests in 21.950s · FAILED (failures=2)`. The first assertion fails: seven steps' prompts carried the digits (`['u1','u2','u3','u4','u6','u7','u8'] != []`);
    - at the head: `exit=0 · Ran 2 tests in 19.306s · OK`.
  - My own could-not-verify for this admission is under Could not verify.

## 6. The ledger
- I used the ledger's own `parse` and `counts_block` (imported from `test_capability_ledger`) at both ends:
  - rows 212 and 212; GREEN 59, AMBER 60, RED 63 at both; every class and state count unchanged;
  - 0 parse errors; 0 rows whose state moved; no ids added or removed.
- Only `L-S5.verify` changes. In its cell 2, the old text is a prefix of the new (+406 characters); its state (AMBER), witness and evidence cells are equal.
- The appended sentence matches door 4793's A6 and §6 and the head's G-LS-1 cell ("Only the texted half is built").
- `test_capability_ledger` at the head: `exit=0 · Ran 3 tests in 0.798s · OK`.

## 7. Rule 36 and the trailer
- **The trailer paragraph, as git parses it:** `Landing-Basis: founder 2026-09-30 · rulings 63 64 89 (exchange/RULINGS_2026-09-24.md), ruling 159 (exchange/RULINGS_2026-09-30.md, on main since 85434a0e) · the plan PII-1, its door, and doors 4782 and 4783`, then one `Claude-Session` (count 1), then the Fable and Opus `Co-Authored-By` lines. There is no blank line inside it.
- **Every cited ruling predates the landing:**
  - `## 63 · `, `## 64 · ` and `## 89 · ` exist in `RULINGS_2026-09-24.md` at the base;
  - 159 is in `RULINGS_2026-09-30.md` at the base, and `85434a0e` is an ancestor;
  - ruling 6 of 2026-09-05 is on `main`.
- **No ruling above 160 is cited by number.** I took the highest number cited after "ruling(s)" over all added lines and all six messages: 159. No PR- number above 188 appears.
- **Content of 161–168.** Their topic words, from C (`gateway_accepted`, throttl, freshness, living-audience, minting, per-card verifier, audience step 2, SES accepted, 60-minute), give 0 hits in the records lines and the messages.
- **Both co-author lines: lawful.**
  - They match `e1273607`'s trailer paragraph exactly in order and shape, and the standing brief's template.
  - The Opus line is truthful attribution of the maker's own commit.
  - The unit brief's Fable-only line is the departure, disclosed in the maker's report (Basis 5).

## 8. The message against the bytes
- **Verified true from the bytes:**
  - the carry paragraph (shift 25; archmap text);
  - "7 product paths … 1 added … 6 modified; +417 −28 by numstat";
  - the invariant paragraph (blob ids; #317's 12 paths under `exchange/` and `session/`);
  - the review chain quotes;
  - "What no door read: nothing in the product" (true by the invariant) and "No door has read the records commit". I am that reader: I read the register append, §8.10, the ledger cell, the log line and the four copies through the transform;
  - ruling 124 ("662 lines"; "1,803 lines"; two added lines in 4793's report);
  - "7 compared, 6 identical and 1 differing";
  - "No web path changes";
  - the ledger paragraph (4782 speaks of the card ledger route only: lines 193, 214 and 219);
  - the evidence paragraph (equality at `6cf04028`; 4793's copy not committed at `6cf04028`; "The other three copies are byte-equal");
  - the trailer count (5/0);
  - the rule-28 block, verbatim from `STANDING_AUTHORITY.md`;
  - the checker sentence. The provisional commit `cbff65b0` exists, its tree is `9c65ce51…` and its parent is `12620023`;
  - "165,585 bytes" (`git diff e1273607 4507f955 | wc -c`).
- **Imprecise in two places** (A1, A6). Neither is a false fact about the bytes.
- **§4.7 (4) from the API.**
  - `gh api repos/librationhq/platform/pulls/319`: `title == subject` True, and the body equals the commit message minus its subject and trailer paragraph (15,420 = 15,420 characters).
  - Proven byte for byte from `git cat-file commit`: `subject + "\n\n" + body + "\n\n" + trailers + "\n" == message` True.
  - The body carries no "Generated with" line and no `Co-Authored-By`.
  - The timeline shows six `committed`, one `referenced` and one `reviewed` event, and no `renamed` event.

## 9. The CI, read once
- **Command:** `gh api repos/librationhq/platform/commits/4507f955…/check-runs --paginate`, at about 07:37 IST. All eleven runs read `completed|success`:
  - `the door (libration-door)`: 22:45:53Z → 23:24:58Z = 39m05s;
  - `the deterministic checker`; `shard 1 of 6` … `shard 6 of 6`; `console witnesses (vitest)`;
  - `success-condition (the oracle)`: 23:06:02Z → 23:06:05Z;
  - `AI code review (advisory)`.
- **Reviews:** one, by `libration-door[bot]` (Bot), `APPROVED`, 2026-09-30T23:24:56Z, on `4507f955`.
  - Header: "**libration-door — records door, exit 0 → APPROVE**".
  - Meta line: "model served: claude-haiku-4-5-<date>, claude-opus-5; effort requested: xhigh".
  - Verdict line: "RECORDS SAFE".
  - Its advisories 3.2 and 3.1 coincide with my A2 and A9. Its NOT ESTABLISHED items 3.3–3.7 and 3.12 are established above from the bytes.
- **The cap:** `tools/door.py:167` `MAX_DIFF_BYTES = 800_000`. The diff is 165,585 bytes and the door judged.

## 10. Rulings 124 and 147
- **Ruling 124.**
  - The product diff has 0 lines (added, removed or context) carrying any held name.
  - The whole diff has two added lines, both in 4793's carried report:
    - "`proof/verify` appears on one context line (DESIGN.md A21)."
    - "Two added evidence lines, in door reports, mention `verify_libration_export.py` and `proof/verify.py` as things read, not changed."
  - Both are text in evidence. No held file, verifier path or migration is touched. Lawful under 124 ("new work is outside them").
  - The message's "naming files it read" fits the second line only (A6).
- **Ruling 147.** None of the 15 paths is under `web/` or `design/` and no word is seated. The only surface change is behaviour behind the existing value-free 422 and the triage route. The claim holds.

## 11. What is true of `main` after this merge, and what stays owed
These are my probes, assembled at run time and printing kinds only, `main` → head.
- **Now refused, which `main` admitted:**
  - `+1` then a real-shaped ten: `[] → ['phone']`;
  - a non-NANP E.164 number: `[] → ['phone']`;
  - the same glued after a hex letter (`Called+…`): `[] → ['phone']`;
  - a `+7` NPA 555-01xx: `[] → ['phone']`. The anchored `+1` holds;
  - the class-(iv) fiction-plus-hours sentence: `[] → ['phone']` (a disclosed fail-safe over-refusal).
- **Still admitted, fiction:** E.164 `+1` NPA 555-01xx (`[]` at both ends).
- **Still blind at both ends, as disclosed:**
  - the `00` prefix;
  - `+33 6 NN NN NN NN`;
  - an eleven-digit run starting 1;
  - `+ ` followed by digits;
  - `%2B`.
- **Owed, all disclosed in entry 31:**
  - F-2 is the founder's;
  - a witness against a one-digit country code (4782 A1, 4783 A1);
  - a pattern-level witness for the hex look-behind (4782 A6, 4783 A2);
  - migration 0111's POSIX copy is now narrower (4783 A5);
  - "assignable" is not established.

## What a person sees
- Nothing on a screen changes.
- **A reporter who types or texts a call-back number written the way an SMS provider writes it** (`+`, the country code, the digits) no longer has that number sent to the model.
  - The card goes to `triage_review`, in front of a person, with a sealed `understand.pipeline_degraded` whose payload names `PersonalDataInPrompt` and never the value.
  - No `ai_runs` row is written.
  - The operator's ledger, behind a sign-in, shows the degraded event without the number.
  - The intake's own answer never echoes it.
  - That reporter loses machine triage, as every separated-form number already did on `main`.
- **An operator typing such a number into a console line** gets the existing value-free 422. The same happens for two fiction spellings (a `+1` fiction number followed by an hours group, and `+NPA55501xx`).
- **A number written `00…`, `+33 6 …`, `+ …`, `%2B…` or as eleven bare digits starting 1** still reaches the model, exactly as on `main` today.

## BLOCKING
**None.**

## Advisory
- **A1. The copy tool's refusal is framed as the cure's effect, and it is not.**
  - The message says "entry 31 records the tool's refusal, which door 4783's A4 foresaw". Entry 31's ceiling "*The records copy tool refuses more*" goes on to "Measured at this landing: … refused three of this unit's own sources".
  - Measured by me: the same tool with `main`'s guard refuses all three sources (the plan's lines 51, 127 and 250; 4751's lines 46, 83 and 85; 4758's line 23). None of the three was carriable before PII-1.
  - The cure adds four refused runs, all in 4751 (lines 70 and 93). A4 described `align()` on extensions of pre-cure copies; these refusals come from `gate()` on new copies.
  - Each sentence is literally true. The juxtaposition misleads a reader about why the plan is not on `main`.
  - Cure: a dated note in the next records part, carrying the main-guard measurement above.
- **A2. Entry 31's still-blind ceiling misattributes a quote.**
  - It quotes "So a real number written in any still-blind spelling reaches the model …" as "door 4782's A3, driven".
  - The sentence is verbatim, but it sits in 4782's §2 (line 68). A3 says the same thing in other words. The CI door's ADVISORY 3.2 says the same.
  - Cure: a dated note.
- **A3. Rule 38 durability for the three uncarried reports.**
  - They are retrievable today: I took the API blobs at `6cf04028` and they equal C's.
  - Entry 31 names the branch and the commit but no per-file digest. SR-2(iii)'s practice is a pin by digest.
  - Cure: the next records part names each blob id (`ff31ef2e…`, `59b479df…`, `0ee0bcfe…`) or its sha256.
  - Later, possibly: a disclosed marked form in the copy tool for fiction and masked runs. That would be a tool change needing its own door.
- **A4. Ruling 159's "carries every could-not-verify beside it".**
  - §8.10 carries two of door 4782's eight could-not-verify items: the two that bear on W1.
  - The other six concern the scanner, the bare container, NANPA, r17 and effort. If he reads "every" literally, they are omitted.
  - Cure, if so: a dated append. My own could-not-verify for the admission is below.
- **A5. A landed comment still makes a claim neither door established.**
  - The comment above `_VERBATIM_RECORD` (`test_fictional_register.py:284–285`) still says "so none is an assignable number". 4783's A3 and could-not-verify, and 4782's could-not-verify, say this is not established.
  - Entry 31 discloses it under "*Not established:*", so the hedge is not promoted in the record. The code comment still asserts it.
  - Cure: a one-clause comment correction in a later unit. The file is a checker, so that needs its own door and register line.
- **A6. Two small wordings in the message.**
  - Ruling 124's "naming files it read" fits only one of the two lines. The other names `proof/verify` as a context-line string in #318's diff.
  - "a named human's triage queue" — W1 asserts `base = triage_review`, not a named assignee.
  - No cure is needed beyond the next records note.
- **A7. Door 4793's report is carried here, not in "the next records part" that #318's trailer named.**
  - The maker read it from C's working tree before it was committed, rather than at the pin. I verified its bytes equal C's committed blob (`640a392e`/`6b00f4e6`).
  - The next records part should not carry it again (`copy-report.py` would be a no-op extension).
- **A8. The trailer cites rulings 63, 64, 89 and 159 but not ruling 122.**
  - Precedent `e1273607` cites 122 for landing new units. The unit brief gave this text, and the basis is still true.
  - Separately, the unit brief named the Fable co-author line only, while the standing template and the precedent carry both lines. The orchestrator's two briefs disagree; the maker followed the precedent and disclosed it.
- **A9. Entry 31's map clause omits part of the line's change.** It names "the count 153 → 154 of `test*.py` files" but not the same line's `162 → 163 files` (CI door 3.1). Incomplete, not false.

## Could not verify
- **Content of rulings 169–175.** I did not locate them in C at `6b00f4e6` under the patterns I searched. My check that no ruling above 160 is cited covers numbers in full, and content only for 161–168 (by topic words).
- **W1's own run line in CI.** Shard 4, where `partition` places W1, completed `success`. I did not read that job's log.
- **CI on Linux with Python 3.12 for W1 specifically**, beyond that shard's success. **The texter-in-danger leg, the operator's queue text and the lexicon's rendering** were not re-driven by me. These are my could-not-verify for the E\* admission (ruling 159).
- **NANPA's assignment status** of the 555 area code (no network). "Assignable" is not established by me.
- **That the pull request body was never edited.** The REST body equals the message byte for byte and the timeline shows no rename. Body-edit history is not in the GET APIs I used.
- **Whether the CI door's served models** (claude-haiku-4-5 and claude-opus-5, xhigh requested) were the most capable available that day.
- **The full oracle locally.** Not run. The record is CI's `success-condition (the oracle)` success.
- **Hold-close in the carried evidence.** I did not read every line of the four evidence copies whole: 1,040 added lines in all, 271 + 203 + 313 + 253. I verified them as the doored sources through the tool's transform, and searched every added line for vault, hold-close and walled-path markers: none.
- **My own effort setting, and the tokens spent.**

## Closure
- **Container `spine-intake-test-pg-4815`:** 0 containers and 0 volumes (`docker ps -a`, `docker volume ls`). Every module run removed its own.
- **No process of mine remains.**
- **Scratch worktree.** `<S>/4815/wt` was clean before removal (`status --porcelain --ignored` gave 0 lines), and `git worktree remove` exited 0. W2 has 0 status lines. C was read only.
- **Scratch files** are only under `<S>/4815/`.
  - I deleted my scratch copies of the three refused sources (`src/plan.md`, `src/4751.md`, `src/4758.md`), which held masked shapes and fiction.
  - The remaining files are value-free by the tip's guard.
- **The harness refused nothing.**
- **My slips, disclosed:**
  1. My first pii-lint run had no working directory set, so it ran in the session's own checkout (`ac26388c`). That gave `Ran 27 tests … OK`, which I discarded. Nothing was written there (only the pre-existing ignored `.claude/.oriented/`). Every later run went through `run.py` with `cwd` set to my worktree.
  2. One diff of the builder's report showed the build account's home path in my own tool output. I wrote it nowhere.
  3. A zsh `====` expansion error on one read-only chain.
  4. A stray `gh api` GET to a non-existent contents path inside a loop, output discarded.
  5. My copy-tool rerun at `main` ran through `sed`, so the "exit 0" it printed is `sed`'s. The refusals rest on the tool's own REFUSED lines and on the absence of the output files (`ls`).
  6. `test_check_landing`'s subprocess left an ignored `evals/__pycache__/` in my worktree. I removed it before removing the worktree.
- **Module runs at the head** (`SPINE_TEST_WORKER=4815`, `dirty=0`):
  - pii-lint `Ran 31 tests in 29.793s · OK`;
  - W1 `Ran 2 tests in 19.306s · OK`;
  - `test_capability_ledger` `Ran 3 tests in 0.798s · OK`;
  - `test_lifecycle` + `test_send_worker` `Ran 55 tests in 40.511s · OK`;
  - `test_suite_integrity` + `test_tenancy_guard` + `test_archmap` + `test_check_landing` `Ran 115 tests in 111.553s · OK`.

SAFE

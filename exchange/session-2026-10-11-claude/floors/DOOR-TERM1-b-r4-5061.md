*Saved verbatim by the orchestrating hand from worker 5061's round-4 SubagentHandback message (DOOR-TERM1-b round 4, the ruling-64(b) door over TERM-1's round 4, a7664287d..8eda4e00a; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:59 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5061, round 4: the ruling-64(b) bypass vantage over TERM-1's delta `a7664287d..8eda4e00a` on `claude/term1-correction-hold-5056`. I only checked. Nothing was written in W or in any repository, and there was no fetch, push or gate.

**Verdict: SAFE.**
- No checker is weakened, skipped or bypassed.
- The over-refusal direction is now held from both sides: each sabotage turns the witness red.
- The calm predicate is unchanged.
- One changed assertion is not quoted as a before/after in the register note (A1). It is not a weakening: the control leg is checked exactly as before, plus a new precondition.

**Measured opening and close (`date`, IST).**
- Opened 06:47:20 on 2026-10-12. Your message says "past 06:55"; my clock read 06:47.
- At opening: W HEAD `8eda4e00a35ef95904d01fb93a37826f319dd029`, as expected; porcelain 0 lines; containers matching 5061: 0; no leftover of mine (`/private/tmp/claude-501/5061` absent). `git log a7664287d..HEAD` lists twelve commits.
- Closed 06:55:57. HEAD `8eda4e00a…`, porcelain 0, containers 0. Both exports are deleted. I confirmed with `cmp` that `ratify.py` was pristine before deleting.

**Method.**
- Fresh `git archive` exports of `8eda4e00a` and `a7664287d`, with the walled pathspecs excluded. `sheets/`, `founder-lane/` and `sealed-lane/` were confirmed absent.
- `git diff --shortstat a7664287d..8eda4e00a` gives `6 files changed, 214 insertions(+), 40 deletions(-)`.
- Unit runs used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5061 PYTHONPATH=<export> python3 -P -m unittest …`, one module per call. My scripts ran as `python3 -I`, or `-P -E -B` from a separate scripts directory.

## 1 — Assertion multisets, round 3 → round 4 (Python by AST; vitest by `expect(` chain)

**`test_terminal_correction_hold.py`:** 49 → 51; removed 2, added 4.
- REMOVED (1): `self.assertTrue(issue_correction(conn, tenant_id=tenant, card_id=card, corrects_event_id=event, reason=…, actor_ref='dean-rivera', harmed_recipients=[f'rt-{uuid.uuid4().hex[:8]}']))`
- It became: `self.assertEqual(issue_correction(… harmed_recipients=[f'rt-…'] if harmed else []), harmed)`. **Quoted by the maker.** It is stricter for V1 and V2, since `issue_correction` returns `bool(harmed)` (`correction.py:105`).
- REMOVED (2): `self.assertEqual((organ.TheTerminalHolds._base(conn, tenant, control), self._dispositioned(conn, tenant, control)), ('closed_not_campus', 1))`
- It became: `self.assertEqual((organ.TheTerminalHolds._base(conn, tenant, card), self._dispositioned(conn, tenant, card)), ('closed_not_campus', 1))`, inside `for leg, card in (("CONTROL", control), ("CONFESSED", confessed), ("NONHARM", nonharm))`.
- **This one is not quoted as a before/after.** The maker's report says "nothing was removed", and the note says "Assertions added, none removed … the CONFESSED, NONHARM and CONTROL legs, as subtests". The control leg is still asserted with the same expected tuple, and `self.assertEqual(self._holds(conn, tenant, card), [])` is added in front of it. So it is moved and strengthened, not weakened (A1).
- ADDED: the generalised control/legs assertion above; `self.assertEqual(self._holds(conn, tenant, card), [])`; the 20-word bar `self.assertEqual([n for n in (len(sentence.split()) for sentence in str(refused.exception).split('. ')) if n > 20], [], str(refused.exception))`; and the new `issue_correction` form.
- The −13 lines are those two assertions, the old loop header and its `issue_correction` call lines, and three docstring lines.

**`Holds.test.tsx`:** 90 → 104; removed 2, added 16 distinct.
- The two removals are exactly the maker's two `…ByText` calls:
  - `expect(await findByText('A correction on this card waits for its confession.')).toBeTruthy()` became `… 'A harm correction on this card waits for its confession.'`;
  - `expect(queryByText('A correction on this card waits for its confession.')).toBeNull()` became the same with "A harm correction …".
- The third change is `const CONFESSION_LINE`, from `'A correction …'` to `'A harm correction …'`.
- All three are quoted in the note with before and after (note lines 22–25), as is the Python `issue_correction` change (line 26).
- Every other vitest change is an addition: the neutral line, the face checks (`escmeta` / `.esc` / not `.escwhat` / `p.exportnote`), the one-mark `toHaveLength(1)`, the reach and confession lines, and no-calm.
- No marker was added to either file.

## 2 — My round-3 A1, built (`52b0dd941`)

The CONFESSED and NONHARM legs stand beside CONTROL as subtests. I re-drove both sabotages in my export, restoring and checking with `cmp` after each:

| sabotage | result in `test_terminal_correction_hold` |
|---|---|
| over-refusal: any `correction.issued` refuses, the real reasons kept (`owed = list(owed) + [{'reason': 'any_correction'}]`) | **RED** `(leg='CONFESSED')` and `(leg='NONHARM')`, each `ValueError: DRAFT, not locked: a harm correction on this card is not yet made right (any_correction). 'Not ours' would close the card over the people it names. Nothing was written.` V1, V2 and CONTROL stay green (`Ran 7 tests in 43.440s` / `FAILED (errors=2)`) |
| the read dropped (`owed = []`) | **RED** `(drive='V1')` and `(drive='V2')`: `ValueError not raised : 'not ours' closed a card over a harm correction nobody confessed`. The new legs stay green (`Ran 7 tests in 39.649s` / `FAILED (failures=2)`) |

The over-refusal direction is now held from both sides: the harm that should be refused, and the lawful dispositions that must be admitted.

## 3 — The 409 split (`ratify.py:447–448`)

- I evaluated the refusal expression from the tip's AST with sample reasons:
  - `"DRAFT, not locked: a harm correction on this card is not yet made right (awaiting_confession). 'Not ours' would close the card over the people it names. Nothing was written."` gives 15 / 11 / 3 words per sentence.
  - With two reasons: 16 / 11 / 3.
  - In every case the mark, every reason and "Nothing was written." are present.
- The route still carries it. `_a_refusal` returns `str(exc)` for a `ValueError` (`console_api.py:1041–1042`), and AC-15 is green asserting 409 with the mark in `detail`.
- The new 20-word assertion bounds sentence length from above and nothing else. A shorter text passes it just as well, so it admits nothing a shorter text would not.
- As before, the witnesses pin only the mark and the reason word, not "Nothing was written." (A3).

## 4 — The `UNSTAGED` set (`Holds.tsx:150`, `:689`)

`RETURN_HOLDS` has 10 words (`correction.py`). Parsed from the tip's `Holds.tsx`:
- `CONFESSION_STAGE` = {`awaiting_confession`, `correction_not_sealed`};
- `REACH_STAGE` = {`last_inch_open`, `never_sent`, `no_last_inch`, `unreached`};
- `UNSTAGED` = {`correction_unreadable`, `reach_unreadable`}.

The sets overlap nowhere, and no set word falls outside `RETURN_HOLDS`. The words in no set are `reopen_not_sealed` and `returns_to_triage`. With the id-less `awaiting_confession`, which `confessing` excludes, those are the three silent-never-calm words.

The `clear` predicate is byte-identical between round 3 and round 4, and it still requires `data.correction_holds.length === 0`. So:
- no hold word lets a held card read calm;
- every non-silent word renders exactly one line inside one `.esc` card with one `p.exportnote` mark;
- only the three silent words render no line and no mark, by design.

## 5 — The product files

- `ratify.py` (+2 −2): only the string literal inside the existing `raise` changed (the diff shows the two sentence lines).
- `worker.py` (+10 −2): **the docstring-blind AST is equal** (`docstring-blind AST equal: True | raw AST equal: False`).
- `Holds.tsx` (+41 −20):
  - two words moved out of the stage sets into `UNSTAGED`;
  - a third line under the same `(confessing || reaching || unstaged)` guard;
  - the face moved from `div.escwhat` to `div.escmeta` in an `.esc` row, and the mark from `div.escmeta` to `p.exportnote`;
  - L1's noun changed.
  - The shape guard and the calm predicate are untouched.
- Nothing admits what was refused before.

## 6 — The register note (`8eda4e00a`, +49 −0)

- **Append-only:** one hunk `@@ -723,3 +723,52 @@`. The round-3 file (725 lines; unchanged from main, `git diff --quiet a2eed0dfb a7664287d` exits 0) is a **byte prefix** of the tip's file (`cmp` of the prefix: equal).
- **Revert order:** the note's `52b0dd941 a146b36eb 7cc68649e 739786279 3b004095a 5dc970019 e447c8415 7dd9c2d98 084fdcab0 9179d5ff4 40db116d0` matches `git log --format=%h a7664287d..8eda4e00a` exactly, minus the note commit itself.
- **Lock-batch record:** present ("Held with the founder's batch, not decided here": `never_sent` and `no_last_inch` with item 42; TERM-1's lines in the same ruling-147 batch as item 48's W-1..W-8 and J6's S1/S3; three-state renders owed).
- **The note says no instrument moved.** That is consistent with the diff: no file under `evals/`, `tools/`, `.github/` or `scripts/`.

## 7 — Modules on the pristine round-4 tip, each run once

| module | result |
|---|---|
| test_terminal_correction_hold | `Ran 7 tests in 43.660s` / `OK` |
| test_ac15_worst_night | `Ran 3 tests in 68.127s` / `OK`, `[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)` |
| test_triage_exits | `Ran 36 tests in 19.741s` / `OK` |
| test_human_act_actor | `Ran 10 tests in 19.112s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 39.639s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 22.414s` / `OK` |

- `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0).
- The person-data guard (`packages.spine.pii.non_fictional_pii`) over `git diff --unified=0 a7664287d 8eda4e00a`: `added lines scanned: 214 | lines with kinds: 0 | kinds: {} | whole-text kinds: []`.

## 8 — Close
W is unchanged (HEAD `8eda4e00a…`, porcelain 0), containers 0, exports deleted.

## BLOCKING

**None.**

## Advisory

- **A1. One changed assertion is not quoted as a before/after.** The CONTROL disposition assertion was rewritten from `… control …` to `… card …` inside the CONTROL/CONFESSED/NONHARM loop (section 1, REMOVED (2)). The maker's report says "nothing was removed", and the note lists CONTROL among the additions.
  - It is strengthened, not weakened: the same expected tuple on the control card, plus a `_holds == []` precondition.
  - The test is new in this branch, so no assertion on main moved and no numbered register entry is owed.
  - A later dated line in the note quoting that before/after would make "every changed assertion" literally true.
- **A2. The fourth ceiling (`a146b36eb`, a harm correction naming no `corrects_notice_id`) is named, not cured.** It is stated as door 5084's reading, not driven. Making the field required is the founder's product decision (batch item 42's addendum). It is not a bypass: it holds; it does not admit.
- **A3. The refusal's tail is unpinned.** No witness asserts "Nothing was written." or the "'Not ours' would close…" sentence, so a shorter refusal keeping only the mark and the reason word passes every check, as it would have in round 3.
  - Also, by arithmetic: the first sentence is 14 words plus one per distinct reason, so seven or more distinct reasons on one triage card would break the 20-word bar the new assertion pins with one reason.
  - Cosmetic: server copy with no screen, per door 5084 §5.
- **A4. Still standing from earlier rounds.**
  - the read-before-lock race (P2) in the organ and in `dispose_not_campus`;
  - AC15-1 (a) and (b), the false reds, on the hand's docket;
  - item 42's option (1) wording;
  - `LateDisposition.tsx:96`.

## Could not verify

- I did not run the web tests or `tsc`: they are not on the brief's list. Sections 4 and 5 for `Holds.tsx` are from parsing and reading the source. The face's CSS effect (no uppercase on `.escmeta` and `.exportnote`) is the maker's and door 5084's reading; I did not render it.
- I drove neither the fourth ceiling nor the many-reasons sentence length.
- The maker's A2 sabotages on the mark gate were run in W, not by me.
- Token cost was not measured.

SAFE

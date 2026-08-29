# DOOR RECORD — THE CURE ROUNDS' FINAL DOOR (2026-08-29, CONFIRM; the audit batch may land)

**The artifact:** the two cure rounds that answered the road-walk audit's
refusals — ROUND A (the `claim.reratified` arc's five findings: the F1 wrong-
predecessor pointer, the F2 concurrency hole, the F3 half-restoration, the F4
misattribution, the F5 guard-semantics limit, plus the EXPORT_FORMAT
supersession section) and ROUND B (the orchestrator-pass's ten micro-door
findings, cured by a maker that died on an API error after writing; its work
measured complete and here CHECKED for correctness).

**The discipline:** maker ≠ checker end to end — the arc maker, the cure
makers, the orchestrator, and this door are four different hands. This door
drove every load-bearing claim itself: the F1 scenario on a throwaway DB, the
F1 strip, the F2 concurrency witness ×5, the psycopg savepoint probe, the lock-
cycle analysis, the T9 bypass and its legitimate-history counter-case, the §18
word-level diff, and every suite at exact counts. Verdict persisted verbatim
below, BEFORE any banner quotes it.

---

## THE VERDICT (verbatim)

CONFIRM

**Verdict: CONFIRM — with seven minor findings, none falsifying a cure.** Every substantive claim of both cure rounds verified true by my own drives, my own diffs, and my own suite runs. The findings below are prose-precision defects of the exact species this campaign prosecutes, enumerated for symmetry; none is load-bearing, none hides a defect, none misattributes. House precedent (Door 2, CONFIRM with six non-falsifying findings) governs.

## FINDINGS

1. **`verifier/EXPORT_FORMAT.md:8` — minted false positional claim, in the spec's own honesty paragraph.** Quoted: *"The final section, \*Reading a supersession\*, describes what a `payload` field means."* Ground truth: the final section is `## What the producer refuses to mint` (:259, already last at HEAD :184); the cure inserted "Reading a supersession" at :193, **second-to-last**, while calling it final. The narrowing's strike-and-append form is otherwise lawful and the section's content is true. Severity: **minor** — but it is a false sentence inside the one paragraph whose job is exactness, and the cheapest cure in the batch (one word, or move the section to the foot).

2. **`packages/spine/triage/ratify.py:91-93` (ratify docstring, Raises clause) and the comment paragraph "WHICH base this card is standing in…" — still describe the pre-lock read path.** Quoted: *"raises from `commit_action` if the card moved between the read and the write (the CAS refuses rather than writing over whatever moved it)"*; *"a card that moved in between is refused rather than written over."* Ground truth: after F2, `SELECT … FOR UPDATE` makes movement between read and write impossible for this act — `console_api.py`'s own new text says so ("belt rather than brace… nothing can move the card between the locked read and the write"). Vacuously-true conditionals, not falsehoods, but item 12's charged species. Severity: **minor**.

3. **`packages/spine/triage/ratify.py` F2 comment block** — *"the control leg proves it: the same race from `triage_review` still refuses the loser by CAS"* — present-tense narration of the pre-cure diagnostic; against today's tree the triage_review race loser gets **200 as a named supersession** (the behaviour change itself). The cure is named one sentence later ("so it is cured here"), but the sentence as read is false of the tree. Severity: **minor**.

4. **`evals/records/door-the-road-walk-2026-08-29.md`, section B justified list — one of the 23 "justified" cites no longer lands.** Claimed: `AFTER_THE_SITTINGS_MACHINE_TRACK.md:225` *"still lands on the words the finding quotes."* Ground truth: *"the founder's own relaunch"* now sits at **:228** — the F-S5 strike edits above it (file mtime 14:13) shifted it three lines after the list was written. The other 15 extension-bearing cites, all 7 extension-less cites, and all 3 prosecuted-as-defect cites land exactly (measured each one). Severity: **minor**.

5. **Ran-25 asymmetry** — `door-the-road-walk-2026-08-29.md:160` and `ROAD_WALK_HANDOFF_2026-08-29.md:160` still print `test_triage_exits → Ran 25, OK` with no MOVED note, while the identically-moved seal count got explicit ~~11~~→12 corrections in both files and in THE_ROAD_SITTINGS. Actual: **Ran 36** (the arc added 11 witnesses). Both files carry disclaimers making the blocks historical ("only that one row is corrected… the other five stand as the walk recorded them"), so no strict falsehood — an inconsistently applied correction convention. Severity: **minor/trivial**; a one-sentence append cures both.

6. **`3_Engineering.md:2175` — three imprecisions inside the new disclosure (the enumeration itself is complete and its arithmetic closes).** (a) *"That is the whole diff"* — my word-level diff finds one more no-word-lost in-place change unnamed: the colon after *"without asking us"* moved to the far side of the inserted *"re-derived for this cure…banner"* clause — the same species as the disclosed period move. (b) *"the bold run that closed at `HAND,`"* — at HEAD the bold ran through `repo-keyed (…):**`; it did not close at `HAND,` (the split-at-HAND change is real; the HEAD-side description is imprecise). (c) *"T9 now holds this row to exactly one full-length digest"* — T9 holds it to one full-length digest **in the `canonical-manifest sha256` position**; the cured row lawfully carries a second full-length digest (the restored prior seal) and T9 stays green — unqualified, the sentence contradicts the row it sits in. Severity: **minor** each.

7. **`packages/spine/worker.py` (F3 restoration note) — quotation normalization.** The note says *"line 436 reads"* and quotes *"ratify from… nowhere"*; HEAD reads `from... nowhere` (three periods) and the sentence spans 436-438. The restored STRUCK clause itself is **character-exact** (`no waiting clock times \`triaged\`;` — verified byte-for-byte against `git show HEAD:` 436-437). Severity: **trivial** — named because this house marked a four-byte minted bold.

## VERIFIED TRUE — my own outputs

- **F1 line + drive** (worker 51, throwaway DB): `payload["supersedes_seq"] = None if staged_count else sealed_seq` at ratify.py:328. Drove the door's scenario: folded A → staged B → third act C: staged words `[claim.ratified, claim.reratified, claim.reratified]`, **B's pointer = 1** (plain case exact), **C's pointer = None**; sealed chain `(1,ratified,-) (2,reratified→1) (3,reratified→None)`. PASS.
- **F1 strip** (scratch copy, worker 53): reverted the one line → `test_a_THIRD_act_NEVER_points_at_an_act_it_did_NOT_supersede` **FAILS** ("AssertionError: 1 is not None"); the three pre-existing supersession witnesses **PASS** stripped — and so does `INSIDE_ONE_BEAT` (accidentally right, as its own docstring now admits). The maker's honest finding reproduced exactly.
- **F2**: pre-read verified inside `conn.transaction()` with `SELECT … FOR UPDATE`; concurrency witness **5/5 OK** (worker 52, no flake). Claim (a) measured myself on psycopg 3.3.4: inner `conn.transaction()` rollback left the outer alive on an autocommit connection (probe rows `['after-inner-rollback','outer']`, inner write gone). Claim (b) structural: fold locks `spine.chain_state` and never touches `spine.cards`; ratify locks the card row and never touches `chain_state` — the wait graph is one-directional (fold→ratify via the events→cards FK KEY SHARE only), no cycle possible.
- **F4**: 0120:18-19 states the law verbatim ("The mirror in statespec/model.py's CLOSED_LITERALS lands in the same change; a word and its table row travel together"); 0122:18-19 restates crediting 0120 by name; 0123:37-47 and `test_triage_exits.py:277-287` both carry the strike-form correction. **F5**: membership guard real (`literal not in REFINEMENT[action_name]` → refusal; `_literal` refuses to choose for the two-word tuple); fold-writes-events reasoning sound — `INSERT INTO spine.events` exists in exactly one production file, `store/fold.py`, and its poison path quarantines a beat after the 200.
- **Item 7**: worker.py:1065-1074 strike verified; `_ratified_claims` reads `literal = ANY(RATIFICATION_LITERALS)` `ORDER BY seq DESC LIMIT 1` — both words, newest wins. `RATIFICATION_LITERALS = REFINEMENT["operator_ratify"] = ("claim.ratified","claim.reratified")`, guard `s.base in (TRIAGE_REVIEW, TRIAGED)` — all as documented.
- **§18 Registry row** (item 8): my own word-level diff vs `git show HEAD:` (423→2041 tokens, 11 opcodes) confirms exactly **six substitution sites** — the full 64-char headline digest, `**RE-SEALED at the value above**`→`RE-SEALED at `a9a1127f…``, `it`→`the value above`, and the three block prefixes — plus the disclosed bold-run and period changes; **4 English words + 4 hash tokens = 6 sites: the arithmetic closes** (residuals in finding 6). Full prior seal `a9a1127ff7ffd8ff…e0d09ef1` printed in the row (at HEAD it stood in exactly two files — verified); master-mirror cite converted to a name; master still reads `a9a1127f` — the OWED one-re-seal lag is accurate. **Digest recomputed via the repo's own `section22_manifest()`: `631793abf38f88f809a96cf55d41ed17223f27aab97f1dbc1f8f2445a7e3c983` — exact match**; `check_pins.py`: four pins ✓, §22 seal ✓ (5 blocks), exit 0.
- **T9** (item 9): header "attacked nine ways", NINE CASES index with T9 row; code slices to the one Registry-row line, asserts exactly one row, one in-force digest, refuses duplicate pairs. **Drove the bypass myself**: superseded trio injected earlier in pair form → T9 **FAILS naming all three duplicated paths**; legitimate truncated no-path history entries → **PASSES**. Suite: **Ran 12, OK**, exit 0.
- **Item 10**: all named anchors resolve (check_pins :101/:126/:146 with `~~← in force.~~` struck+dated and `← IN FORCE.` carried, fork sentence at the foot; BOOK_V V-F09:479 / V-F10:501 / V-F14:543 / V-F19 at foot:613; Storm's ⚑ block exactly :37-48 through the report-count clause; CEREMONY_DIFFS Edit B :27-28, "or is removed outright" rendered plain — section C's self-prosecution accurate; struck BOOK_V numbers land on V-F09 / prose in V-F17 / a blank line, exactly as the record claims; the accounting 23 converted · 23 justified · 3 prosecuted closes). One justified cite rotted — finding 4.
- **Item 11**: THE_ROAD_SITTINGS `~~11/11~~` → 12/12 dated correction with T9 named and re-measured; handoff Ran-12 correction appended below the historical block, old words struck, `[emphasis added]` note at :279 — both in lawful form.
- **Suites, actual outputs** (item 13): test_statespec **Ran 29 OK** · test_triage_exits **Ran 36 OK** · test_human_act_actor **Ran 9 OK** · test_console_lexicon **Ran 17 OK** · test_migrations **Ran 10 OK** · test_assignment_words **Ran 5 OK** · test_section22_seal **Ran 12 OK** · test_reason_visible **Ran 20 OK** · apply_harness **"db-apply: GREEN"** (0123's law line exercised: supersession word seated, card-free seal refused) · web **9 files / 226 tests passed, 23.5s** · `npx tsc -b --force` **exit 0** · check_cites **RED 0 · AMBER 122 · files 6 · banners 148** — baseline exact.
- **Hygiene** (item 14): fix_plan.md **186 insertions / 0 deletions**, one tail hunk @16423; migrations 0001–0122 untouched (0123 the only addition); HEAD **339ed29**; stash **empty** — re-verified at close; my hands wrote nothing into the repo (all drives in scratchpad; my drive containers removed).

## NOTES

**Item 3 judgement — the behaviour change is LAWFUL under the ruled shape; flag one line at landing, no re-ruling required.** Grounds: (1) The founder's ruling as sealed in 0123 — *"allow the second, but make it EXPLICIT — a new event literal that points back"* — is stated over **any** second ratification of one card, unqualified by base; the triage_review race loser is literally a second ratification, and it now lands named, attributed, and reasoned. (2) The old 409 was never a ruled behaviour — it was the CAS's incidental sentence (*"something else has moved it"*), which named nobody and threw a named human's typed verdict away; refusing was one of the three shapes the founder was offered **and declined**. (3) **No witness asserted the 409-loser**: at HEAD, test_triage_exits contained no Barrier/race test and no test anywhere asserts the CAS sentence (verified by grep at HEAD and now); nothing was falsified or deleted — the surviving 409s (wrong-base, engaged-overlay, manual-route) are unchanged and still witnessed. (4) The change is documented where callers meet it (console_api.py:1064-1084, "said rather than discovered") — accurately, including that the CAS 409 is now belt-not-brace, which I verified by lock analysis. Caveat for the founder: his driven exemplar was the `triaged` self-loop; the 200-for-both on the `triage_review` leg is a consequence he has not explicitly seen. One line at landing suffices.

**Item 2 residual judgement — the disclosure is accurate and sufficient; no sentence over-promises.** All three sites (ratify.py, 0123, EXPORT_FORMAT) strike the old "fold order preserves stage order" promise and state the true limit: the lock serializes the decision, not chain order; the null-rescue rule is called a RESCUE, non-null pointers correctly called exact (they target already-folded seqs — verified), and EXPORT_FORMAT tells the reader to treat a possibly-concurrent null as UNRESOLVED. The residual it discloses is real and honestly sized: under a race, "highest seq wins" can serve the earlier operator's claims — the spec says exactly this. Curing it means reordering a shipped migration's ruled fold semantics — correctly deferred, and worth the founder's eye as a standing item, not a blocker.

**Item 5 judgement — the new witness suffices; do not strengthen the pre-existing three.** Each pre-existing witness pins a distinct true property (word choice, pointer resolution, who/why attribution); the defect lived only in the folded+staged+third-act arrangement, which the new witness owns and which my strip drive proves it alone catches. Force-feeding that arrangement into the siblings would duplicate coverage without adding discrimination.

**For the founder's eye at landing**: ① the route-contract change (note above); ② the fold-order residual as a standing docket item; ③ findings 1–6 as one cheap cure batch (a word in EXPORT_FORMAT, two docstring sentences in ratify.py, `:228` in the record, one Ran-36 sentence in two files, three words in the §18 disclosure); ④ still-owed items the cures correctly did not claim: ARCHITECTURE §5.9's row still reads `triage_review` only (F-T5, disclosed), F-B2's walk.py in-place rewrite, F-B5's missing door, the master mirror's one-re-seal lag. Also noted: check_pins attributes the ceremony to "Eighth Council ruling 6" where 3_Engineering.md and the record say "D-123 ruling 6" — both formulations predate these cure rounds; I did not adjudicate which name is canonical.

---

## CLOSURE

Four hands, three cure rounds, one CONFIRM. The batch may land. The seven
findings go to one micro-cure batch (adopted at the orchestrator's dispatch,
micro-doored per house pattern for post-CONFIRM cures); the two standing
items for the founder — the triage_review route-contract line and the fold-
order residual — travel in the landing report; the still-owed list (§5.9's
row, walk.py's form debt as struck by the audit, the master mirror's one-
re-seal lag, the vault/D-078 rows) stays owed and named.

Two notes on the audit's own accuracy, adopted as corrections to this door's
elders: the ARCHITECTURE §5.9 item — the arc maker DID amend §5.9 (the door's
"still reads triage_review only" refers to the pre-arc state it verified
against; the current tree's row carries the amendment) — resolved by this
door's item-10 anchor checks; and finding 4's one rotted justified cite is
exactly the class the ruled cites-tooth (the founder's council REC 1, this
day) exists to end.

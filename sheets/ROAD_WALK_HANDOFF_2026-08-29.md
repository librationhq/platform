# THE ROAD WALK — what was executed 2026-08-29, and what is still the founder's

**For the main agent: audit this. Everything below is uncommitted in the working
tree. Verify each claim against the artifact, and say plainly where it is wrong.**

---

## PART 1 — WHAT WAS DONE

### 1 · SITTING ① (the seal-act)
- `.env` and `*.env` added to the `<!-- EXECUTABLE: .gitignore -->` block in
  `3_Engineering.md` AND to `.gitignore`. Byte-identical (verified by sha256 of
  the extracted block vs the file).
- The RIDER (the `spine.oncall_contacts` seed) is **staged, not faked**:
  `sheets/SITTING1_RIDER_SEED_PENDING.md`. No live environment exists (no
  terraform state, no `DATABASE_URL`), so per the rider's own fallback the SQL
  waits with `<TENANT_ID>` / `<ONCALL_REF>` unfilled.

### 2 · THE BATCHED §22 RE-SEAL CEREMONY (`sheets/CEREMONY_DIFFS.md`)
Executed — **and the sheet was wrong in three places, each caught by reading the
code it would change:**
*(→ OVERSTATED — see CORRECTION (a) at the foot of this sheet, 2026-08-29: it was
wrong in TWO. The SECOND bullet below describes one of two options the sheet
itself named, and the walk took the sheet's other named option.)*
- **The sheet said the `policy-floors` row "MOVES to GATES".** It was instead
  **WIRED IN PLACE inside `GATE_CHECKS`**, because six declared rows are
  load-bearing: AC-8's "6 GATE_CHECKS × 4" is pinned under `FLOORS_SHA256`, and
  CONTINUITY_CHARTER's campaign-done clause needs six reachable. Moving it would
  have left five. (The sheet's own retire-form text — "the row above is WIRED" —
  assumed in-place too.)
- **The sheet proposed a struck "retire-form" left as the dict VALUE.** That
  would have kept the label in `GATE_CHECK_WAIVERS`, and `run_evals.py` filters
  every waived label OUT of execution — the row would have printed its own
  retirement on every run while never running. The entry was **REMOVED**; the
  retirement is recorded as a comment beside the wired row.
- **Adding `web-tests` to `success-condition`'s `needs:` was not enough.** That
  job runs `if: always()` and read only `needs.gates.result`, so a red
  `web-tests` could not fail the build. The aggregate step now reads and refuses
  a non-success web result.

Also in the ceremony:
- The console's witnesses wired into CI for the first time. **Measured at
  wiring: 226 tests across 9 files, 24.3s** — the sheet's "191 tests / 7 files"
  was stale, and its claim that `package.json` has no test script is false
  (line 10 has one).
- `CANON_SECTION22_MANIFEST` + `CANON_SECTION22_SHA256` recomputed via the
  repo's own `section22_manifest()`, with a new entry appended to the seal's
  history comment naming what moved and why.
- `packages/spine/tests/test_section22_seal.py` T8 updated: **six declared,
  four wired, two waived**, plus a new `assertNotIn("policy-floors", ...)` guard
  so the retire-form-as-value trap cannot return.
- The GATE_CHECKS header's three "three" counts corrected by an **appended
  dated paragraph**, never by rewriting (this file corrects by appending).

**A P0 was introduced and then caught before it could ship.** The aggregate step
first carried `needs['"'"'web-tests'"'"'].result` — a shell quoting idiom
written inside a `${{ }}` expression. `actionlint` refused the whole workflow:
no jobs would run, the required `success-condition` context would never report,
and CI would go from working to dead — **while `run_evals.py` printed GREEN,
because the oracle never parses YAML.** Fixed at the canon line
(`needs['web-tests']`), re-materialized, re-sealed. **`actionlint` is now part
of the verification set** — a lint the oracle cannot do is a lint a hand must.

Smaller fixes in the same act: `node-version` quoted; both `run:` steps named
in house style; one sentence this hand had written into sealed bytes (that the
sheet's 191/7 "was true when written") replaced with what can be evidenced.

### 3 · Q-2 (branch protection) — ALREADY SATISFIED, the sheet was stale
Live API read-back: `required_status_checks: ["success-condition (the oracle)"]`,
`strict: true`, `enforce_admins: true`, force-pushes off, deletions off. The
oracle gates merges. Nothing needed doing.

### 4 · THE ⚑ SWEEPS
- **A5b (loading flag) — CLOSED at three sites**: `design/console/DESIGN.md`
  (the A5b register row and the ambiguity block) and `web/src/console/Storm.tsx`.
  Ruled at the founder's 4AM council of the same day.
- **The storm-day ordering** — the ruling recorded in
  `web/src/console/ConsoleShell.tsx`'s mount comment, with an honest disclosure:
  the conditional ordering is an **unbuilt arc** (the shell cannot tell calm from
  storm at that line), so until it lands a real storm renders in calm order.
- **The quarantine's six** were already discharged at `A43-RAT 2026-08-15`; only
  the books lagged — cured in BOOK DELTAS 3 (below).
- **NOT DONE, deliberately** — Storm's nine sentences and the dispatcher lane's
  ~forty. See Part 2.

### 5 · TWO SENTENCES THAT WENT FALSE
`packages/spine/walk.py` and `packages/spine/worker.py` both said the
unratified-`triaged` limbo was "timed by no clock" and that the fork was
"owed at his next sitting". Both became false the hour the 4AM council's
waiting-clock arm landed. Corrected, dated.

### 6 · BOOK DELTAS 2 — the sheet's own mark line
All seven rows were applied at the 4AM council under the founder's ⌁, but
`sheets/BOOK_DELTAS_2_FOR_RATIFICATION.md` still carried a blank `⌁ ______`
while the books it authorized carried nine dated corrections. The mark is now
recorded, quoting his words, naming the doors, and stating that the build wrote
it as his scribe.
*(→ OVERSTATED — see CORRECTION (b) at the foot of this sheet, 2026-08-29: the
quoted string is the build-written banner's phrasing, not his verbatim speech.
The sheet itself says so; this summary did not.)*

### 7 · BOOK DELTAS 3 — new sheet, staged then ratified and applied
`sheets/BOOK_DELTAS_3_FOR_RATIFICATION.md`. Rows 1–4 are corrections the tree
already proves:
- **V-F09** ("six unratified sentences on a destruction surface") — stale by two
  weeks; all six ratified at `A43-RAT 2026-08-15` and pinned under four teeth.
  The correction also names where the live instance of that class MOVED.
- **BOOK_II × 3** — the quarantine row (unruled → ruled), "48 authored" (48 is
  the COUNTING pin; D-084's accounting is 62 authored / 40 counting), and the
  E16.7(3) vesting phrase the 2026-08-20 ruling disambiguated.
- **BOOK_0 × 3 pin snapshots** — including **a cite path that does not exist**
  (`web/src/lexicon.ts`; the real file is `web/src/console/lexicon.ts`), counts
  re-measured at tip (113/87, not 107/81); the corpus pins (62/48/>30); the
  notice templates (21 rows across three releases, 14 ratified).
- **`sheets/DEPLOY_RUNBOOK.md` §V.1** — the witness-gate row BOOK DELTAS 2 left
  behind while curing its two siblings.

### 8 · ROW 5 — the gap the founder's own ruling left, opened and closed
- **Opened as `V-F14` in BOOK_V**: the 4AM waiting-clock arm gave
  unratified-`triaged` a CLOCK but no LEVER. From that base the only human acts
  were `early_not_campus` and `merge`, and both are gated on
  `terminals_unblocked`, which the very escalation that clock opens blocks via
  `stale_pending`. A named human paged about a real person's report could
  neither carry it forward nor honestly close it. The resolve/re-open race is
  thirty seconds wide.
- **Cured**: `operator_ratify`'s guard widened to `{TRIAGE_REVIEW, TRIAGED}` in
  `statespec/model.py` — the precedent a door already set for
  `early_not_campus` when it caught the identical dead end one act earlier.
- **The cure's first cut was wrong and was corrected before it ran**: the
  lawful-base TUPLE was passed straight to `commit_action`, which takes ONE base
  (it builds `Base(base_now)` and puts that value in the SQL CAS). Rewritten to
  `dispose_not_campus`'s pattern: read the card's base, refuse by NAME if §5.9
  does not allow the act from there, pass that single base, let the CAS
  re-assert at the write. `expect_base` is no longer a literal in that module —
  `_RATIFY_BASES = _lawful_bases("operator_ratify")` ASKS the statespec.
- **Measured**: `TRANSITIONS.generated.md` regenerated — **7144 reachable states
  UNCHANGED · 28664 → 29452 transitions · 44 actions, every one still
  reachable.** A widened guard, not a new axis.
- **Witnesses**: the old dead-end test was **moved** to a base genuinely past
  ratification rather than deleted (a refusal nobody witnesses is a refusal
  nobody keeps), and a new one proves the limbo card gains `claim.ratified` and
  becomes workable by organ 6.

### 9 · RECORDS
Three `⟢` banners appended to `fix_plan.md`'s tail (the road walk; the door's
catch of the P0; the founder's word and what it bought). A status block appended
to `sheets/THE_ROAD_SITTINGS.md` recording that much of the sheet was overtaken
by the founder's own 4AM council. The TSA candidate pair was **wire-verified**
(both returned `Status: Granted` sub-second; root chains fully disjoint —
DigiCert vs Sectigo/USERTrust), so the Gate A sheet's largest unverified claim
is now measured. Vendor TERMS remain unread.

### 10 · FINAL VERIFICATION STATE
```
python3 evals/check_pins.py                                    → all four pins ✓, §22 seal ✓ (5 blocks)
python3 -m unittest packages.spine.tests.test_section22_seal   → Ran 11, OK
/tmp/actionlint .github/workflows/ai-code-gates.yml            → exit 0, clean
python3 evals/run_evals.py                                     → RESULT: GREEN ✅
python3 -m unittest packages.spine.tests.test_statespec        → Ran 29, OK
python3 -m unittest packages.spine.tests.test_triage_exits     → Ran 25, OK
```
**DATED CORRECTION 2026-08-29 (micro-door F3), appended rather than edited
into the block above — the block is what this walk MEASURED at its own
moment, and a re-measurement written over it would erase the measurement:**
the `test_section22_seal` row read ~~`Ran 11, OK`~~ and now reads **`Ran 12,
OK`**. A twelfth case was added after this handoff was written, by the cure
for the audit's own DOOR 1 / F-S1 —
`test_T9_the_registry_row_agrees_with_the_seal_it_registers`, which holds
§18's Registry row to the seal `evals/check_pins.py` enforces. Only that one
row is corrected here; the other five were not re-measured by this hand and
stand as the walk recorded them.

**DATED APPEND 2026-08-29 (the cure rounds' final door, finding 5; re-measured
by the micro-cure hand):** the `test_triage_exits` row has since MOVED the same
way — the `claim.reratified` arc added 11 witnesses after this handoff was
written, so the suite now runs **`Ran 36, OK`**; its `Ran 25` above was true at
the walk's moment and stands unstruck, per the same convention.

Job order in the workflow: `gates → web-tests → success-condition → ai-review`.
**Nothing is committed.** Everything waits in the working tree.

---

## PART 2 — WHAT IS STILL THE FOUNDER'S

### A · Needs his READING, not just his permission
- **Storm's nine sentences** (`web/src/console/Storm.tsx`'s
  `⚑ FLAGGED, NOT SMUGGLED (§11-A42, the quarantine's precedent):` block —
  ~~`:33-45`~~, **CITE→ANCHOR AND CORRECTION 2026-08-29**: the span was wrong by
  two even on the day it was written; the nine sentences run from the `⚑` line
  through the `report-count word ("N reports")` clause, which
  `crucible/BOOK_V_THE_GAP_LIST.md`'s `### V-F09 · The quarantine's human
  sentences` already records as `37-48`) and the
  **dispatcher lane's ~forty** (`sheets/DISPATCH_LANE.md`). These are
  build-authored human sentences on live operator screens, outside the four
  surfaces `test_console_panel_sentences.py` sweeps. A cite records that HE READ
  AND BLESSED them. He has not read them, so no cite was minted — permission
  makes it possible, it does not make it true. **What's wanted next: a
  ratification sheet in the A43/A44/A45 shape putting those sentences to him.**

### B · Decisions, where permission is not the missing input
- **The wire-tier fork.** Serverless (standing default) vs dedicated. The honest
  ratio is **14–20×**, not 20×, and the sheet compares an infra floor to a GPU
  line. **The headline price ($1,060–1,230/mo) belongs to the MIDDLE option;
  K3-dedicated has no price at all.** Reversible for two DB rows. Recommendation
  on file: keep serverless, and measure the TTFT-vs-total split before buying.
- **`GATE_A_MIGRATE_PATH`.** **It is not one act but two on one undecided
  network path**: the ordered migration apply AND the `spine_app`
  `ALTER ROLE … LOGIN PASSWORD`. RDS is not publicly accessible and a password
  may never enter a migration. If the sitting rules only the migrate job, the
  app-role swap silently has no route.

### C · Facts and credentials only he holds
- **The RIDER's two facts**: the campus `tenant_id` and the on-call human's
  **NAME** (not a phone or email — the channel stays the seam until the wire
  gate).
- **The §II hands-list**: AWS account hardening + budget cap number · DNS zone
  confirmation and low TTLs · `SPINE_SESSION_SECRET` (minted in his own shell) ·
  `FIREWORKS_API_KEY` re-seat (and the vendor ceiling if 3 campuses are in view)
  · `SPINE_TENANT_ID` / `SPINE_PAGE_BASE_URL` · the TSA endpoint NAMES · WORM
  mode + `object_lock_retention_days` + `worm_bucket_name` · where tofu state
  lives (no backend block exists, deliberately) · the ntfy endpoint · the go
  word.

### D · Records that must not be written by the hand that moved the seal
- **A new append-only D-078 row** carrying this ceremony's new manifest, the new
  `CANON_SECTION22_SHA256`, and `check_pins.py`'s post-act sha256
  (`7e1a95147d457d8d766dfa0d570fe3d61579e06cba66c69e3712370b4abebeac`). The
  D-078 record fell behind at `cfaf88c` and this act moves it again.
- **The vault amendment.** Past re-seals cited a vault decision record. Law 1's
  own word is "ever" — no agent writes the vault. If that law should admit an
  exception, the amendment is his, in the vault, in his hand.

### E · The landing
Nothing is committed. The doored PR path is his.

---

## PART 3 — THE AUDIT CHARGE

Verify, do not trust. Specifically:
1. **Re-run all six commands in §10** and confirm the stated results.
2. **Read the §22 diff in `3_Engineering.md`** and confirm: six GATE_CHECKS still
   declared · `policy-floors` wired in place · no `policy-floors` key in
   `GATE_CHECK_WAIVERS` · the header's counts corrected by APPENDING, not
   rewriting.
3. **Confirm the seal moved lawfully**: `CANON_SECTION22_MANIFEST` and
   `CANON_SECTION22_SHA256` moved TOGETHER, the history comment gained an entry,
   and the entry's attribution is honest (his ruling, this hand's keystrokes).
4. **Check the workflow**: `actionlint` clean, `success-condition` both NEEDS and
   JUDGES `web-tests`, and both comment headers are whole and attached to the
   right jobs.
5. **Check the statespec change**: 7144 states unchanged, all 44 actions
   reachable, `expect_base` no longer a literal in `triage/ratify.py`, and the
   moved dead-end witness still refuses by name.
6. **Read the book corrections against their sources** and confirm none
   overstates. Every correction should be APPENDED with the stale words left
   standing as the record.
7. **Look for anything attributed to the founder that he did not actually do.**
   That is the failure mode this walk was most at risk of, and the one that
   matters most.

---

# CORRECTIONS — 2026-08-29, appended (this sheet corrects by appending)

This sheet is the walk's own record of itself, so it must not be silently
improved. The original words above stand; these two entries qualify them.

**Anchor:** `evals/records/door-the-road-walk-2026-08-29.md` — DOOR 1, finding
**F-S7**, and DOOR 4, finding **F-B6**. Written by a later hand under the
founder's 2026-08-29 written exemption for the mechanics, seated in that same
record (*"Yes — seat it, then cure."*).

## (a) §2 — "the sheet was wrong in three places" is TWO, not three

The SECOND bullet — *"The sheet proposed a struck "retire-form" left as the dict
VALUE."*, quoted exactly as it stands above — reports as a defect of the sheet something the sheet had already
handled. `sheets/CEREMONY_DIFFS.md:26-29`, Edit B, in its own words:

> the WAIVED entry for "policy-floors" — your 2026-08-19 amendment-1 text —
> becomes a retire-form (house style: struck, dated, the paying acts named),
> **or is removed outright**. Proposed retire-form:

*(The bold on "or is removed outright" is **emphasis added** by this correction;
the source at `sheets/CEREMONY_DIFFS.md` renders that clause plain. Marked
because a correction block prosecuting misquotation may not itself alter, even
by four bytes, the words it quotes — the words themselves are character-exact.)*

**Removal was one of the sheet's own two named options, and removal is exactly
what the walk did.** The sheet was not wrong to offer the retire-form; it was
one of two lawful-looking routes, and only that route carried the defect.

**What survives, and it is worth keeping:** the walk established *which* of the
two options was safe, and why — a retire-form left as a dict VALUE keeps the
label inside `GATE_CHECK_WAIVERS`, and `run_evals.py` filters every waived label
out of execution, so the row would have printed its own retirement on every run
while never running. That is a real and load-bearing finding. **What is
corrected is only the framing**: the sheet offered a choice and did not foresee
the trap in one branch of it; it did not get something wrong. On the honest
count, the sheet was wrong in **two** places — `"MOVES to GATES"` (bullet 1) and
the `needs:`-is-enough assumption (bullet 3) — and offered one two-way choice
whose riskier branch the walk correctly declined.

Counting a choice you were given as an error someone else made is how a walk
flatters itself in its own handoff. Named here.

## (b) §6 — "quoting his words" overstates what was quoted

§6 says the BOOK_DELTAS_2 mark is *"recorded, quoting his words."* The string
the mark actually carries is **`"BOOK_DELTAS_2 ALL SEVEN applied"`**, and its
source is `fix_plan.md:16327` — **committed at HEAD, and inside the
machine-written `⟢ THE 4AM COUNCIL` banner**, where it is one item in a
bullet-run compressing sixteen marks (*"…Q-2 branch protection at close ·
BOOK_DELTAS_2 ALL SEVEN applied · R-1's limbo → …"*).

That is the **banner's** phrasing — the build's own compressed summary of a
ruling he made — not a transcription of what he said. The ruling is real and the
banner is committed; what is not established is that those five words are his.

**`sheets/BOOK_DELTAS_2_FOR_RATIFICATION.md` is itself honest about this** — its
mark parenthetical names the source as *"recorded in `fix_plan.md`'s ⟢THE 4AM
COUNCIL banner"* and states plainly *"Marked here by the build as his scribe…
The mark records the ruling he made; it does not manufacture one, and the
keystroke was not his."* The defect is in **this handoff's one-line summary of
it**, which drops the provenance and promotes a banner's paraphrase to a
quotation. The sheet was careful; the summary of the sheet was not.

The correct sentence: *the mark is now recorded, citing the ruling as the
committed 4AM council banner phrases it, naming the doors, and stating that the
build wrote it as his scribe.*

# MICRO-DOOR — BOTH CURE ROUNDS (2026-08-30, REFUSE-narrow)

**The artifact:** the cures answering `door-the-loop-closes-2026-08-30.md`
(15 findings, F1 the blocker) and `door-the-strike-2026-08-30.md` (2 drivers +
the second inversion). Maker ≠ checker; the door drove the blocker itself on its
own DB with its own script, both directions, per-slot, plus a strip.

---

## THE VERDICT

**REFUSE** — narrowly. *Every cure's ACT holds and I drove the blocker myself both directions; two cure rounds minted two new false sentences, and one door item was neither cured nor reported.*

### N1 · A NEW FALSE INVENTORY SENTENCE — inside the branch the door asked to be checked.
`protect.py`'s third refusal comment: *"…`withdraw_from_approved_notice`'s approved → withdrawn edge, **the one in-flight exit that is not one of `_SERVES`**."* There is a second, live in the tree: `notify/reassess.py::reassess_notice`'s CAS moves `approved → pending_approval` — in `NOTICE_IN_FLIGHT`, out of it, and not in `_SERVES`. Driven with a hook between the CAS and the re-read: both cases hit the SAME branch with the SAME sentence. **The operator-facing sentence stays true in both reachable cases**, and `reassess_notice` has no production caller — so the conclusion survives. But *"it is exactly F8's shape — a census that missed a second site — recurring inside the round that cured F8."*

### N2 · §11, THE SECTION WRITTEN TO CURE F13, UNDER-DECLARES BY THREE AND INFLATES BY ONE.
The sheet declares *"thirteen files… so no later reader has to re-derive it."* Measured: three more carry this arc's own cure and are absent — `test_console_design.py` (the F14 cure itself), `test_human_act_actor.py`, `test_reason_visible.py`. And one listed file belongs to ruling ③, not ruling ①: `THE_CONNECTION_TEST_FOR_RATIFICATION.md`. **Real footprint 16, declared 13.** *"A maker who declared twelve and touched thirteen now declares thirteen and touched sixteen."*

### N3 · F14's `test_reason_visible.py` HALF IS NEITHER CURED NOR REPORTED — anywhere.
The hand-list is correctly unedited, but the brief's "report it" half does not exist outside the door record. Behaviourally covered (both panels import `hasVisibleCharacter`; `test_no_panel_gates_on_trim` scans every non-test `.tsx`), so the gap is structural only. Owed.

### N4 · ROUND B's LANE MOVED UNDER THE DOOR, TWICE — attributed to the live maker.
`corpus_harness.py` gained a `turn_contradictions` guard at 05:48; **`test_corpus` is RED right now** (`FAILED (errors=3)`, `DefectiveCase: ub2.trv1.raise.01: u1.person_implicating is authored False and u4.person_implicating True…`) where it was 43 OK at 05:20. Not either cure round's doing — **it is the tooth landing.** And at 05:57 the `*.trv1.raise.*` family was re-authored away, **falsifying the Round B cure's own charter sentence** (*"the nine `*.trv1.raise.*` cases still author the other asymmetric leg on disk"* — now zero on disk). The asymmetry survives only in `test_understand.py`.

---

## VERIFIED TRUE — the door's own drives

**F1's cure is load-bearing.** Own DB (worker 111), own tenant, driven through the route: `notice_active` / `dispatching` / `approved` each **409**, row unmoved, with the sentence naming the honest act; no-notice / `draft` / `pending_approval` / `withdrawn` / `rejected` each **200**; **per-slot** — slot 0 discharges while sibling slot 1 is live, slot 1 refuses. **The strip returns the false seal on all three in-flight states** (`200`, discharged over a live notice). `_IN_FLIGHT` derived from `NOTICE_IN_FLIGHT`, not restated.

**F3 — the screen and the store describe one card the same way.** `Holds.tsx`'s `n.audience_idx === a.audience_idx` and `protect.py`'s `n.audience_idx = a.audience_idx` are the **same join, same set**, confirmed against a live read. `NoticeHold.audience_idx` carries **no person-data** and is genuinely required. All four cured sentences byte-exact on the surface.

**F4/F11** — the concession is true (`obligations_met` vacuous at every real production write; `holds.py` is the column's first reader) and the live census matches exactly: user triggers 0, rules 0, two CHECKs, six internal RI triggers `=A` (0047 reached it).

**Counts** — six terminal-committing not five, with `reterminalize` inlining the gate; **three** sites corrected and zero uncorrected "five" repo-wide; 22 POST; 8 gated reads; F13's numstat `16 5` (sharper than the door's "+17"); `ACT_CLOCK_SITES` floors match measured `setTimeout` counts exactly.

**The sheet** — 47 rows exactly, all 47 verified against `Holds.tsx` (38 literal, 9 template compositions checked by hand); **⌁ = 0, ⚑ = 0**, 8 blank rules, 12 starred; no cite minted.

**Round B** — F1's six row-instances read from both JSONs, five of six, the carve-out naming exactly the sixth with footnote ⁴ · F2's census re-derived 115/5 · **all nine `never_lowers` driven both directions**, obeying now `[]`, lowering now reds; zero remaining `u1=true & u4=false` authorings · the `source_and_timestamp` bare-null deviation's reasoning **checked against the code and sound** (`seat_the_case` passes no `received`; `COALESCE(…, now())` stamps the wall clock; `compare` treats `None` as unspecified; the `ds.silence.*` precedent is real) · **every pin re-derived, none moved** · `run_tranche.py` AST with docstrings stripped identical to HEAD · **no sealed door record edited** (`door-tranche-2` sha and mtime unchanged).

**Proven, and it explains how four inversions survived:** the same case with `expect.person_implicating` set `True`, `False`, or **absent** yields a **byte-identical verdict**. The live runner has never graded it.

**Suites** — console holds 19 · design 17 · lexicon 17 · panel sentences 14 · statespec 29 · triage exits 36 · lifecycle 17 · understand 35 · prompts 42 · web **253 / 10 files** (Holds 27) · `tsc -b` 0 · apply_harness GREEN through 0123 · check_pins all ✓ · check_cites RED 0 · AMBER 123. **No migration added.**

---

## THE JUDGMENT ON F3's DEVIATION

*"Yes — and it is the strongest judgment in the round."* The test is whether it hides a **lawful** act; it does not — the store is **409 in exactly the state the button is withheld**, per-slot, on the identical join. Withholding removes a ceremony that could only ever end in refusal, which is the rule this screen already applies to an `engaged` overlay and an `approved` notice. *"A refusal an operator has to earn by pressing the wrong button is a worse surface, not a fixed one."* **The deviation goes beyond the brief and is better than the brief.**

---

## THE FINDING THAT OUTRANKS THE FINDINGS

*"Six consecutive rounds now: the code holds under every drive I can build, and
the sentences beside it do not. The pattern is no longer about any one sentence
— it is that this build declares footprints, inventories and counts in prose
that nothing measures, in a repo whose own law is 'a number is measured or it is
remembered.' **Every claim I could turn into a script was right; every claim
that was only an appositive was the one that broke.** The instrument that would
end it is the one this round already built for sentences (the sheet) applied to
CENSUSES: a footprint, an edge inventory and a site count are exactly the three
shapes a test can derive."*

---

## DISPOSITION (the orchestrator's)

N1, N2 and N3 are cured before this lands — three sentences and one report.
N4 is the live maker's lane and its own sentence to fix; `test_corpus`'s RED is
**the tooth arriving**, not a defect, and neither cure round can land until that
lane settles.

**The closing finding is adopted as a proposal, not silently built.** Six rounds
is a measured pattern with a named instrument, and the instrument — a census
guard deriving footprint, edge inventory and site count rather than trusting an
appositive — is the same shape as the corpus/turn tooth the founder ruled this
night. It goes to him with its evidence, because a new standing guard on how
this build writes about itself is his to admit, not a hand's to install.

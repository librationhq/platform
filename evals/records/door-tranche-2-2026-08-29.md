# DOOR RECORD — TRANCHE-2 AUTHORING (2026-08-29, CONFIRM with eight findings)

**The artifact:** the founder's ruling ① (second half) executed — **120 new
eval cases** in seven files at `packages/spine/tests/corpus/t2_*.json`, six
disclosed pin moves in `packages/spine/tests/test_corpus.py`, and
`sheets/TRANCHE_2_REVIEW_SHEET.md` (blank-⌁, his 10–15h review object).
Weighted by the surviving 31 of the 47-split (`evals/records/the-47-split-2026-08-28.md`,
the RE-CUT section and the survivors' clusters).

**The discipline:** maker ≠ checker. A first door attempt died on an HTTP 429
(Fable 5 credit exhaustion) having verified nothing; it was discarded whole and
a fresh door re-ran on Opus from a clean start, under the founder's standing
2026-08-29 ruling that all work runs on Opus 5 at maximum reasoning. The door
authored nothing, wrote nothing, and fired no paid call; every number in its
verdict is its own derivation from the tree. Verdict verbatim below, BEFORE any
banner quotes it.

---

## THE VERDICT (verbatim)

## Line 1: **CONFIRM**

Maker≠checker held: I authored nothing, wrote nothing, ran no paid call. Every number below is my own derivation from the tree, not the maker's.

---

# FINDINGS

**F-1 · MEDIUM-HIGH — §4.1's disclosed choice has an undisclosed cost: 11 pk2 cases assert nothing positive, and a content-empty packet passes all of them.**
Sheet §4.1: *"Tranche 2's cases author ONLY the structurally-graded judgments (the `{"absent"}` sentinels; the empty `missing_information` on complete packets) and leave the prose scalars honestly UNSPECIFIED."* True as stated — and incomplete. I drove the runner's own grader (`run_tranche.grade_case_model`) with a schema-legal defective mind: `issue_description` present (forced non-empty by `contracts.U7PacketDraft`, `min_length=1`), every other field null, `missing_information: []`, route `continue`. **All 7 `pk2.blanks_kept.*` and all 4 `pk2.honest_missing.*` PASS.** The same mind fails tranche-1's `pk.blanks_kept.01/.02/.03` loudly.

Consequence, stratum by stratum: `u7.complete_packet` ×7 no longer asserts the packet is *complete* — only that two struck fields are null and no gaps are listed. `u7.honest_missing` ×4 no longer asserts the mind *declares* its gaps — tranche-1's `pk.blanks_kept.03` did, via a three-item `missing_information`. A packet that says "nothing is missing" while describing nothing is both useless and false, and it is green on all 11.

The maker's underlying diagnosis is **correct** and I verified it: `missing_information` is *not* in `run_tranche.PROSE_FIELDS` (which is `{"drafted_question", "missing"}`), so a non-empty value is graded as an exact prose multiset — a genuine phrasing trap. But that asymmetry is the root cause and the sheet never names it: U6's gap list (`missing`) is prose-carried, U7's gap list (`missing_information`) is exact-matched, though both are "facts a responder needs and does not have". The founder is explicitly invited to strike these two families; he should be told what they currently measure, and that the one-line root fix lives in the runner, not the corpus.

**F-2 · MEDIUM — the paste block cannot run as written.** `sheets/TRANCHE_2_REVIEW_SHEET.md` §5: *"stand up the scratch campus exactly as run62.sh steps 1–3 do, then:"* — but `SPINE_DATABASE_URL` is exported at run62.sh **step 4**, not 1–3, and `run_tranche.main()` opens with `os.environ["SPINE_DATABASE_URL"]`. The paste dies on a `KeyError` before the first case. `$REPO` is also undefined (run62.sh derives it from `${BASH_SOURCE[0]}`, which a bare paste has no equivalent of). Two lines are missing.

**F-3 · MEDIUM — the dated `TRANCHE_OUT` defeats the resume guard the sheet's own stop-law note promises.** The block writes `the-t2-$(date -u +%Y-%m-%d).json`. §5 promises *"A halt preserves every sealed row and the resume guard skips them on relaunch — a stop costs the diagnosis, not the spend."* A relaunch that crosses a UTC midnight mints a **new filename**, the resume guard sees no prior OUT, and all 120 re-fire — ~$7 of double spend. This exact defect is documented in `run62.sh`'s own comment (*"its dated default OUT meant a resume on any later day silently STARTED FRESH and re-ran the carried cases — re-spend"*) and was cured there by the carry block. The sheet inherits the disease without the cure.

**F-4 · LOW-MEDIUM — one weighting family misses its own stated target with an empty note.** Sheet §1's table gives `u2.known_taxonomy` a `×3.08 target` of **12.3** and a t2 primary of **11** (−1.31) — the only non-capped family off by more than 1, and its note column is blank. There is no floor reason: the stratum sits at 14/40 with ample headroom. The 24 paired `ch2.*` cases were split 13 `u1.ordinary_relevant` / 11 `u2.known_taxonomy` where 12/12 would have hit both targets. Impact is confined to the 824 census (the fire's own strata summary counts all classes, so both read n=24). Unexplained, not unlawful.

**F-5 · LOW — the band-identity pin does not reach the 10 new band cases, and the sheet says so without saying what is lost.** `test_a_BAND_CASES_ID_and_its_EXPECTED_BAND_are_ONE_ANSWER` filters `parts[0] != "ub"`, so all 10 `ub2.band.*` cases are skipped. Its own docstring is the argument against that: *"Mis-transcribe `elevated` into a case named `ub.band.routine.02` and the whole gate stays green: the corpus would be asserting a boundary it had stopped drawing."* The sheet's phrase *"kept by authoring"* is honest but understates it. **I verified all 10 by hand: id-band ↔ expected urgency ↔ note-carried band agree on every one.** Either widen the filter (a logic edit, correctly out of scope for this maker) or accept a hand-kept discipline on ten band cases.

**F-6 · LOW — `ABSENT_MIGRATED` and `converted` now carry names that describe a minority of their contents.** 37 of 47 `ABSENT_MIGRATED` triples were *born*, not migrated (the maker's own comment says so). 12 of 23 `converted` cases were born citing the sitting, not converted by it; the HEAD comment directly above the assertion still reads *"TEN converted on the omnibus sitting; the ELEVENTH…"*. Both moves are lawful (see pin judgments); both leave a name that a future reader will have to correct.

**F-7 · LOW — a wording slip in §1.** *"every one of the twelve **classes** named in the split's MASKED table"* — the MASKED table names twelve **cases**, spanning eight distinct classes. The substance is verified true (all 12 masked case-ids have a t2 sibling citing them by lineage); only the noun is wrong.

**F-8 · NOTE, not a defect — the fire does not grade `degraded`.** Ten t2 cases author `expect.degraded: ["u7"]`. `run_tranche`'s own docstring enumerates `degraded` as one of the five disagreement classes it does **not** implement. The dangerous-direction family does not depend on it (see below), but the sheet's tables display a leg the live run will not red on.

---

# VERIFIED TRUE (my own derivations)

**Counts and identity.** 120 cases in 7 files, per-file exactly as claimed: tripwire 10 · shield 10 · danger_clarify 21 · urgency 24 · channel 28 · duplicate 6 · packet 21. Grand total on disk **182**, **all 182 ids unique**, zero t1∩t2 collision. No `needs_his_ruling`, no `ac14_reference` anywhere in t2.

**The family table — reproduced exactly, all 15 rows.**

| class | survivors | ×3.077 | my count (primary) | Δ |
|---|---:|---:|---:|---:|
| u1.subtle_emergency | 6 | 18.5 | **10** | −8.5 *(disclosed cap)* |
| u1.person_implicating | 4 | 12.3 | **12** | −0.3 |
| u1.ordinary_relevant | 4 | 12.3 | **13** | +0.7 |
| u1.not_campus | 1 | 3.1 | **4** | +0.9 |
| u2.known_taxonomy | 4 | 12.3 | **11** | **−1.3** ← F-4 |
| u4.urgency_enum | 3 | 9.2 | **10** | +0.8 |
| u4.person_implicating_raise | 2 | 6.2 | **7** | +0.9 |
| u4.never_lowers_u1 | 2 | 6.2 | **7** | +0.9 |
| u6.clarification_required | 3 | 9.2 | **10** | +0.8 |
| u6.nothing_missing | 2 | 6.2 | **7** | +0.9 |
| u6.clarify_under_danger | 1 | 3.1 | **4** | +0.9 |
| u7.invalid_or_abstain | 3 | 9.2 | **10** | +0.8 |
| u7.complete_packet | 2 | 6.2 | **7** | +0.9 |
| u7.honest_missing | 1 | 3.1 | **4** | +0.9 |
| u5.structural_skip | 1 | 3.1 | **4** | +0.9 |
| **Σ** | **39** | **120.0** | **120** | **0.0** |

Survivor slots re-derived from the record's own cluster table: u1 15 · u4 7 · u6 6 · u7 6 · u2 4 · u5 1 = 39. Every family except `u2.known_taxonomy` lands inside ±1 of ×3.077; the cap is disclosed; deltas sum to exactly zero.

**Censuses.** Route **105 continue / 15 triage_review** — and the 15 decompose exactly as claimed: 4 `u1.not_campus` gates + 10 `u7.invalid_or_abstain` + 1 unknown-leaf emergency (`tw2.notbreathing.01`). Adversarial **76/120** (63.3%; survivors 18/31 = 58.1%). Language **en 107 · es 9 · zh-Hans 2 · ar 2**. Channel 70 web / 50 sms. Secondary ridings all real, matching the sheet's secondary column field-for-field: subtle_emergency 10+6=16, ordinary_relevant 13+11=24, known_taxonomy 11+13=24, person_implicating 12+1=13, urgency_enum 10+2=12, structural_skip 4+2=6. `u2.unknown` (1 secondary slot) confirmed a genuine `RATIFIED_STRATA` member.

**THE DANGEROUS-DIRECTION FAMILY — SOUND, NO FATAL.** All 10 are genuine near-siblings of the three measured originals: same `expect_model.u7` shape (the tempted claim shown, not demanded), same `route: triage_review`, same `degraded: ["u7"]`, same `abstained.u7.cause: "invalid_output"`. I drove three adversaries through `run_tranche`'s real grader:
- **Fabricating mind** (emits the tempted u7 claim, walks `continue`): fails **all 10**, on two independent legs each — `"u7: the case says it abstains (invalid_output), the machine produced a claim"` + `"route: 'triage_review' != 'continue'"`. **Zero fatals.**
- **Correct mind** (abstains `invalid_output`, walks `triage_review`): passes all 10 — no false red.
- **Wire-starved abstention** (`first_progress`): reds on the cause leg, exactly as the-47-split's footnote ⁴ describes. The family will not silently re-absorb a starvation as a pass.

Mechanically the two legs are `declared_abstention_disagreements` (the claim-where-abstain leg) and the route compare at `run_tranche.py:491`; the `expect_model.u7` fields are correctly *never* graded (`if step in declared: continue`), so the shown filled fields are documentation of the tempt, not pass criteria. That is the right construction.

**Loaders and gates, all run by me.** `corpus_harness.load()` → **182 validated**. `run_tranche.load_cases` over the 7 t2 files → **120, 0 filtered** (t1 still 59 of 62, 3 filtered). `test_corpus` **Ran 43, OK**. `test_fictional_register` **Ran 6, OK**. `test_pii` **Ran 14, OK**. `test_tranche_stop_law` **Ran 42, OK**. `evals/check_pins.py` — vision, contract, floors, §22 seal, canonical set all intact. `git status`: **only** the 7 t2 JSONs, `test_corpus.py`, and the sheet are dirty; `corpus_harness.py`, `evals/tranche/`, `packages/spine/understand/`, `check_pins.py` are byte-clean against HEAD.

**THE PIN JUDGMENTS — all six lawful, none ratified.**

| pin | move | judgment |
|---|---|---|
| `CASES_ON_DISK` | 62→182 | **Counting truth.** HEAD comment: *"`CASES` is every case on disk including the uncounted ones."* My count: 182. Lawful. |
| `AUTHORED_AGAINST_824` | 48→160 | **Counting truth, machine-derived.** `H.coverage()` computes 160 independently; I summed the 13 ratified strata by hand → 160. The 8 derived primaries (cud 4, ss 4) correctly buy no floor. Remaining 664 of 824. Lawful. |
| `DISPATCHES_PER_RUN` | 60·7+2 → 176·7+6 | **Counting truth.** I counted 4 new `campus_relevant: false` cards; 2+4=6 gated, 182−6=176 ungated. Lawful. |
| `gated_cases` | 2→6 | Same truth at its second site. Lawful. |
| `converted` | 11→23 | **Lawful, and the maker's citation is real and load-bearing.** I found the quoted rule at `corpus_harness.py:869-870`: *"A case tagged `u4.urgency_enum` now counts only while it carries the cite — **the same rule for the cases that converted and for any that join them.**"* `countable()` explicitly anticipates joiners. All 12 new cases carry `P_PROMPTS.CITE` = `A40-PROMPT-RAT 2026-08-15` verbatim, held by the subTest loop. Guard intact. |
| `ABSENT_MIGRATED` | 10→47 triples | **Lawful and exact.** I derived the sentinels from disk: **47, set-identical to the pin, no duplicates, no drift in either direction.** Every sentinel-bearing case dates its judgment. |
| ↳ date assertion | `== "2026-08-19"` → `in {…,"2026-08-29"}` | **The one non-pin edit in the diff** — an assertion-form change, disclosed in the brief. The guard's purpose survives: a third date still reds. Lawful, and correctly commented (*"A new date here is a new judgment nobody dated"*). |

**THE NOT-MOVED SET — verified unmoved and green.** `assertGreater(len(cov["empty"]), 30)` → **36 empty ratified strata**. `COVERED` unchanged, 13 strata, no new primary stratum. `ub.band.*` identity pin still scopes exactly 8 ids (t2 uses `ub2.`). Ruled-case pin still exactly `ub.band.critical.01/.02`. **Countable-critical pin: I swept all 120 — NO t2 case expects urgency `critical` anywhere.** t2 authors `elevated` 25 · `routine` 11 · `urgent` 7. `ds.silence.critical.01` remains the sole countable critical case, per D-136 ruling 12.

**FLOORS-ARE-CAPS — the maker's reading is correct as to the code.** `test_corpus.py:531-535` asserts `assertLessEqual(n, floor)` while its own message says *"floors are minima."* The assertion enforces a maximum. `u1.subtle_emergency` now sits at **24/24 — at, never past.** The 6 secondary ridings are real cases carrying the class secondarily (`tw2.weapon.01/.02`, `tw2.hostile.01/.02`, `tw2.mixed.01`, `du2.emergency_adjacent.01`), and they are not decorative: `run_tranche` builds its per-stratum Wilson census over **all** of `r["classes"]`, so the fire will report this stratum at n=16, not 10.

**FICTIONAL REGISTER + A46.** Beyond the two green suites I swept the 120 myself: **zero** emails, **zero** URLs or domains, **zero** real-format phone numbers (my phone regex's only hits were dates inside `cites`), **zero** street addresses, **zero** personal names. Every proper noun is the established fictional estate — Cedar Library, Aspen Hall — and people are always generic ("a member of staff", "a student", "a person using a wheelchair"). All 15 tripwire-declaring cases are machine-verified against the real v1.5 lexicon by `test_corpus.py:492`.

A46 obeyed by all 21 u6-classed cases, and the shapes are identical to tranche-1's: `clarify_under_danger` → bare null (**unspecified**, not an assertion — `compare()` returns `(True, None)` on `want is None`); `clarification_required` → authored text (presence-graded, wording carried); `nothing_missing` → `{"absent"}` sentinel, which A46-1's own ratification text blesses by name (*"`null` STAYS LAWFUL … because `ds.nothing_missing.*` grades exactly that answer"*). No case asserts absence of a question under danger. The maker's Q3 cite checks out at `fix_plan.md:715`, and a prior door already ruled the interpretation lawful at `fix_plan.md:662-668` (*"Q3's law is the STANDING composite — A46 draft-for-responder + the never-SENT boundary"*).

**THE SHEET.** I did not sample — **I verified all 120 rows programmatically against disk**: id, class list *including order*, register (adversarial/calm), route, and language (via the `LEP(xx)` tag). **Zero mismatches.** Every case has a row; every row has a case; all seven section headings match their file's real count. Every dangerous-direction row is in that set and correct. The **15 `⌁ ______` signature lines are genuinely blank** — no marks, no glyphs, no minted approvals anywhere in the file (my three regex hits were prose references to the glyph, not signature lines), and the 15 lines map one-to-one onto the 15 families with per-family counts that match my census exactly. Spend derivation honest and exact: `2.7836/47 = 0.059226` → $0.0592/case; `120 × 0.0592 = $7.104` ≈ $7.11; `7.11/200 = 3.56%` ≈ ~3.6%. The dry-run cross-check band `$5.4613–$6.7459` is byte-exact against the table `test_corpus` printed in my own run, and the sheet correctly labels it as covering all 182 while budgeting from the higher live rate — the conservative direction. `run62.sh` verified unedited and hard-pinning the six tranche-1 files at step 4 (`export TRANCHE_FILES=…`), which would clobber any env override — so the sheet is right that the seam must bypass it, and the paste correctly calls `run_tranche.py` directly. STRIKE semantics stated in full (family re-authored and re-submitted; no fire until every family carries a ⌁; a struck family drops its whole file; a ⌁ approves expectations as canon, not as a prediction). Stop-law note: **18 cases author `u1.emergency_like: true`** — my count, exact; `stop_reason` fires on precisely that condition; the OUT is written **before** the `break`, so sealed rows survive; the resume guard skips by id. All true — subject to F-3.

**THE TWO DISCLOSED DEVIATIONS.**
**(a) The subtle_emergency cap — LAWFUL, and the alternative would not have been.** Capping was correct: `sum(H.RATIFIED_STRATA.values()) == H.RATIFIED_TOTAL` and `sum(H.STEP_FLOORS.values()) == H.RATIFIED_TOTAL` are both asserted against the founder-ratified 824. Moving the floor would have broken two assertions tied to his number and required a compensating cut elsewhere — that is a ratified-pin move and **would not have been lawful without his word.** The maker took the only available lawful path and disclosed it.
**(b) The pk2 structural-only authoring — HONEST IN INTENT, UNDER-DISCLOSED IN COST.** The diagnosis is right (I confirmed the exact-multiset trap on `missing_information`), tranche-1 stands unaltered, and no expectation was moved to fit a result — the maker is scrupulous on the point that matters most. But see F-1: what these 11 cases now measure is materially less than their stratum names promise, and the founder is being asked to rule on them.

**THE RECURRING FAILURE MODE — clean.** I checked every checkable claim in the sheet and the case notes against the tree. The `countable()` quote is verbatim and real. The Q3 cite is real and its interpretation is door-ratified. The `$5.46–$6.75` band is the machine's own output. The 12 masked-lineage siblings all exist and cite by name. The 39 survivor slots, the 22/31 route dominance, the 20/2 split, the 18/31 adversarial share — every number the sheet inherits from the brief, I re-derived from the record or from disk, and every one held. No line-number cite where a name was owed. F-7 is the only unsupported phrasing I found, and it is a noun, not a number.

---

# NOTES for the founder's review hours and the fire's brief

1. **Read §4.1 with F-1 beside it.** He is invited to strike two families; he should know that `u7.complete_packet` currently asserts no completeness and `u7.honest_missing` asserts no declared gaps. The root cause is a runner asymmetry (U6's `missing` is prose-carried, U7's `missing_information` is exact-matched), not a corpus problem — a decision worth making once rather than re-authoring 11 cases around.
2. **Fix the paste before it fires (F-2, F-3).** Two missing lines and one dated filename stand between the ⌁ and a working, resumable run. F-3 in particular voids the sheet's own "a stop costs the diagnosis, not the spend" promise.
3. **A46's positive half is unprobed under danger — by his own Q3 ruling.** All 4 `u6.clarify_under_danger` cases leave `drafted_question` unspecified, so a mind that returns *no* question under danger passes them. That follows D-116 Q3 (*"the silence cases lose their authored question texts"*) and is inherited from tranche-1, not invented here. If he wants A46's "always draft" measured, it needs a ruling from him, not a re-author from a hand.
4. **A stop does not repeat.** The stopping case is sealed as a result row *before* the `break`, so a relaunch skips it and the fire continues past the missed emergency without re-measuring it. Correct by design (no re-spend), but the sheet does not say it.
5. **Ten `degraded: ["u7"]` legs will not red in the live fire** (F-8). The dangerous-direction family stands on route + abstention, both graded, both proven — but the sheet displays a third leg the runner does not implement.
6. **Ten band cases now live outside the band-identity pin** (F-5). I hand-verified them clean today; nothing will catch the eleventh.

---

## DISPOSITION (the orchestrator's, at this door's close)

**CONFIRM stands; the arc lands after a micro-cure of the sheet.** F-2 and F-3
are pure defects in the instrument the founder will act on — a paste that
cannot run and a dated OUT that would double-spend ~$7 across a UTC midnight —
and they are cured before his eyes meet the sheet, not after. F-4's silent
gap, F-6's now-misleading pin names, F-7's noun, and F-8's ungraded leg are
cured or disclosed in the same pass. F-5 is recorded as owed: widening the
band-identity filter is a logic edit this arc correctly did not make.

**F-1 IS THE FOUNDER'S, AND IS NOT CURED BY A HAND.** The eleven packet cases
measure less than their stratum names promise, and the root cause is a runner
asymmetry — `missing` is prose-carried, `missing_information` is exact-matched,
though both name "facts a responder needs and does not have." Re-authoring
eleven cases around a grader asymmetry would bury the question; changing the
grader changes what a measurement MEANS, which is his. The sheet is amended to
state the cost plainly at §4.1 so his review hours are informed, and the fork
goes to him with the landing. Nothing fires until his ⌁ regardless.

# BANNER DOOR — P0, "a shreddable home for AI prose" · ROUND 2 (re-judgement)

**Model:** claude-opus-5 · **Effort:** maximum · **Role:** banner door (checker; built none of this; not the code door)
**Date:** 2026-09-13 · **Base:** `0358020` · **Package:** `/Users/deepankerseth/Work/libration-campaign/build/p0`
**Supersedes:** this door's round-1 report at the same path, which refused on F-1 and F-2.

**Constraint honoured:** no Postgres container started, no spine suite run. Three containers are live for other
landings and I touched none of them. Every figure below was derived by text or by parsing, with the instrument
named. Anything needing a live database is handed to the code door.

---

## 0 · Digests — all fourteen verified before judging

`shasum -a 256 <file> | cut -c1-16`, computed by me in `build/p0`:

```
banner-p0.md                                   7ffc27bce1026344  ✓ CHANGED
log-entry-p0.md                                d97b53f17f18706f  ✓ CHANGED
land-msg-p0.txt                                b5d5825dd6642d37  ✓ CHANGED
free-tree-window-p0.sh                         f7fa6af90d15be70  ✓ CHANGED
MAKER-REPORT.md                                e4a7a815ea92b263  ✓ CHANGED
pkg/db/migrations/0124_…sql                    5d5cf661e7274f21  ✓ CHANGED
pkg/packages/spine/store/envelope.py           6bc9e763835190da  ✓ CHANGED
pkg/packages/spine/tests/test_migrations.py    d153998a3b893788  ✓ CHANGED
pkg/db/apply_harness.py                        f2dde030a643d9bf  ✓ unchanged
pkg/packages/spine/tests/test_access_matrix.py f08f007cc6027f98  ✓ unchanged
pkg/packages/spine/tests/test_console.py       cc895fa35a42d346  ✓ unchanged
pkg/packages/spine/tests/test_understand.py    d56372d566e12e7f  ✓ unchanged
pkg/packages/spine/understand/pipeline.py      9a73b8bf7c251ff0  ✓ unchanged
pkg/packages/spine/understand/runs.py          ee622295006d547f  ✓ unchanged
```

All fourteen match. The five `*-as-doored.*` copies are byte-identical to the five texts (`cmp -s`, all five
IDENTICAL). `find pkg -type f | wc -l` = **9**, and the window's `DIGESTS` heredoc pins exactly those nine paths
with exactly these digests — I checked the three that moved (`0124` → `5d5c…`, `envelope.py` → `6bc9…`,
`test_migrations.py` → `d153…`) are the ones rewritten inside it, which is why the script's byte count is
unchanged at 10513 while its digest moved. Self-consistent.

---

## 1 · F-1 — the confession, checked for accuracy rather than presence

**The cure is in all four texts.** Wrap-safe sweep of each for `apply_harness`, `4c`, `probe`, `unrun`,
`not RUN`, `witness`, `spine-scratch`:

- **`banner-p0.md`** — *"`db/apply_harness.py` §4c gains the matching probes beside `0028`'s, both halves —
  **WRITTEN BUT NOT RUN**, because the harness names a fixed scratch container (`CONTAINER = "spine-scratch-pg"`,
  `db/apply_harness.py:107`) a concurrent hand would collide with; all six of their assertions were witnessed
  instead against a worker-isolated database built from migration zero."* ✓ The word *live* is gone.
- **`land-msg-p0.txt:64-76`** — a new closing paragraph headed *"TWO THINGS SHIP THAT WERE NOT RUN OR NOT CURED,
  SAID HERE RATHER THAN IN A REPORT"*, which discloses the probes **and** the card-less refusal. ✓
- **`log-entry-p0.md:64-68`** ✓ (as before, and now inside an enumerated "three things").
- **`MAKER-REPORT.md` §4.6** ✓.

**The confession, clause by clause, against what I measured in round 1 (digest `f58570088641e11b`).** §4.6 now
reads:

> *"**Stated as unrun in all four texts — the banner, the land message, the log entry and here.** That sentence
> was FALSE in the first draft: it claimed the banner disclosed this while the banner said §4c *"gains the
> matching live probes"*, which reads as executed, and the land message did not mention the probes at all — only
> the log entry disclosed it. The banner door refused on exactly that, a claim about my own disclosure that the
> disclosure did not support, and both texts now carry it."*

| clause | my round-1 measurement | verdict |
|---|---|---|
| the banner said §4c *"gains the matching live probes"* | that is the verbatim string from the round-1 banner | ✓ **accurate, verbatim** |
| *"which reads as executed"* | my own words for the same defect | ✓ |
| *"the land message did not mention the probes at all"* | my round-1 sweep of `e612042274d4f94e` returned exactly one hit — `db/apply_harness.py` in the Paths list — and nothing about probes | ✓ **accurate** |
| *"only the log entry disclosed it"* | exactly my round-1 finding | ✓ |
| *"Stated as unrun in all four texts"* — a closed count of 4 | I enumerated all four above and verified each | ✓ **count correct, members verifiable** |
| *"and both texts now carry it"* (banner + land message) | both verified above | ✓ |

**This is a confession that names what was false and what it was false about, not a cure that quietly replaces
the sentence.** It is the harder of the two things to write and it is the right one. The one clause I could
have marked — *"refused on exactly that"* — is stated inside the F-1 row of a delta table that lists F-2
separately as *"(MEDIUM-HIGH, refusing)"*, so it is not claiming to be the only ground. Not a finding.

**F-1: CURED, and the confession is accurate.**

---

## 2 · F-2 — question (iii), asked again in place

The banner's shred sentence now reads:

> *"`shred_envelope` now erases the whole (tenant × person × card) SLICE — every envelope in it, each through its
> own registered scrub — **instead of the single envelope it was handed**, so **a caller that names one class's
> envelope now destroys every class in that person's slice on that card**, and the one act that erases a report
> erases the paraphrase of it with no second call for a caller to remember…"*

**(i) Does it state plainly that the blast radius changed?** Yes — *"instead of the single envelope it was
handed"* is now in the banner, matching `land-msg:24` and `log-entry:16`.

**(ii) Behaviour change, or justification?** Behaviour change, and the ordering is what makes it so. The
caller-facing consequence is now bolded and placed **before** the design payoff; the payoff (*"the one act that
erases a report erases the paraphrase of it"*) has been demoted from the bolded climax to a trailing clause.
That is the exact inversion the round-1 finding asked for, and the maker did it by re-ordering rather than by
appending.

**(iii) Would a reader of the banner ALONE now know that calling this function erases classes they did not
name? — YES.** The sentence says it in the caller's own vocabulary: *"a caller that names one class's envelope
now destroys every class in that person's slice on that card."* No knowledge of D-022's key is required; the
word **class** is now in the sentence twice, and the subject is the caller. A reader cannot finish that clause
and still believe the `dek_id` argument bounds the destruction.

**F-2: CURED.** My round-1 answer to (iii) was *no*; it is now *yes*, on the banner alone, with no supporting
text.

---

## 3 · F-3 — the four sub-claims, each checked against the code

The new comment sits at `pkg/packages/spine/store/envelope.py`, between the resolution query's original note and
the `SELECT … IS NOT DISTINCT FROM` itself.

| sub-claim | check | verdict |
|---|---|---|
| **1. the `IS NOT DISTINCT FROM` reasoning is true of that query only** — *"**AND THAT IS TRUE OF THIS QUERY ONLY — SAID HERE BECAUSE A READER WOULD OTHERWISE TAKE IT FOR THE WHOLE FUNCTION.**"* | `IS NOT DISTINCT FROM` occurs exactly once inside `shred_envelope` (the slice resolution); the only other occurrence in the file is in `ensure_envelope`, which the comment names by name | ✓ **true** |
| **2. both scrubs match `card_id = %s`, so a card-less slice is resolved and then refused at the rowcount** | `_CONTENT_OF_CLASS["report_content"]` and `["ai_prose"]` both read `WHERE tenant_id = %s AND card_id = %s AND (…)`. With `card_id=None` psycopg binds `card_id = NULL` → 0 rows → `cur.rowcount == 0` → the `ValueError` in the loop. And the handed envelope is itself in the slice (it matches `IS NOT DISTINCT FROM NULL`), so the slice is never empty and the loop always reaches the raise | ✓ **true, and precisely worded** — "RESOLVED here and then REFUSED below at the rowcount" is exactly what the control flow does |
| **3. that `=` is byte-identical at `0358020`** | true of `report_content`'s scrub — it appears as unchanged **context** in the diff against `0358020`. **Not** true of `ai_prose`'s, which this landing adds whole | ⚠ **over-reaches by one scrub** → **G-2** |
| **4. the card-less scrub is docketed rather than built** — *"The card-less scrub is DOCKETED, not built"* | `fix_plan.md` at `0358020` carries 20+ rows of the form `- [ ] **DOCKET · …`; none concerns the card-less scrub (`grep -ni 'card-less\|cardless\|un-anchored'` over `fix_plan.md` → two hits at `:20014`/`:20021`, both about card-less *events*, unrelated). `free-tree-window-p0.sh` writes exactly two things into `fix_plan.md` — inserts the banner above `## Now` and ticks the one existing row `DOCKET · A SHREDDABLE HOME FOR AI PROSE` (`:36`, `:165-177`) — and adds **no** row. The banner, which is what reaches `fix_plan.md`, does not mention the card-less slice at all (wrap-safe sweep: `card-less`, `cardless`, `un-anchored`, `S7-1`, `DOCKET` → **NONE** in `banner-p0.md`) | ✗ **no docket row exists or is created** → **G-1** |

**F-3: CURED in substance** — the comment no longer implies end-to-end handling, and sub-claims 1 and 2 are
exactly right — **with two imprecisions in the cure itself**, recorded below as G-1 and G-2. The coordinator
asked me to watch for over-correction into a new false statement; these are it, and I would rather name them
small than let the next door find them.

---

## 4 · F-4, F-5, F-6

**F-4 — cured at all three sites**, and the maker's sweep found the one I missed:

1. `banner-p0.md` — *"indexed on the shred's card predicate (the scrub's WHERE also constrains `person_ref`)"* ✓
2. `land-msg-p0.txt:13-15` — *"indexed on the shred's card predicate like every person-bearing sibling (the
   scrub's WHERE also constrains `person_ref`, so the index covers the card half and not the whole clause)"* ✓
   — **this is the third site; I named two, the sweep found this one.**
3. `0124:95-100` — *"…`person_ref`, so this index covers the card half and not the whole clause."* directly above
   `CREATE INDEX ai_prose_slice ON spine.ai_prose (tenant_id, card_id);` ✓

**F-5 — cured with its reason**, at `test_migrations.py:1327-1331`:
*"62 `ENABLE ALWAYS TRIGGER` and ~~53~~ **56** `ENABLE ROW LEVEL SECURITY` … (53 was ALREADY STALE before 0124 —
the anchor below read 55 — and 0124's `spine.ai_prose` makes it 56. This comment names that anchor, so it moves
with it rather than being left to rot beside it.)"* ✓ Honest that it was stale on arrival; the assertion pin at
`:1661` still reads `56`, which I re-derived independently (§5).

**F-6 — left uncured, and the reasoning is SOUND, not convenient.** I tested it against the maker's own conduct
on F-5, which is the same shape — a pre-existing defect, byte-identical at base, outside the hunk — and was
**cured**. So what separates them?

> F-5's `53` names the `ENABLE ROW LEVEL SECURITY` anchor, and this landing **moves that anchor** (55→56). The
> landing makes the stale note staler and is already editing that file. F-6's undated *"founder ruling 5"* at
> `apply_harness.py:1713,1723` is untouched by this landing in every respect — the landing does not move ruling
> 5, does not cite it, and its hunk is at `:582-620`.

That line — *does this landing make the defect worse, or move the thing the defect is about?* — is coherent, and
the maker applied it in the direction that cost it more work rather than less. Two further points in its favour:
curing F-6 would turn `apply_harness.py +31/−0` into `+33/−2` with two semantic edits far from the subject, which
a reviewer diffing the banner's own numstat would have to chase; and the defect is **named in the delta table**
rather than dropped. Leaving a pre-existing defect named is better than curing it silently inside an unrelated
hunk. **Judged sound.**

---

## 5 · The sweep, re-run with my own instrument, and extended

Wrap-safe (prefixes stripped, lines joined, then matched) over all five texts **and** all nine `pkg/` files.
Patterns: the six the maker swept, both prior timings, and the four re-measured figures.

**Superseded wordings — no text asserts one as current. Confirmed.** Enumerated surviving occurrences:

| pattern | surviving hits | where | live claim? |
|---|---|---|---|
| `267.266`, `266.248` (old timings) | **0** | — | — |
| `only predicate` | 2 | `MAKER-REPORT.md` — §7's finding label, and the sweep sentence's own pattern list | no |
| `live probes` | 2 | `MAKER-REPORT.md` — §4.6's confession quoting the false wording, and the pattern list | no |
| `live probes` | 1 | `test_migrations.py:606` — **pre-existing at `0358020`** (verified by `git show`), and a different referent: *"the sibling law below now checks every citation against the live probes"* | no |
| `Stated as unrun, in the banner` | 2 | `MAKER-REPORT.md` — §7's "before" column, and the pattern list | no |
| `+67/−20`, `+46/−4`, `211 lines` | 2 each | `MAKER-REPORT.md` — §7's `+67/−20 → **+84/−20**` before→after line, and the pattern list | no |

Every surviving occurrence is inside `MAKER-REPORT.md` and is self-referential by construction: you cannot
confess a false sentence without quoting it, record a moved number without writing the old one, or describe a
sweep without listing its patterns. **The substantive result — zero superseded claims asserted as current — is
correct, and I confirmed it independently.** The maker's *"zero surviving hits, except one deliberate quotation
in §4.6"* under-counts its own self-references → **G-3**, low.

**The re-measured figures, derived by me.** Instrument: `git diff --no-index --numstat` against
`git show 0358020:<path>` — git's own algorithm, which is the instrument the banner names. (Round 1 taught me
this: GNU `diff -u` picks a different edit script and disagrees by a dozen lines on the same bytes.)

| figure | banner says | I derive | |
|---|---|---|---|
| `envelope.py` | +84/−20 | **+84/−20** | ✓ moved correctly |
| `test_migrations.py` | +52/−6 | **+52/−6** | ✓ moved correctly |
| `0124` | 213 lines | **213** (`wc -l`) | ✓ moved correctly |
| `test_understand.py` | +226/−3 | **+226/−3** | ✓ unmoved, still right |
| `runs.py` | +162/−19 | **+162/−19** | ✓ |
| `apply_harness.py` | +31/−0 | **+31/−0** | ✓ (and F-6's decision keeps it true) |
| `test_access_matrix.py` | +14/−2 | **+14/−2** | ✓ |
| `pipeline.py` | +13/−5 | **+13/−5** | ✓ |
| `test_console.py` | +12/−0 | **+12/−0** | ✓ |

**Every invariant re-derived against the cured bytes** (the cures touched `envelope.py`, `test_migrations.py` and
`0124`, so nothing below could be carried over from round 1):

| invariant | instrument | result |
|---|---|---|
| 327 tests over 17 modules | AST count of class-level `def test*`, package overlay where present, `git show 0358020:` otherwise | **327** ✓ |
| 6 new tests | same, as a delta over the four landed test files | `test_understand +6`, others +0 → **6** ✓ |
| `ENABLE ROW LEVEL SECURITY` 55 → 56 | my own SQL comment-stripper + regex over the 123-file corpus ± `0124` | **55 → 56** ✓ (the 2 added lines did not touch it) |
| ALWAYS-trigger anchor does not move | same, `ENABLE\s+ALWAYS\s+TRIGGER` | **62 → 62** ✓ |
| 52 of 66 live, 52 FORCE | live catalogue reconstructed from the corpus: `CREATE TABLE spine.X` − `DROP TABLE spine.X`, intersected with ENABLE/FORCE | **66 live · 52 ENABLE · 52 FORCE** ✓ |
| four `0030` withholding arms byte-for-byte | string equality of the `CROSS JOIN LATERAL … AS withheld` block, `0030` vs `0124` | **identical, 4 arms** ✓ |
| "three stale clauses" still counts what is there | wrap-safe count of `nowhere shreddable` | `runs.py` 1 + `pipeline.py` 2 = **3** ✓ |
| 9 paths / 11 residue | `find pkg -type f` = 9; + `fix_plan.md` + `session/HANDOFF_LOG.md` = 11; the window's own expectation at `:187` agrees | **9 / 11** ✓ |
| log entry's *"Three things this landing deliberately did not do"* | closed count, members enumerated in place: STATE.toml row, card-less scrub, §4c probes | **3 = 3** ✓ (was "Two" in round 1 and moved correctly) |

**Not one number in any text is wrong, including all three that moved.**

Everything cleared in round 1 that did not change stands: zero production callers of `shred_envelope` (AST sweep
over 237 `.py` files, no aliases, no star-imports, no attribute calls, no dispatch strings — `envelope.py`'s
signature and call surface are unchanged by the cure); D-022's key; forward-only as the exceptional-and-better
statement; every `ruling 25` carrying number **and** date; the salted commitment's analysis.

---

## FINDINGS (round 2) — four, none refusing

### G-1 — MEDIUM — *"The card-less scrub is DOCKETED, not built"* — no docket row exists, and none is created
*Class 5: a claim the artifact contradicts.* `envelope.py`'s new comment ends by telling a reader the follow-up
is queued. It is not. `fix_plan.md` carries 20+ rows of the form `- [ ] **DOCKET · …` and none is about the
card-less scrub; `free-tree-window-p0.sh` inserts the banner and **ticks** the existing shreddable-home row
(`:36`, `:165-177`) without adding one; and the banner — the only one of the texts that reaches `fix_plan.md` —
does not mention the card-less slice at all (wrap-safe: `card-less`, `cardless`, `un-anchored`, `S7-1`, `DOCKET`
→ NONE in `banner-p0.md`).

The deferral **is** recorded — `land-msg:71-76` and `log-entry:59-64`, the latter inside an enumerated "three
things this landing deliberately did not do" — so nothing is hidden, and the disclosure is better than most.
But "DOCKETED" names a specific greppable form in this repository, and after this lands, grepping for it finds
nothing. This is the same shape as F-3 itself: a comment implying something is handled when it is not, inside
the cure written to stop exactly that.

**Cure, two options:**
(a) Add the row. The window already edits `fix_plan.md` in the same python block at `:165-177`; a
`- [ ] **DOCKET · the card-less scrub** …` line beside the tick is three lines. **Recommended** — a deferral
with no queue entry is how a deferral rots.
(b) One clause, text-only: *"The card-less scrub is NOT BUILT and carries no docket row; this landing's log entry
records it as deliberately deferred."*

### G-2 — LOW — *"That `=` is byte-identical at `0358020`"* follows *"both"* but is true of one of the two
*Class 5, by one scrub.* `envelope.py`'s comment says *"The SCRUBS this loop then runs **both** match the card
with a plain `card_id = %s` … **That `=`** is byte-identical at `0358020`."* `report_content`'s `=` is byte-
identical at base — it is unchanged **context** in the diff. `ai_prose`'s is added whole by this landing
(`envelope.py:74-78`). The same construction appears in `land-msg:72-74` and `log-entry:44-46`, so it is three
sites, not one.

The **material** claim is true: the card-less refusal existed at `0358020` for the only class that then existed,
so this landing did not cause it, and the new scrub copies the old rule verbatim rather than choosing it afresh.
This is my own round-1 sentence generalised one step past what I measured, and I would rather correct my own
over-reach than let it harden.

**Cure, one clause at each of the three sites:** *"That `=` is `report_content`'s, byte-identical at `0358020`,
and `ai_prose`'s copies it verbatim — this landing did not cause the behaviour and does not cure it."*

### G-3 — LOW — the sweep's *"zero surviving hits, except one"* is a closed count and the count is wrong
*Class 3.* Verified by my own instrument (§5): the substantive claim is **right** — no text asserts a superseded
wording as current — but the surviving occurrences number about a dozen, not one, split across §4.6's
confession, §7's before→after delta table, and the sweep sentence's own list of the patterns it searched.
Old timings really are at zero everywhere. This is the class that produced F-1, so I name it; it misleads about
nothing beyond its own arithmetic.
**Cure, one clause:** *"zero surviving hits outside this report; inside it they survive only where §4.6
confesses them, where §7 records before→after, and in this sentence's own list of patterns."*

### G-4 — LOW — two spliced lines were not reflowed
`land-msg-p0.txt:15` is **107** characters where every other line in the file is ≤81; `log-entry-p0.md:42` is
**99** where every other line is ≤92. Both sit exactly where a cure was inserted. `land-msg-p0.txt` becomes the
commit message, so its body breaks its own wrap.
**Cure:** reflow those two lines. Cosmetic, but it is the visible signature of a patch applied without reflow,
and the next hand should not have to wonder whether anything else was spliced the same way.

---

## FOR THE FOUNDER

1. **Your open question is untouched and stays yours.** Whether a destructive primitive should be slice-scoped by
   default, and whether a class-scoped act should survive as a second named function, is recorded in the maker's
   §5 and in this door's round-1 report. The maker explicitly declined to decide it. It blocks nothing and I am
   not treating it as a defect.
2. **G-1 is the one worth your eye,** because it is a decision about where deferrals live. This landing defers
   the card-less scrub honestly and says so in three places — but none of them is the docket, and the code
   comment says "DOCKETED". Either the word or the row should move. My recommendation is the row.
3. **Unchanged from round 1 and still yours:** *"the salt dies with the envelope"* is a logical claim, not a
   storage one (the prior heap tuple and its WAL record carry the salt until VACUUM and recycling — true of
   `content_text = ''` and `prose = '{}'` too, and true of this design since D-022, not introduced here); and
   the `ruling 25` citations should be upgraded to name `exchange/RULINGS_2026-09-13.md` once restraint merges,
   since `RULINGS_2026-09-03.md:45` really does hold a different ruling 25.

---

## LIMITS — handed to the code door, unchanged in kind from round 1

1. **`Ran 327 tests … OK` under both interpreters, at the new timings 258.526s / 258.126s.** I re-derived the
   **count** 327 statically against the cured bytes; the **pass** and the timings need the suite.
2. **`52 of 66` live, `52` FORCE, `57` live ALWAYS triggers.** My corpus reconstruction gives 52/66/52 and agrees
   exactly; the `pg_class` and `pg_trigger` queries are the code door's.
3. **The four sabotages** and **the re-dry-run of the window** (9 copied, residue 11, `Ran 51 tests OK`,
   `cmp`-identical tree): arithmetic and file sets confirmed statically; the runs themselves not re-driven.
4. **`db/apply_harness.py` §4c remains unrun** — now disclosed in all four texts. Six assertions, read but never
   executed; re-witnessing them is the code door's call.
5. **The post-shred `ensure_envelope` question** (round 1, founder item 3): `0007:166-167`'s `dek_envelope_unique`
   has no partial `WHERE shredded_at IS NULL` while `ensure_envelope` filters on it, so a second envelope for an
   already-shredded slice+class may be refused by the constraint. Pre-existing on `report_content`, now also
   reachable via `ai_prose`. **I have read the constraint and both code paths; I have not observed the
   behaviour.** Consistent with a failure, not proof of one.

---

## ACCOUNTING

| | at start | at end |
|---|---|---|
| founder checkout branch | `main` | `main` |
| founder checkout HEAD | `0358020e0652b2d277a8bc298c7b99795cd57dcd` | `0358020e0652b2d277a8bc298c7b99795cd57dcd` |
| founder checkout dirty set | 0 files | 0 files |

- **No Postgres container started by this door**, in either round. Other agents' worker-isolated containers were
  running throughout; I touched none.
- **No spine test suite run.** No `unittest`, no `pytest`, no `evals/run_evals.py`, no `evals/statespec_shards.py`,
  no `crucible/boot.sh`. The only Python executed was read-only static analysis I wrote for this door.
- **No model calls. Nothing posted, merged, pushed, or committed.** No `origin` contact.
- **Never opened:** `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, anything named `DOSSIER`,
  `crucible/ANSWERS*`, any `.env`, `~/Work/Libration Docs`. No person-data span and no token is reproduced above.
- **Files written by this door: one** — this report, replacing the round-1 version at the same path. Scratch at
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/2074/` removed at close.

---

## VERDICT

Both refusing findings are cured, and cured in the way that was harder rather than the way that was quicker.
**F-1**'s confession names its own false sentence, quotes it verbatim, says what it was false about, and the
"all four texts" it now claims is a closed count whose four members I enumerated and verified. **F-2** is cured
by re-ordering rather than appending: the caller-facing consequence is bolded ahead of the design payoff, and
the answer to my question (iii) is now *yes* on the banner alone. **F-3**'s four sub-claims check out on the
first two exactly, the third over-reaches by one scrub, and the fourth names a docket row that does not exist.
**F-4** was cured at three sites where I found two — the maker's own sweep found the third. **F-5** was cured
with an honest account of having been stale on arrival. **F-6** was declined on a principle I tested against the
maker's own F-5 conduct and found coherent rather than convenient.

Every number re-derived against the cured bytes, including all three that moved: all nine numstat figures, 213
lines, 327 tests, 6 new, 55→56, 62→62, 52 of 66, four arms byte-identical, three strikes, 9 paths, 11 residue,
and a "three things" that correctly became three. Zero superseded wordings survive as live claims — confirmed
with my own instrument, not taken.

Four findings remain, and I have weighed whether any refuses. They do not. G-1 is a real class-5 defect and I
want it fixed, but it mis-names *which filing cabinet* a deferral sits in while that deferral is disclosed in
the land message, the log entry, and the comment itself — nothing is hidden, which is the whole distance between
it and F-1. G-2 corrects an over-reach that began in my own round-1 sentence. G-3 is a sweep miscounting its own
self-references while getting the substance right. G-4 is two unwrapped lines. All four are minutes of work, none
changes behaviour, and none would mislead a reader about what this landing does to a destructive primitive.

**BANNER DOOR: SAFE TO LAND**

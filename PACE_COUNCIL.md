# THE PACE COUNCIL — the measured shape of our loop, and what I propose we do about it

*2026-08-11. Convened by the founder: "same soul, more throughput; talk first,
lock before anything changes." Nothing in this document changes anything. It is
the true shape, two operating models, a pilot, and my recommendations. Every
number below is computed from the campaign's own record — the git log, the
commit bodies' honest lines, the harness's per-agent telemetry — not estimated.
Sources: 531 commits forensically classified; the C1 arc's 27 agent runs with
exact durations and token counts; `evals/run_evals.py:144`;
`packages/spine/tests/db_util.py:10-11`.*

---

## I · THE MEASURED BOTTLENECK ANATOMY

**The campaign's true cadence.** Active era (07-29 → 08-11): **36.8 commits/day,
median 28.5 min between commits**. Pre-C1 five-day baseline (router/vocabulary/
Q-25 era): **38.4/day, median gap 29.9 min**, flat across build/cure/docs. The
C1 arc (30.03 h): **13.6/day, median gap 101.6 min — a 3.4× slowdown**, landing
*equally* on builds and cures. That equal landing is the signature of a fixed
per-commit cost, not of harder code.

**Where the 30.03 hours of the C1 arc actually went:**

| Sink | Measured | Share |
|---|---|---|
| The refuse→cure loop (11 cycles: door → diagnosis → cure → gate → write-up) | **26.2 h** | **87.2%** |
| — of which, door agent runs (14 doors, serial) | 6.9 h | 23% |
| — of which, builder/cure agent runs (9 runs + 4 my-hand cures) | 6.3 h | 21% |
| — of which, my chained gates (12 double-runs × ~37 min) | 7.3 h | 24% |
| — — **of which THE CAP TAX** (the 900 s capped run that timed out RED
    every single time and produced no signal) | **3.5 h** | **11.7%** |
| Incidents (a reaped waiter killed a live suite; one agent stream stall) | 1.2 h | 4% |
| Residual idle (serial hand-offs, tick granularity) | ~3–4 h | ~12% |
| Everything that was not responding to a refusal | 3.8 h | 12.8% |

**The loop was almost purely serial.** At nearly no point did two agents run at
once. Doors never overlapped builds; gates never overlapped doors; the next
piece never started while the last piece's door sat in judgment.

**Door economics.** 14 doors ran (the ledger's "twelve" undercounts by two —
corrected in this document's commit): 11 REFUSE, 3 ADMIT — a 78.6% refusal
rate, and *every refusal caught something real*, from a zero-concurrency
audience-swap down to a frequency claim that was 13% true. Median
refuse→cure→re-door cycle: **127 min** (proxy: inter-commit gap; it bundles
door + diagnosis + cure + gate + write-up).

**Token cost of the arc as run:** ≈ **4.7M subagent tokens** (doors 2.6M,
builders/cures 2.1M) across ≈ 12.8 h of serial agent wall-clock.

**Waiting on you:** zero inside the arc. But across the campaign, the three
longest quiet stretches (120.7 h, 70.7 h, 40.5 h) were all founder-ruling
waits, and one ruled edit — the 1800 s cap — has been unlanded since 08-08 and
taxed every commit since.

### The bottlenecks, ranked by measured cost — and the biggest levers are not agents

1. **The cap tax — a one-line edit on your desk.** `evals/run_evals.py:144`
   still says `timeout=900` against a suite measured at 953–1218 s. Across the
   capped era: **7.25 h of pure waste (47.8% of all double-verification
   time)**, plus it forces the entire honest-line protocol (the oracle's own
   RESULT has been unreadable-RED for three days). The suite grows at only
   1.76 s/test — the cap is not bounding growth; it is charging rent.
   *Your 30 seconds recovers ~10–12% of all arc wall-clock and makes the ONE
   gate readable again.*
2. **Suite sharding — a 15× ceiling behind two hardcoded lines.** Every test
   module already gets a pristine DB (64 serial docker rebuilds per run — the
   fixture cost is roughly half the suite's clock); modules are *semantically
   shardable today*. The only blocker is `db_util.py:10-11`: one container
   name, one port. Deriving both from a worker index and running modules
   across 6–8 processes bottoms the gate out near **2–4 min** (largest
   indivisible shard: `test_pipeline.py`, 6.5%). *An ordinary doored arc I can
   build under current law; saves ~25–30 min per commit cycle, forever.*
3. **Serial hand-offs — pipelining the door against the gate.** Door (~35 min)
   and my gate (~37 min) run one-after-another today; the door judges source,
   the gate judges the suite — they are independent verifications of the same
   tree. Overlapping them (door judges the builder-verified tree; the sha is
   re-attested at commit) saves **~30 min × ~12 cycles ≈ 5–6 h/arc**.
4. **Only then: agent topology** — door panels and bounded parallel
   authorship, which need your ruling because they touch the law. §II–§IV.

With levers 1–3 alone — no topology change, no amendment — the C1 arc's
median cycle drops from ~127 min to roughly **~60–70 min**, and the arc from
~30 h to **~15–17 h**, at zero additional token cost and zero governance risk.

---

## II · THE TWO PARALLELS, HELD TOGETHER

**From agentic engineering practice.** The consistent findings — ours and the
field's: parallelism pays where workers share *no mutable state* — independent
verification lenses, research sweeps, file-disjoint arcs. It burns where
intent must stay unified — shared files, one evolving spec, merge seams. Wide
swarms are dominated by a few deep-context minds on construction work; width
wins only on embarrassingly-parallel discovery. **Your instinct matches our
own record:** the campaign's best artifacts (the measurement passes, the
builder reports) came from single deep agents with maximal context; the
campaign's worst moments came not from too-few agents but from *divided or
drifted intent* — my false Q-20 briefing, my Q-38 mis-attribution, my
mis-pasted witness. More parallel authors multiply exactly that failure class.
And the one shared-file stress test we have is decisive: `confession.py`
absorbed eight sequential cures in one arc — two hands in that file would have
been carnage.

**Where I challenge the instinct, with the cost curve attached.** Verification
is different in kind. The C1 door sequence caught a *different defect class
each round* — mechanical, then record, then attribution, then re-entrancy,
then connection-mode, then frequency-honesty. Those lenses did not depend on
each other; they were serialized only by our topology. A **panel of 2–3
independent door lenses run concurrently** (distinct charters: machinery /
record-and-citations / concurrency-and-modes) attacks in one round what we
paid three rounds to find. Cost: ~2–3× door tokens per round (~400–700k);
compression: 14 doors → an estimated 8–10 panel-rounds, because cure-introduced
defects still need their own re-door — panels compress discovery, not the
cure ping-pong. Net token change ≈ +10–25% per arc for hours saved and — this
is the point — **a plausibly *higher* catch rate**, since lens diversity is
exactly what caught the classes we missed serially. Skeptics don't conflict;
they don't even have to agree.

**From the constitution (§21).** The law says: Fable-class is the one
accountable mind; other tiers do zero-ambiguity mechanical work only; every
delegation disclosed. Honest statement first: **current practice already
stretches this law.** The builders of this campaign made disclosed, in-scope
engineering judgments (WAIT-not-TRY, the urgency floor's placement) — every
one doored before commit, every one disclosed in the commit body, and you have
watched it work. Any new topology must not drift the law further; it must
come back to you as an amendment. Here is exactly what it would need to say:

> **§21 draft amendment (yours to rule, wording yours to change):**
> 1. **The one accountable mind stands.** One orchestrator holds the ledger,
>    the commits, the canon interface, and the conversation with you. Every
>    commit is signed by that one hand; a commit body names every agent that
>    touched the arc and what each did. Five hands may touch an arc; ONE signs.
> 2. **Spec-bound delegates** (ratifying current practice): a builder may make
>    in-scope engineering judgments within a written spec, provided every
>    judgment is disclosed in its report and every output passes a door before
>    commit. Zero-ambiguity-mechanical remains the standard for undoored work.
> 3. **Maker≠checker, made precise for concurrency:** no door lens may share
>    context, author, or transcript with the builder of what it judges, nor
>    with other lenses on the same panel. A door judges a frozen tree; no door
>    runs against a tree its builder is still editing. Doors on *different*
>    arcs may run concurrently without limit.
> 4. **Authorship parallelism is bounded:** at most two arcs in flight, only
>    when their declared file-sets are disjoint; the orchestrator enforces
>    disjointness before launch and serializes the commits; any overlap
>    discovered mid-flight stops the junior arc. The ledger, the gate, canon,
>    and shared files are single-hand forever.
> 5. **The tripwire is law** (§V): if defect-escape rises, the topology
>    reverts by itself — no ruling needed to go back to safe.

---

## III · PARALLELIZE VERIFICATION AND AUTHORSHIP DIFFERENTLY

**Verification — parallel by nature.** Independent skeptics reading one frozen
tree cannot race each other. Design: panels of 2–3 lenses with disjoint
charters, rotated per round from what the last round taught; verdicts merge as
REFUSE-if-any-refuses; findings de-duplicated by the one hand. Panel
disagreement is *monitored as a health signal* — a panel that never splits is
redundant, not independent.

**Authorship — serial by nature, parallel only by exception.** The exception
is provably disjoint file-sets (e.g., the email-rung arc and a console build
share nothing). Even then: one spec-author (me), one builder per arc, commits
serialized, and the moment two arcs converge on one file, one of them stops.
No builder ever cures another builder's work. Measurement passes may pipeline
behind a running gate freely — they are read-only.

**What stays serial forever, regardless of ruling:** the gate (one green line
per sha) · the ledger (one writer) · commits (one hand) · canon and your
rulings · any work inside a shared file · the accountable mind itself.

---

## IV · THE OPERATING MODELS

**Model A — THE PIT CREW (my first recommendation).**
Levers 1–3 (cap, shard, pipeline) + door panels (2–3 lenses) + at most two
file-disjoint arcs, under the §21 amendment above.
*Concurrency:* typically 2–6 agents live (one builder per arc + a panel);
peak ~8. Delegation depth stays 1 (I spawn; builders do not sub-spawn —
depth-2 delegation multiplies undisclosed judgment and is not needed at this
width; revisit only if a pilot shows a real starvation).
*Estimated effect* (vs C1 measured): cycle 127 → **~45–60 min**; arc ~30 h →
**~9–12 h** (~2.5–3×); tokens ~4.7M → **~5.5–7M** (+15–45%).
*Risks, honestly:* panel-merge adds triage load on my context (mitigated:
panels return ranked findings; I merge, no one else); pipelined doors
occasionally judge a tree whose gate then fails (measured gate-failure rate
after builder self-verification: rare; cost = one wasted door run ~200k
tokens); dual arcs risk hidden coupling (mitigated: declared file-sets +
automatic stop-on-overlap).

**Model B — PIT CREW + STANDING AUDIT STREAM (my second recommendation).**
Model A plus a continuous background verification stream: cold-audit doors
re-judging recent ADMITs at +24–48 h, citation/pin sweeps, stale-prose hunts —
the defect classes doors 4–6 caught, found without holding an arc hostage.
*Concurrency:* 3–10 agents typical. *Tokens:* ~2–2.5× current. *Gain:*
catches record-rot earlier and IS the tripwire instrumentation run
continuously. *Risk:* a findings queue that outruns my triage; if the queue
backs up, the stream throttles itself before I do.

**Model C — WIDE ULTRA (evaluated because you asked me to challenge you;
ranked last on our own evidence).** Fan-out builders per piece, five-vote door
swarms. ~4–6× tokens. On shared-module work (most of this platform's gravity)
merge seams turn the extra width into *negative* throughput, and our
deep-single-agent measurement passes already outperform what sharded sweeps
produce. Width survives as a *tool* — sweep-style discovery over hundreds of
independent files (migration audits, citation checks) — never as the operating
model. Your hundreds-of-agents experience generalizes: our data agrees.

---

## V · THE SOUL METRIC — THE DOORS' CATCH RATE, WITH A TRIPWIRE THAT ACTS

**Metrics, defined so they cannot be gamed:**
- **Escape rate (the one that matters):** any confirmed defect found after an
  ADMIT that was present and in-scope at the ADMIT sha. Measured by standing
  **cold-audit doors**: every ADMIT re-judged at +24–48 h by a fresh lens
  during the pilot and the first month after any lock.
- **Catch density:** confirmed findings per door-round, tracked per lens.
- **Panel independence:** lens-divergence rate. A panel that always agrees is
  one door billed three times — replace a lens, don't celebrate consensus.
- **Refusal quality:** refusals must keep producing falsifiable consequences
  (the standard every C1 door met). A refusal without a falsifier counts
  against the topology, not for it.

**The tripwire, as law:** one post-ADMIT escape that a serial-era door would
plausibly have caught → **the topology reverts to serial by itself, that day,
and the reversion is reported to you with the escape attached.** No ruling
needed to go back to safe; a ruling needed to try again. Speed is never
evidence of health; only the absence of escapes is.

---

## VI · THE PILOT

**Baseline (already running, untouched):** the email-rung arc began under the
current serial rhythm (build 1 is in flight as this is written) — it and the
fully-measured C1 arc are the controls.
**Pilot arc:** the remaining email-rung pieces (the accept-anchor, the tally
leg) plus the next arc (restore-reach/unreached escalation) under **Model A**,
*only after* your ruling on the §21 amendment — with the cap edit landed and
the sharding arc doored first, so the pilot measures topology, not config.
**Measured against the controls:** wall-clock per admitted commit · door
rounds per admit · escape rate via cold-audit doors on every pilot ADMIT ·
tokens per arc · panel-divergence · my context load (the un-shardable
resource).
**Success bar:** cycle time down ≥ 40% AND zero post-ADMIT escapes AND
refusal quality unchanged. Anything less: revert, report, and the levers that
survive are the non-agent ones.
**Duration:** one arc, ~2–4 days. Then the numbers come back to this table
and you rule on making any of it standing law.

---

## VII · RECOMMENDATIONS, REASONING BARE

**First: land the non-agent levers, then pilot Model A.**
(1) Your 30-second cap edit — it is the single highest £/second act available
to anyone on this project and it un-blinds the ONE gate. (2) I build the
sharding arc under current law (it is an ordinary doored build). (3) You rule
the §21 amendment; the pilot runs Model A on one arc with the tripwire armed.
*Reasoning:* 87% of our time is the refuse→cure loop; half of every cycle is
gate + serial hand-off that levers 1–3 remove without touching accountability;
the remaining door-time is exactly where lens-parallelism is safe by nature
and — on the C1 evidence — likely *raises* the catch rate. Authorship
parallelism is bounded to what disjointness makes safe, because our failure
record says intent-drift, not agent-count, is the real risk.

**Second: the same, minus parallel authorship (Model A-minus).**
Panels + pipelining + levers 1–3; authorship stays strictly one-arc-serial.
~70% of the throughput gain at near-zero governance novelty — the §21
amendment shrinks to clauses 2, 3, and 5. Choose this if any part of clause 4
feels like it dilutes the one-mind law; the door panels alone are worth the
council.

What I do not recommend: standing wide swarms (Model C — our own data), any
change to the gate/ledger/commit single-hand, any speed bought from the
witnesses, the sabotage proofs, or the honest line. Those are the machine.

*The floor is yours. Nothing changes until "Locked — change it."*

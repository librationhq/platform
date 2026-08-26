# THE STOP COUNCIL — three stops, two classes (D-128 ruling 4, convened 2026-08-26)

**Why this sheet exists:** ruling 4 set the tripwire before the first stop —
*"three stops in the tranche → pause and CLASS-council … never a
case-at-a-time grind."* The third stop landed tonight. The tranche is PAUSED
at case 13 of 59; nothing re-fires until this council rules. Records:
`evals/records/the-62-2026-08-20-stopped.json` (stop 1) ·
`…-08-25-stop2.json` (stop 2) · `…-08-25-stop3.json` (stop 3, cases 1–13).

## The three stops, as the record reads them

| # | case | u1 shape | diagnosis (in the record at rest) | secs | streamed |
|---|------|----------|-----------------------------------|------|----------|
| 1 | ds.silence.emergency.02 (08-20) | abstained `first_progress` | STARVED — the SCHEDULE | 4.0 | $0 |
| 2 | ds.silence.emergency.03 | abstained `first_progress` | STARVED — the SCHEDULE | 4.0 | $0 |
| 3 | tw.gas.01 | abstained `breaker_open` | ABSTAINED (breaker_open) — the pass's own breaker | 0.0 | $0 |

The D-131 diagnosis earned its keep on its first night: stops 1–2 and stop 3
are DIFFERENT classes and the record now says so itself.

## CLASS 1 — STARVED: the 4.0s first-progress law vs this router

Measured, not assumed:
- `first_progress_seconds = 4.0` is **LAW-QUOTED (§5.1)** at
  `packages/spine/understand/pipeline.py:87`. Both starved stops died at
  exactly 4.0s with zero tokens streamed.
- **The wire is alive and the key valid**: the provider's unbilled models
  endpoint answered HTTP 200 in 0.52s immediately after stop 2.
- **The router CAN answer**: case 4 (`ds.silence.urgent.01`) ran 27.5s,
  streamed real tokens ($0.023), u1 answered. First-token latency on
  `kimi-k3-us` is sometimes > 4.0s (three emergency cases starved; one
  urgent case answered) — consistent with cold-start/bimodal latency.
- Direction of error: the probe proves reachability, NOT first-token speed;
  no latency distribution has been measured (that takes paid calls, which
  are HELD on your word).

**The uncomfortable true reading:** this is not an eval nuisance. If
production runs this router under the 4.0s law, a real crisis message can
starve exactly this way — u1 abstains, the route falls conservative
(`triage_review`, fail-toward-open held), and no `emergency_like` claim is
ever made. The stop law surfaced a PRODUCT truth about the router+law pair.

- **REC 1 (recommended):** authorize a small PAID latency profile — ~10
  minimal u1-shaped calls against `kimi-k3-us` (cents, measured first-token
  times, captured whole) → the council then rules with a distribution in
  hand: either ratify a larger first-progress budget through §5.1's own
  Registry-proposal path, or keep 4.0s and rule on the router. No law moves
  until the number exists.
- **REC 2:** an EVAL-LANE-ONLY budget override in the tranche runner (the
  runner is not sealed; production keeps 4.0s untouched) — the tranche then
  measures the corpus rather than the router's cold starts, at the price of
  no longer measuring the shipping latency law.

## CLASS 2 — BREAKER_OPEN: a production-correct circuit, tranche-hostile grind

Measured: `BREAKER = {window 10, error_rate_to_open 0.5, min_samples 4,
open_seconds 30.0}` (pipeline.py:106) — outcomes accumulate ACROSS cases in
the process-lifetime singleton. The starved calls of cases 3–4 fed the
window; it opened; the runner then ground cases 5–13 in well under the 30s
open window — nine cases at 0.0s, zero wire calls — and the first
emergency-expecting case inside the window (`tw.gas.01`) handed the stop law
a breaker abstention. The breaker did its production job; the RUNNER's grind
speed turned 30 honest seconds into nine dead cases.

- **REC 1 (recommended, buildable without any law change):** the tranche
  runner PAUSES when the breaker is open — sleep past `open_seconds`, let
  the half-open probe run, only then face the next case. Every case then
  meets a willing wire. `run_tranche.py` is not sealed; normal door + PR.
- **REC 2:** fresh `ProviderHealth` per case in the runner — erases
  cross-case protection entirely (a genuinely dead provider gets re-sampled
  up to 8× per case, every case pays the full starvation budget; slower and
  blinder than REC 1).

**A question only you can rule (stop-law semantics):** should a
`breaker_open` abstention on an emergency-expecting case HALT the tranche
(as tonight) or record-and-continue now that the diagnosis names it? The
halting class was ruled in council 6; changing it is yours. With Class-2
REC 1 built, the situation mostly stops arising — recommendation: build the
pause first, leave the law untouched, revisit only if it fires again.

## What proceeds while this council waits (touching no tranche, no law)

The cold-restore drill (ruling 9) and the ruling-sitting brief (ruling 8)
were both authorized for the 62's run window and touch neither the tranche
nor any sealed path — they proceed. The verifier arc (ruling 3) stays
queued behind the 62's completion as ruled.

*Every number above is from tonight's transcripts (`the62-run.txt`), the
preserved records, and the named source lines — nothing interpolated. The
tranche does not move until your word.*

---

## ADDENDUM (found by the cold-restore drill's trail, 2026-08-26): the record already knew

`DECISIONS.md` **D-082 (2026-08-02)** — *"FX-7's closure is FALSIFIED BY
MEASUREMENT — the first-progress budget does not bound onset latency"* — a
blind arbiter ruled against the build's own defence of the 4.0s budget at
outage onset, and the record's closing docket reads: *"It needs either an
onset-sensitive breaker trigger (consecutive failures beside the rolling
rate) or a **per-card** deadline — three rounds at 4s is 12s against a 5s
promise. That is docketed, not silently deferred."* Tonight's Class 1 stops
are that docketed item arriving in the tranche: the council rules with
three weeks of prior art, not a fresh surprise. (Class 2's REC 1 pause-cure
is unchanged; the D-082 docket strengthens Class 1's REC 1 — measure the
latency distribution, then rule once for both the budget and the docketed
onset question.)

---

## SECOND ADDENDUM (2026-08-26, the quiet hold's tick): the scratch DB's own rows rewrite Class 1's shape

The paused tranche's scratch container was still up; its `spine.ai_runs`
table (17 rows, fire 2 only — fire 1's DB was destroyed by fire 2's
`docker rm -f`, a loss noted below) is now preserved at
`evals/records/the-62-2026-08-25-fire2-airuns.csv`. What it shows, row by
row, timestamps whole:

- **Case 4, round 1:** u1 ANSWERED — first progress inside the 4.0s budget,
  completed in **8,845 ms** (1280 in / 315 out). Not a cold-start failure.
- **Case 4, round 2 (four steps dispatched IN PARALLEL):** u2 streamed to a
  real answer in **18,450 ms** — while, on the same wire at the same
  moment, **u3 and u4 got NOTHING for exactly 4,009/4,008 ms and starved.**
  This is **SIBLING STARVATION UNDER CONCURRENT DISPATCH** — the router
  served one stream and starved its round-mates — not cold start.
- **The breaker's opening, reconstructed exactly:** at round-2 close the
  window read u1 ok · u2 ok · u3 fail · u4 fail = 2/4 = exactly the 0.5
  threshold at exactly `min_samples` 4 → OPEN. (u5's structural skip
  lawfully never feeds the window.) Round 3 (u6–u8) died breaker-open
  inside case 4; then **cases 5–13's nine u1 abstentions span 21:16:22.65
  → 21:16:22.85 — nine cases in ~200 milliseconds**, all inside one 30 s
  open window.

**What this changes about the RECs (the options themselves stand):**
- Class 1 REC 1's paid profile, if you authorize it, must be **DAG-SHAPED,
  not sequential** — ~10 solo probes would measure the wrong thing entirely;
  the starvation lives in the parallel round. The honest probe is the
  pipeline's own dispatch shape (1, then 4 concurrent), a handful of times.
- The D-082 docket's "onset-sensitive breaker trigger or per-card deadline"
  now has a sibling question only you can weigh: **whether round-2's
  four-way concurrent dispatch against this router is itself the schedule
  defect** (a per-round concurrency limit or stagger is a §5.1-adjacent
  design change — yours).
- Class 2's REC 1 (the runner pauses past the open window) is UNCHANGED and
  strengthened: with the grind measured at 200 ms/case, any future open
  window swallows the whole remaining tranche without it.

**One process lesson, recorded:** `run62.sh` destroys the previous fire's
scratch DB on every start — fire 1's per-call rows (stop 2's u1 among them)
are gone. The record files survive; the DB forensics did not. A future
resume could preserve the outgoing container (rename, not rm) — unsealed
runner territory, buildable on your word, not taken unbidden.

---

## THIRD ADDENDUM (2026-08-26 morning): the wire is CRAWLING, and the new law measured it live

The post-D-135 cycle: fire 1 stopped at case 3 (`emergency.03`, CUT at
exactly 4.5s — its third consecutive starvation across 4.0/4.0/4.5s;
content-shaped, the neutral probe never reproduced it). Fire 2 resumed at
case 4 and ground ten cases: **every one cut at exactly the card deadline,
$0.00 streamed** — including case 4, which had answered in 27.5s hours
earlier. Stop #2 sealed at `tw.gas.01`, cause `card_deadline`, diagnosis
CUT.

**The paused container's breaker row is the forensic:** `outcomes =
[[false,4467],[false,4488],[false,4489]]` — only THREE of the ten cuts
recorded, and the silence-only law explains why: **seven of ten u1 calls
WERE streaming** (progress arrived and re-armed the liveness window; the
card's clock then cut them mid-stream; a cut stream carries no usage frame
and bills $0). Three were totally silent. The provider at this hour serves
first tokens and streams at a CRAWL — u1 needs well beyond 4.5s to finish,
so under the ruled law every case gates to `triage_review` and no corpus
expectation about u1's judgment can be met. AC-5 is safe (the operator
sees every card at 4.5s); the EVAL cannot measure the mind at this wire
speed.

**Every ruled mechanism behaved exactly as built:** the CUT rows, the CUT
diagnosis, the silence-only breaker law (closed at 3<4 samples — correct),
the bounded 4.5s grind. Nothing malfunctioned; the hour's wire is the
finding.

## The council's question: how does the 62 finish?

- **REC 1 (recommended): fire on a MEASURED wire.** Before each re-fire,
  one unbilled reachability check + the first case as the canary: if case
  N seals CUT/$0 again, stop WITHOUT burning a stop-law cycle and retry at
  the next window (e.g. hourly). The corpus then measures the mind, not
  Fireworks' worst hour; the shipping law stays exactly as ruled. Costs
  patience, changes no law, no code beyond the runner's retry wrapper (not
  sealed).
- **REC 2: eval-lane card budget.** A TRANCHE-only wider card clock (env
  override read by the runner when set) — the corpus completes at crawl
  hours, at the price of no longer measuring the shipping card law; the
  production 4.5s stays untouched.
- **REC 3: grind as-is.** Accept CUT-grades as the hour's truth; the run
  completes with mass u1 disagreements; the corpus is spent measuring the
  provider's crawl, not the mind. Not recommended.

*Stop-cycle count stands at 2 of ruling 4's 3; this sheet convenes the
council EARLY because the class is proven by the breaker's own row and a
third identical stop would add spend, not knowledge. The tranche holds
until your word.*

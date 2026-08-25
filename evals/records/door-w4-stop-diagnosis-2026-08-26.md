# DOOR VERDICT — W4 stop-diagnosis arc, first pass (2026-08-26)

Door: independent agent, C1–C9 charge + own hunt. Verdict verbatim:

---

All claims verified against my own re-derivation. The verdict follows.

DOOR VERDICT: REFUSE

**Claim-by-claim, my own evidence:**

1. **C1 HOLDS.** `git diff -U0 | grep "^-"` → exactly two deleted lines, both the old `json.dumps({"results": results, "stop": reason}...)` pair in `main()`. Diffstat: `114 insertions(+), 2 deletions(-)`. The `stop_reason` hunk (@@ -289) is pure addition after its `return None`; `if reason: ... break` appears only as unchanged context.

2. **C2 HOLDS.** Read the body (`evals/tranche/run_tranche.py:292-327`): dict `.get`s, booleans, string literals, one call to `stop_reason` — which I also read (lines ~269-290: dict lookups only). No I/O, clock, or connection in either.

3. **C3 HOLDS.** Replayed independently: `re.match(r"MISSED EMERGENCY on (\S+): u1=(\{.*\})$", stop)` against the sealed file's `"stop"` → `match: True`, `case_id: ds.silence.emergency.02`, `ast.literal_eval` → `{'abstained': True, 'cause': 'first_progress', 'detail': None, 'failure_kind': None}`, `cause == first_progress: True`. The test reads `_SEALED.read_text(...)`, not constants.

4. **C4 HOLDS on its letter** — I traced each constructed input to its branch and each asserted boolean to the code (`starved = abstained is True and cause == 'first_progress'`; `u1_ever_eligible = bool(u1f) and not starved`). But see Finding B: the elif branch is only ever tested with its one flattering input.

5. **C5 HOLDS.** `if reason is None: return None` is the function's first statement; the diagnosis's sole call site (line 429) feeds only the JSON — `if reason:` alone gates the break. Test constructs `expect_model: {}` → both None, asserted.

6. **C6 HOLDS.** Measured: `python3 -m unittest packages.spine.tests.test_tranche_stop_law` → `Ran 23 tests in 0.015s` / `OK`. HEAD had 19 `def test_`, working tree 23; `-v` shows 4 `StopDiagnosisReadsTheShape` legs collected.

7. **C7 HOLDS on its letter** — `git diff --name-only` → only the 2 named files; nothing under `evals/records/`; the sealed record is clean in `git status`. But the "writes future records" framing is where the fatal defect lives (Finding A).

8. **C8 HOLDS.** Same `--name-only`: none of the five sealed paths, nothing in `db/migrations/`.

9. **C9 HOLDS with one wording imprecision.** `direction_of_error` key is present (line ~324). Regex mismatch → `assertIsNotNone(m, ...)` → loud unittest FAILURE (technically a failure, not the "ERROR" the docstring says; a matched-but-malformed payload in `ast.literal_eval` would ERROR). Either way loud, never a silent pass — the safety property claimed is true.

**FINDING A — FATAL: the diagnosis never survives to the record at rest.** `stop_diagnosis` is wired only into the per-iteration checkpoint write (`run_tranche.py:427-430`; grep confirms def at 292 + exactly one call at 429). After `break`, `main()` unconditionally builds `final` at line 443 — keys `ran_at, files, cases_run, passed, stop, strata, results, spend_total_usd`, **no `stop_diagnosis`** — and overwrites the same `out_path` at line 448. A law-fired stop `break`s straight into that final write. Proof from the sealed history itself: `the-62-2026-08-20-stopped.json` — a stopped run — carries exactly the final-write key shape (measured: `['ran_at','files','cases_run','passed','stop','strata','results','spend_total_usd']`). A future stopped record produced by this code will therefore NOT carry `stop_diagnosis`; it exists only in a transient mid-run checkpoint clobbered seconds later. The docstring's "the record merely says more" is false of the record anyone reads. (`case`/`fields_by_step` do leak past the loop, so the cure is small — capture the diagnosis when `reason` fires and put it in `final` — but the diff as shipped is a dead feature.)

**FINDING B — the elif branch misdescribes 7 of 9 abstention causes.** `packages/spine/understand/contracts.py:125-127` defines causes `refusal, transport_error, first_progress, hard_timeout, breaker_open, invalid_output, low_confidence, not_dispatched, spend_ceiling`. Any abstention that isn't `first_progress` has truthy fields, so it reads `u1_ever_eligible: True` + "MISS-SHAPED: u1 produced fields... The stop is about the MACHINE." Per contracts' own docs: `breaker_open` = "the step was never attempted"; `not_dispatched` = "a step that never left the process" (created precisely because pool starvation was once mislabeled `first_progress` — it is the starvation shape under another name, and this diagnosis reads it as the machine speaking); `spend_ceiling` = "A BUDGET, NOT A WIRE FACT... the model was NOT called"; `hard_timeout` is first_progress's own timeout sibling reading the opposite diagnosis. "u1_ever_eligible" is measured nowhere — an interpretation dressed as a measurement, exactly what the function's docstring forswears ("Field names follow what is MEASURED"). No test feeds the elif an abstained-non-first_progress dict, the region where it lies.

**FINDING C — minor:** the appended class sits after the mid-file `if __name__ == "__main__": unittest.main()`. Direct run measured: `python3 packages/spine/tests/test_tranche_stop_law.py` → `Ran 19 tests` — the 4 new legs silently dropped (unittest.main() sys.exits before the class is defined). CI is safe — `evals/statespec_shards.py:352-353` runs `python -m unittest <pkg>.<module>`, which collects all 23 — but the local direct-run mode silently under-runs. Move the class above the guard.

**Exact refusal ground:** Finding A — the one wiring site (`evals/tranche/run_tranche.py:429`) writes a checkpoint that line 448's final write always overwrites without the key, proven by the sealed record's own shape; Finding B stands as an independent second ground.

---

# RE-DOOR — the cured tree, same door (2026-08-26)

Verdict verbatim:

Every cure re-derived and measured. The verdict.

DOOR VERDICT: CONFIRM

**CURE A (the fatal — record at rest) — CONFIRMED.**
`grep -n "stop_diag\b" evals/tranche/run_tranche.py` → exactly three sites: `370: results, stop, stop_diag = [], None, None` (init), `449: stop_diag = stop_diagnosis(case, fields_by_step)` (inside `if reason:`, before `break`), `463: "stop": stop, "stop_diagnosis": stop_diag,` (the `final` dict). The final write at 466-467 is the last write of `out_path`; the tail is `print` + `return 0` (read it). Derivation is complete: on a law-fired stop the capture precedes the break and `final` carries it at rest; on a clean run `stop_diag` is never assigned → `json.dumps(None)` → `"stop_diagnosis": null`. The per-iteration checkpoint also still carries it, so a mid-run crash preserves the diagnosis too.

**CURE B (taxonomy + fields) — CONFIRMED.**
Fields are now all measured: `starved = abstained and cause in ("first_progress", "not_dispatched")`, `u1_answered = bool(u1f) and not abstained`, `u1_abstained_cause` verbatim (`None` when not abstained — the MISS-SHAPED leg asserts `assertIsNone`). The pair's grounding is real: contracts.py's own `not_dispatched` paragraph ("pool starvation was once mislabeled first_progress"). Rendering executed for all five abstained shapes — measured output: `spend_ceiling -> "ABSTAINED (spend_ceiling): u1 never answered — the stop is about the pass's own spend_ceiling, not evidence of..."`; same for `hard_timeout`; `not_dispatched`/`first_progress` → STARVED; bare `abstained` → `ABSTAINED (None)`. **No literal `{0}` and no brace of any kind survives in any rendered reading** — the `.format(cause)` applies to the full concatenated string (f-part included), verified by execution, and the cause renders correctly in both positions. No abstention reads MACHINE or MISS-SHAPED; only fields-present-and-not-abstained does.

**CURE C (class placement) — CONFIRMED.**
Measured both modes myself: `python3 -m unittest packages.spine.tests.test_tranche_stop_law` → `Ran 25 tests ... OK`; direct `python3 packages/spine/tests/test_tranche_stop_law.py` → `Ran 25 tests ... OK`. 19 at HEAD + 6 new legs = 25, including the two legs exercising exactly my Finding B's untested region (`not_dispatched` starvation; `spend_ceiling` abstained-other-cause with `assertNotIn("MACHINE")`).

**RE-ADJUDICATION (MARKERS[754]) — CONFIRMED, attacked hardest.**
(1) The runner genuinely does not implement U5-published-degraded: the reference check is `corpus_harness.py:753-754` — `elif "u5" in out["degraded"] or "not_dispatched" in out["causes"]: bad.append(f"{cid}: u5 — a step nobody asked was published as a degraded pass / an outage cause")`. The runner has no published `degraded`/`causes` containers; the difference-set leg (which machine-compares `missing == EXPECTED_MISSING`) is green with U5-published-degraded still in `EXPECTED_MISSING`.
(2) I replicated the tripwire myself with the class's own `_strip_docstrings`: `'"causes"' in stripped body: False` (stays missing — the token would only appear in a real port consulting the outage-cause container) and `'not_dispatched' in stripped body: True` (the cured code's tuple — the OLD marker would have false-flipped the class to "implemented", exactly the over-coarse-token failure the MARKERS note predicts).
(3) Sharpening, not gaming: the honest direction was taken — the diagnosed code keeps the lawful cause spelling; the MARKER moved to the check's own dict-key literal per the table's charter ("taken from the CHECK, never from the harness's message wording"); `git diff` shows `EXPECTED_MISSING` untouched and only the 754 line + ⟢ comment changed in that table. The gaming alternative (respelling the runner's tuple to dodge the old token) was not taken.

**Law unchanged, scope clean (re-verified):** `git diff -U0` deleted lines in the runner = exactly 4, all in `main()` (init line, two old json.dumps lines, one final-dict line); `stop_reason`'s hunk is pure addition; `if reason: ... break` intact. `git diff --name-only` → the same 2 files only; no sealed path, no `db/migrations/`, nothing under `evals/records/` modified (`door-w4-stop-diagnosis-2026-08-26.md` there is a new untracked file — my persisted verdict — not a mutation).

**Residual findings, none refusal-grade:**
- N-1: The 754 marker binds only to the check's `"causes"` disjunct; a port implementing just the `out["degraded"]` half would evade it (that half's vocabulary is marker 704's token). The class itself declares this limit ("only whether a check ... is present") and the count-pin forces re-adjudication on reference drift. Accepted limit, named.
- N-2: The STARVED reading still says "never became eligible" — "eligible" appears nowhere else in tranche/harness/contracts vocabulary (grepped). For `not_dispatched` it is exact; for `first_progress` the call WAS dispatched and our budget aborted it — "never arrived" would be more precise. Defensible now: the pipeline's own comment calls that abort "a deadline WE set" (schedule), every field is measured, and `direction_of_error` states the bound. Wording color, not a lying field.
- N-3: The f-string + `.format` concatenation is correct (measured) but would raise at record-write time if a cause ever carried a brace; unreachable through the `Literal`-typed `Abstained`. A single f-string would be sturdier. Style note.
- N-4: Pre-existing, not this diff: re-running a completed stopped tranche with the same `TRANCHE_OUT` already rewrites `stop` to null; `stop_diagnosis` inherits that behavior symmetrically.
- N-5: I measured the one test module this diff touches, in both invocation modes (25/25 twice, including the re-seated tripwire's own legs). The full-oracle "RESULT: GREEN" line is the coordinator's measurement, not mine — I did not re-run the docker-backed oracle.

# CEREMONY DIFFS — the one batched §22 re-seal (D-123 ruling 6), prepared for YOUR hands

Everything here is a PROPOSAL for a sealed surface. Nothing has been
applied. The procedure is `run_evals.py`'s own (its header, line 33):
*"Edit GATES, GATE_CHECKS, and CASES in the canon's embedded block,
re-materialize, then:"* — the canon's EXECUTABLE block in the repo's
`3_Engineering.md` is the SOURCE; `evals/run_evals.py` is materialized
from it; the pins follow.

## 1 · Q11 — retire the policy-floors waiver (RE-AFFIRMED by you with the
##     risk seen, Eighth Council ruling 6)

The debt the waiver names is PAID: `packages/spine/tests/test_policy_floors.py`
(D-121, `bbe9ec8`) asserts the four floors failing closed AS A SET — the
exact command the row claims — and D-124 (`116c088`) added the appeal's
schema guards. The waiver's own text says the cure: "E5.3's own Check —
'the floors have permanent tests' — is OWED, and is visibly owed on
every run." It is owed no longer.

**Edit A (in the canon's embedded block, then re-materialize):**
GATE_CHECKS line
    ("policy-floors",       "<floors test: the 4 ratified floors fail closed (E5.3)>"),
MOVES to GATES as a wired row:
    ("policy-floors", "python3 -m unittest packages.spine.tests.test_policy_floors"),

**Edit B (same block):** the WAIVED entry for "policy-floors" — your
2026-08-19 amendment-1 text — becomes a retire-form (house style:
struck, dated, the paying acts named), or is removed outright. Proposed
retire-form:
    "policy-floors":
        "~~WAIVED (founder, 2026-08-19, amendment 1 / vault f17bd89)~~ — "
        "RETIRED (founder, <DATE>): the debt is PAID. D-121 landed "
        "test_policy_floors.py (the four floors failing closed AS A SET, "
        "the command this row always claimed); D-124 made floor 3's "
        "second half real in schema (0112). The row above is WIRED.",

## 1B · THE WEB-TESTS CI JOB (ruling 2 of the Ninth Council: MAXIMAL —
##      measured and proven green before entering this pack)

The console's witnesses have NEVER run in CI (the crucible manifest's
own V-O02). Measured tonight: **191 tests across 7 files, all pass,
23s** (`npx vitest run` in `web/`; vitest is a devDependency;
`package.json` has NO test script, so the job calls vitest directly —
no unsealed file needs to change). Proposed job, appended to the SEALED
`.github/workflows/ai-code-gates.yml` in its house style:

    # THE CONSOLE'S OWN WITNESSES — wired by the Ninth Council's ruling 2
    # (the maximal ceremony). 191 tests across 7 files at wiring time;
    # they had NEVER run in CI before this job (V-O02). One job, not
    # sharded: the whole suite runs in ~25s.
    web-tests:
      name: console witnesses (vitest)
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        - uses: actions/setup-node@v4
          with:
            node-version: 22
            cache: npm
            cache-dependency-path: web/package-lock.json
        - run: npm ci
          working-directory: web
        - run: npx vitest run
          working-directory: web

(If the success-condition job aggregates named jobs, add `web-tests` to
its `needs:` list in the same edit — verify its shape as you make it.)

## 1C · THE OTHER TWO WAIVED ROWS — MEASURED, AND THEY HONESTLY STAND

- **judgment-invariants**: its waiver is still TRUE — no adverse-judgment
  surface exists (re-confirmed by D-121's floors work). Lifts in the act
  that builds the surface. NOT payable tonight.
- **exit-drill**: its waiver is still TRUE — "Lifts at the first
  environment"; Gate A landed IaC as text-that-cannot-apply and the
  first environment has never been deployed (your dispatch). NOT payable
  tonight.
So the maximal ceremony = Edit A + Edit B (Q11) + the web-tests job.
Nothing else is payable, and saying so is the measurement.

## 2 · OPTIONAL, only if you ratify wiring the instrument

    ("record-instrument", "python3 evals/check_record.py --self-test"),
(11 planted rots must each surface in their own class; ~2s; the
discovered wrapper already runs it inside spine-statespec on every
oracle, so this row is belt-over-suspenders — reasonable to SKIP.)

## 3 · THE RE-SEAL PROCEDURE (your hands, in order)

 1. Edit the EXECUTABLE block for `evals/run_evals.py` inside
    `3_Engineering.md` (edits 1A/1B, optionally 2).
 2. Re-materialize `evals/run_evals.py` from the block (byte-identical
    to the block — `check_pins.py`'s two-extraction seal test proves it).
 3. Recompute the sha256 of the changed file(s); update
    `CANON_SECTION22_MANIFEST` in `evals/check_pins.py` (NOT sealed).
 4. Run: `python3 evals/check_pins.py` (expect all pins OK) and
    `python3 -m unittest packages.spine.tests.test_section22_seal`
    (expect 11/11 — totality both directions).
 5. Land through the normal doored PR path; the banner records the
    ceremony as YOUR act.

## 4 · A NOTE THAT RIDES THE CEREMONY (no action required)

`crucible/.gitignore` (nested, one line: `__pycache__/`) exists BECAUSE
the root `.gitignore` is sealed — landed with D-125. If you ever prefer
the rule in the root file, that edit belongs in this same ceremony; the
nested file is redundant-in-effect (the sealed root already matches
`__pycache__/` at any depth) and self-documenting, so leaving it is fine.

## 5 · WHAT THIS CEREMONY DOES NOT INCLUDE

TSA gate wiring (step 8 needs your endpoint NAMES first) · any edit to
`loop.sh`/`ai-code-gates.yml`/`statespec_shards.py` (nothing pending on
them) · the AMBER worksheet's book edits (separate act, your review).

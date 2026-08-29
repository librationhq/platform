#!/usr/bin/env python3
"""
run_evals.py — the oracle / success condition, with zero dependencies.
Materialized from 3_Engineering.md.

This file defines, in machine-checkable form, what "done and correct" means.
The loop runs it after every iteration; CI runs the same thing on every PR.
Exit 0 = green. Anything else = keep working.

Five layers:

  0.   DRIFT  — every materialized executable must byte-match its embedded block in
                the canon (3_Engineering.md). "Edit here, never fork,"
                machine-enforced: any divergence or missing file fails RED.
  0.5  CARD   — the covenant kernel embedded in the canon must hash-match the pinned
                constant below. The Card changes only via the constitution's
                amendment process; tampering or drift fails RED.
  1.   GATES  — the repo's REAL commands (tests, typecheck, lint, build), each of which
                must exit 0. This is the ONLY place real commands live — the canon
                never names them in prose. Wire them in the canon's embedded block,
                then re-run the bootstrap.
  1.5  GATE_CHECKS — the covenant's machine-representable shadow (§E3.4):
                schema invariants, action-plane typing, policy floors, PII lint,
                exit-drill freshness. Wire as the repo gains the surfaces; unwired
                entries warn and never count as a pass.
  2.   SCORED — plain-language assertions scored by a check function with a pass
                threshold, for behavior a unit test can't express. Start with
                exact/contains checks; swap in a model-graded check later if needed.

An UNWIRED oracle fails RED by design: if no gate executes and no scored case exists,
the result is a failure — an empty oracle must never look green.

Edit GATES, GATE_CHECKS, and CASES in the canon's embedded block, re-materialize, then:
python evals/run_evals.py
"""
from __future__ import annotations
import hashlib, os, re, subprocess, sys, shlex

# ── Layer 1: deterministic gates — put your repo's REAL commands here ─────────
GATES: list[tuple[str, str]] = [
    # ("label", "shell command that must exit 0")
    # Wired 2026-07-31, Build Phase 1 first commit (D-009 item 1 / D-076):
    # the repo's real surface today is its canon — the one real gate is the
    # pin + canonical-set check. Workspace rows (tests, typecheck, lint,
    # build) land as D-009 items 2–4 create the surfaces they run against.
    ("canon-pins", "python3 evals/check_pins.py"),
    # Wired 2026-07-31 (G-4 / D-079 — anchor-branch riding the founder's
    # written completion command as its amendment, disclosed there): the H-5
    # state-spec suite — the explicit-state model checker + every law-pinned
    # case, stdlib-only; the spine's first real test gate.
    # SHARDED 2026-08-11 (the founder's ruled lever 2). The suite's ~19
    # minutes were never its assertions: 64 `start_db()` call sites each
    # stand up a container and apply 88 migrations before their first
    # assert, one after another, and two constants in db_util.py were the
    # only reason that was serial. Measured on a 10-core machine: 19 min
    # serial → 291s at 6 workers, the same 968 tests.
    # The runner splits the modules across worker processes, each
    # with its OWN container and port (SPINE_TEST_WORKER) — which KEEPS the
    # one-test-process law rather than bending it: the law asks for DATABASE
    # ISOLATION PER PROCESS, and there is still exactly one process per
    # database. Same modules, same asserts, same discovery pattern; only the
    # process count changed. The runner REFUSES to start unless every
    # discovered module is assigned to exactly one shard, because a shard
    # that quietly drops a module runs faster and prints the same word.
    ("spine-statespec", "python3 evals/statespec_shards.py"),
    # Wired 2026-07-31 (G-5; D-079's disclosed anchor-branch authority;
    # wire-AFTER-proof — the harness ran GREEN on real PostgreSQL before this
    # row existed): the LIVE migration apply + catalog-level RLS proof +
    # sealed-store teeth, via the Live-rule Docker protocol. A daemon-down
    # machine reads an honest RED; CI's runners carry docker natively.
    ("db-apply", "python3 db/apply_harness.py"),
]

# ── Layer 1.5: covenant gate checks (§E3.4) ─────────────────────
# Wire each as the product repo gains the surface it guards. A placeholder is
# NOT a warning any more — since the 2026-08-19 amendment a command that does
# not exist FAILS the run (E3.3), so a row here is a promise that something
# real runs.
#
# WIRED AND WAIVED-IN-PLACE 2026-08-19, by the founder's ruling recorded at
# `1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
# (vault `f17bd89`) — RECORDED BEFORE IT TOUCHED THESE BYTES.
#
# ALL SIX STAY DECLARED. Three had a real referent in this tree, MEASURED on
# 2026-08-19, and are wired to it. Three had none; they keep their row and
# carry a founder-dated waiver in GATE_CHECK_WAIVERS below. Nothing is deleted.
#
# WHY IN PLACE RATHER THAN DELETED, in the founder's terms:
#   · it is what the door literally says — GROUNDWORK AC-8 permits "a
#     founder-dated waiver PER UNWIRED CHECK": per check, in place;
#   · it keeps every PINNED floor true with no amendment —
#     `exchange/MERGED_FLOORS_PROPOSAL.md`'s AC-8 reads "24 oracle meta-tests
#     (6 GATE_CHECKS × 4)" and is a START MANIFEST member under FLOORS_SHA256,
#     so six declared keeps that arithmetic exact and the pin does NOT move;
#   · it keeps CONTINUITY_CHARTER.md's definition of campaign-done — "the six
#     GATE_CHECKS wired and proven to have executed" — REACHABLE, where
#     deletion would have made it permanently unreachable;
#   · it leaves E19.7 unstrained: nothing weakened, deleted, skipped, bypassed.
#     The three waived checks stay visible as debts, in every run's output.
#
# A WAIVER IS NOT THE FAIL-OPEN WEARING A NEW HAT. The branch that excused any
# missing command now FAILS (E3.3). A waiver excuses exactly one named row, is
# dated, cites its record, prints on every single run, and is refused for any
# row that is not in the dict. An unwired check with no waiver is RED.
#
# CEILING, NAMED: the three wired rows run modules `spine-statespec` already
# runs, so their assertions execute twice per gate. That is the price of E3.4's
# covenant layer being a NAMED, separately-verdicted surface instead of a line
# item inside a 1,500-test suite — and of AC-8's "actually EXECUTED" being
# observable. Collapse it only if the cost is measured, never to shorten output.
#
# AMENDED 2026-08-29 (this ceremony). The three counts above — "Three had a
# real referent … Three had none", "The three waived checks", "the three
# wired rows" — describe 2026-08-19 and are KEPT EXACTLY AS WRITTEN, because
# this file corrects by appending and never by rewriting. AS OF TODAY IT IS
# FOUR WIRED AND TWO WAIVED: `policy-floors` was wired the hour its debt was
# paid, per the record on its own row below, and its assertions join the ones
# that execute twice per gate. SIX STILL STAY DECLARED, so AC-8's
# "6 GATE_CHECKS × 4" arithmetic holds and FLOORS_SHA256 does not move.
GATE_CHECKS: list[tuple[str, str]] = [
    # WIRED: asserts a notice's owner_ref, its approval (approver_ref + reason
    # + approved_at) and its expiry — E3.4's "every notice carries owner,
    # approval, expiry", with the DB's own `expiry_in_flight` constraint under it.
    ("notice-invariants",   "python3 -m unittest packages.spine.tests.test_console_notices"),
    ("judgment-invariants", "<schema test: every adverse judgment carries authority citation + bounds-check + reason + appeal path>"),
    # WIRED: G-14 drives §5.1's typed edge — "no U-step output reaches the
    # action plane except through the typed decision layer (E5.2 — the
    # injection firewall, by architecture)" — including the ValidationError leg.
    ("action-plane-typed",  "python3 -m unittest packages.spine.tests.test_understand"),
    # WIRED 2026-08-29 (the batched §22 re-seal, D-123 ruling 6): E5.3's four
    # floors asserted AS A SET — the exact command this row has always claimed —
    # under a totality binding (no floor without a probe, no probe without a
    # declared floor) with per-floor names, so a RED says WHICH floor fell. The
    # probes drive real Postgres for the floors whose rules live in schema, in a
    # grant and in a policy row. Landed by D-121; floor 3's schema half by D-124.
    # WIRED IN PLACE, NOT MOVED TO GATES: the row stays declared here because
    # six is load-bearing — AC-8's "24 oracle meta-tests (6 GATE_CHECKS × 4)" is
    # pinned under FLOORS_SHA256, and CONTINUITY_CHARTER's campaign-done ("the
    # six GATE_CHECKS wired and proven to have executed") must stay reachable.
    ("policy-floors",       "python3 -m unittest packages.spine.tests.test_policy_floors"),
    # WIRED: the static repo-wide person-data scan (no person-data LITERAL in
    # the tree) plus its runtime companion (no person-data reaches the model in
    # a prompt built from live data). Both read `packages/spine/pii.py`, so
    # they cannot drift from each other.
    ("pii-lint",            "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii"),
    ("exit-drill",          "<Gate 4: export + rebuild drill fresh within the quarter>"),
]

# The founder-dated waivers AC-8's door asks for — one per unwired check, each
# naming what it is, why it is unwired, and that it is WAIVED, NOT REMOVED.
# Only a label present here is excused; every other row must run a real command.
# A waiver is lifted by wiring the row, never by deleting it.
GATE_CHECK_WAIVERS: dict[str, str] = {
    "judgment-invariants":
        "WAIVED (founder, 2026-08-19, amendment 1 / vault f17bd89) — NOT REMOVED. "
        "No adverse-judgment surface exists in this repo yet: no authority-citation "
        "field, no bounds-check, no appeal path, and §18 still records the "
        "Judge-Agent charter as owed before the first feature that can judge a "
        "person. The waiver lifts in the act that builds that surface — a judgment "
        "the machine can make is what Gate 1 exists for, and may not ship unguarded.",
    # "policy-floors" — WAIVER RETIRED 2026-08-29. HIS RULING (Eighth Council
    # ruling 6, re-affirmed with the §22 re-seal risk seen); THIS HAND EXECUTED
    # it under his 2026-08-29 exemption, on his live command — his word, not his
    # keystrokes, and the record says so rather than dressing one as the other.
    # The 2026-08-19 amendment-1 text said the debt was "OWED, and visibly owed
    # on every run": D-121 landed `test_policy_floors.py` — the four floors
    # failing closed AS A SET, the command this row always claimed — and D-124
    # made floor 3's second half real in schema (0112). The row above is WIRED
    # and now EXECUTES.
    # THE FORM MATTERS, AND THE SHEET'S FIRST OPTION WOULD HAVE BROKEN IT: a
    # struck "retire-form" left as a VALUE here keeps the label in this dict, and
    # the runner below filters every waived label OUT of execution. The row would
    # have printed a retirement sentence while never running — the fail-open
    # wearing a new hat, which the comment above this dict refuses by name.
    "exit-drill":
        "WAIVED (founder, 2026-08-19, amendment 1 / vault f17bd89) — NOT REMOVED. "
        "There is no deployment, no infrastructure to rebuild and no restore "
        "target; DEPLOY_COUNCIL.md names IaC as what will make the drill's "
        "'rebuild' a command, and it does not exist yet. test_proof_export.py "
        "round-trips a sealed proof through a file — the verifier half, carrying no "
        "freshness clock — so naming it here would report a quarterly operational "
        "drill as done by running a unit test. Lifts at the first environment; "
        "Gate 4 is 'built to be left', and an undrilled exit is a lock-in.",
}

# ── Layer 2: scored behavioral cases (optional; grow over time) ───────────────
# Each case: (name, fn) where fn() returns True on pass. Keep them fast and hermetic.
def _example_case() -> bool:
    # Replace with a real check, e.g. call your function/endpoint and assert on output.
    return True

CASES: list[tuple[str, "callable"]] = [
    # ("response includes specific detail, not just a count", _example_case),
]
PASS_THRESHOLD = 1.0  # fraction of CASES that must pass (1.0 = all)

# ── The canon: a FIXED path, read by both guards below ───────────────────────
# NOT an environment override. `CANON_FILE` used to sit here and at the Card
# guard, and it let the reference document be repointed at run time with no
# logging — a bypass of the two guards that read it. REMOVED at all three sites
# by the founder's written amendment of 2026-08-19: the two oracle sites under
# FO-1 order 5, and `loop.sh` — which FO-1 expressly DEFERRED — ratified at
# `1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
# (vault `f17bd89`). A hand that wants a different canon edits this line in the
# embedded block and re-materializes, which the §22 seal then sees.
CANON = "3_Engineering.md"

# ── Layer 0.5: the Card — covenant kernel, present and untampered ────────────
# sha256 of the canon's Card block (between the CARD markers, exclusive).
# Changes ONLY when 1_Truth/3_Engineering.md §0 changes via its amendment process.
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
_CB = "<!-- CARD:" + "BEGIN -->"
_CE = "<!-- CARD:" + "END -->"

def run_card_guard() -> bool:
    try:
        text = open(CANON, encoding="utf-8").read()
        block = text.split(_CB)[1].split(_CE)[0]
    except (FileNotFoundError, IndexError):
        print("• card:  ✗ Card block missing from the canon"); return False
    h = hashlib.sha256(block.encode("utf-8")).hexdigest()
    if h == CARD_SHA256:
        print("• card:  ✓ intact"); return True
    print("• card:  ✗ TAMPERED or out of date — restore verbatim from 1_Truth/3_Engineering.md §0;")
    print("          the Card is amended only through the constitution's process, never here.")
    return False

# ── Layer 0: drift guard — materialized files must match this canon ──────────
_BEGIN = re.compile(r"^<!-- EXECUTABLE: (\S+) BEGIN -->$")
_END = re.compile(r"^<!-- EXECUTABLE: \S+ END -->$")

def run_drift_guard() -> bool:
    if not os.path.exists(CANON):
        print(f"• drift: ✗ canon not found: {CANON}"); return False
    blocks, path, buf = {}, None, []
    with open(CANON, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            m = _BEGIN.match(line)
            if m:
                path, buf = m.group(1), []; continue
            if path and _END.match(line):
                blocks[path] = "\n".join(buf) + "\n"; path = None; continue
            if path and not line.startswith("```"):
                buf.append(line)
    if not blocks:
        print("• drift: ✗ no EXECUTABLE blocks found in the canon"); return False
    ok = True
    for p, want in blocks.items():
        try:
            with open(p, encoding="utf-8") as fh:
                have = fh.read()
        except FileNotFoundError:
            ok = False; print(f"• drift: ✗ {p} missing — re-run the bootstrap"); continue
        if have == want:
            print(f"• drift: ✓ {p}")
        else:
            ok = False; print(f"• drift: ✗ {p} diverged — edit the embedded block in {CANON}, then re-materialize")
    return ok

# ─────────────────────────────────────────────────────────────────────────────
def run_command_list(items: list[tuple[str, str]], kind: str) -> tuple[bool, int]:
    ok, executed = True, 0
    for label, cmd in items:
        print(f"• {kind}: {label:<22} $ {cmd}")
        try:
            r = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=1800)
        except FileNotFoundError:
            # AMENDED 2026-08-19 by the founder's written amendment (v1.21).
            # This branch used to `continue` WITHOUT touching `ok`: a gate whose
            # command did not exist reported as not-a-failure, and all six
            # GATE_CHECKS did exactly that for the whole campaign (the first
            # office measured it against itself, `audits/2026-08-03_monthly.md`).
            # E3.3: "An unwired oracle fails red. Absence of verification is
            # failure, not pass." A missing gate is now a FAILURE.
            ok = False
            print(f"  ✗ command not found — a missing gate is a FAILURE, not a skip: {cmd}")
            continue
        except subprocess.TimeoutExpired:
            print("  ✗ TIMEOUT"); ok = False; executed += 1; continue
        executed += 1
        if r.returncode == 0:
            print("  ✓ pass")
        else:
            ok = False
            print(f"  ✗ FAIL (exit {r.returncode})")
            tail = (r.stdout + r.stderr).strip().splitlines()[-15:]
            print("    " + "\n    ".join(tail))
    return ok, executed

def run_cases() -> bool:
    if not CASES:
        return True
    passed = 0
    for name, fn in CASES:
        try:
            good = bool(fn())
        except Exception as e:
            good = False; print(f"• case: {name} — raised {e!r}")
        print(f"• case: {name:<40} {'✓' if good else '✗'}")
        passed += good
    frac = passed / len(CASES)
    print(f"  scored: {passed}/{len(CASES)} = {frac:.0%} (threshold {PASS_THRESHOLD:.0%})")
    return frac >= PASS_THRESHOLD

def main() -> int:
    print("== run_evals: the oracle ==")
    drift_ok = run_drift_guard()
    card_ok = run_card_guard()
    gates_ok, executed = run_command_list(GATES, "gate")
    # A WAIVED CHECK IS PRINTED, NEVER SKIPPED SILENTLY. The row stays declared
    # (six, always), its waiver is dated and cites its record, and a reader of
    # any run sees the debt. Only labels in GATE_CHECK_WAIVERS are held back;
    # every other row goes to run_command_list, where a command that does not
    # exist is a FAILURE (E3.3) rather than the old warning.
    for label, _ in GATE_CHECKS:
        if label in GATE_CHECK_WAIVERS:
            print(f"• gate-check: {label:<22} ⊘ {GATE_CHECK_WAIVERS[label]}")
    checks_ok, checks_executed = run_command_list(
        [row for row in GATE_CHECKS if row[0] not in GATE_CHECK_WAIVERS],
        "gate-check")
    cases_ok = run_cases()
    ok = drift_ok and card_ok and gates_ok and checks_ok and cases_ok
    if executed == 0 and not CASES:
        ok = False
        print("✗ ORACLE UNWIRED: no gate executed and no scored cases exist.")
        print("  Edit GATES in evals/run_evals.py — an empty oracle must never be green.")
    print("== RESULT:", "GREEN ✅" if ok else "RED ❌", "==")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
